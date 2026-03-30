import './style.css';

// ─── Production Backend URL ───────────────────────────────────────────────────
const BACKEND_URL = 'https://truckmitr-ai.onrender.com';

// ─── Keep-Alive Ping (prevents Render free tier from sleeping) ────────────────
// Pings the backend every 10 minutes silently to keep it warm
const keepAlive = () => {
  fetch(`${BACKEND_URL}/suggestions`).catch(() => {}); // silent — no error shown to user
};
setInterval(keepAlive, 10 * 60 * 1000); // every 10 minutes
keepAlive(); // also ping immediately on page load to warm it up

const form = document.getElementById('valuationForm');
const sections = document.querySelectorAll('.form-section');
const steps = document.querySelectorAll('.step');
const nextBtn = document.getElementById('nextBtn');
const prevBtn = document.getElementById('prevBtn');
const submitBtn = document.getElementById('submitBtn');

// Modal Elements
const confirmModal = document.getElementById('confirmModal');
const modalMessage = document.getElementById('modalMessage');
const modalNo = document.getElementById('modalNo');
const modalYes = document.getElementById('modalYes');

let currentStep = 1;
let currentSessionId = null;
let customModalCallback = null;

let globalSuggestions = { brand: [], model: [], location: [] };

// Fetch and populate suggestions
async function fetchSuggestions() {
  try {
    const response = await fetch(`${BACKEND_URL}/suggestions`);
    if (!response.ok) return;
    globalSuggestions = await response.json();
    
    setupAutocomplete('brandInput', 'brandSuggestions', globalSuggestions.brand);
    setupAutocomplete('modelInput', 'modelSuggestions', globalSuggestions.model);
    setupAutocomplete('locationInput', 'locationSuggestions', globalSuggestions.location);
  } catch (error) {
    console.warn("Suggestions fetch failed:", error);
  }
}

function setupAutocomplete(inputId, dropdownId, items) {
  const input = document.getElementById(inputId);
  const dropdown = document.getElementById(dropdownId);
  if (!input || !dropdown) return;

  function renderDropdown(filterText = '') {
    const lowerFilter = filterText.toLowerCase();
    const filtered = items.filter(item => item.toLowerCase().includes(lowerFilter)).slice(0, 10);
    
    if (filtered.length === 0) {
      dropdown.classList.remove('active');
      return;
    }
    
    dropdown.innerHTML = filtered.map(item => 
      `<div class="suggestion-item">${item}</div>`
    ).join('');
    
    dropdown.classList.add('active');
    
    const renderedItems = dropdown.querySelectorAll('.suggestion-item');
    renderedItems.forEach(item => {
      item.addEventListener('mousedown', (e) => {
        e.preventDefault();
        input.value = item.innerText;
        dropdown.classList.remove('active');
      });
    });
  }

  input.addEventListener('focus', () => renderDropdown(input.value));
  input.addEventListener('input', () => renderDropdown(input.value));
  input.addEventListener('blur', () => {
    setTimeout(() => dropdown.classList.remove('active'), 150);
  });
}

// Initial fetch
fetchSuggestions();

// Global preview function
window.previewImage = function(input) {
  const picker = input.parentElement;
  const preview = picker.querySelector('.image-preview');
  
  if (input.files && input.files[0]) {
    const reader = new FileReader();
    reader.onload = function(e) {
      preview.src = e.target.result;
      preview.style.display = 'block';
    }
    reader.readAsDataURL(input.files[0]);
  }
}

// Trigger standard file upload
window.triggerUpload = function(inputId) {
  const input = document.getElementById(inputId);
  if (input) {
    input.removeAttribute('capture');
    input.click();
  }
};

// Trigger mobile environment camera explicitly
window.triggerCamera = function(inputId) {
  const input = document.getElementById(inputId);
  if (input) {
    input.setAttribute('capture', 'environment');
    input.click();
  }
};

// Custom Modal Implementation
function showCustomConfirm(message, onConfirm) {
  modalMessage.innerText = message;
  confirmModal.style.display = 'flex';
  document.body.classList.add('blur-body');
  customModalCallback = onConfirm;
}

// Modal Global Listeners (Single attachment)
modalYes.addEventListener('click', () => {
    confirmModal.style.display = 'none';
    document.body.classList.remove('blur-body');
    if (customModalCallback) customModalCallback();
});

modalNo.addEventListener('click', () => {
    confirmModal.style.display = 'none';
    document.body.classList.remove('blur-body');
    customModalCallback = null;
});


function updateUI() {
  sections.forEach((section, idx) => {
    section.classList.toggle('active', idx + 1 === currentStep);
  });

  steps.forEach((step, idx) => {
    step.classList.toggle('active', idx + 1 === currentStep);
    step.classList.toggle('completed', idx + 1 < currentStep);
  });

  prevBtn.style.visibility = 'visible';
  
  if (currentStep === 1) {
    prevBtn.innerText = 'Reset';
    nextBtn.style.display = 'inline-flex';
    submitBtn.style.display = 'none';
  } else if (currentStep === 2) {
    nextBtn.style.display = 'none';
    submitBtn.style.display = 'inline-flex';
    prevBtn.innerText = 'Back';
  } else if (currentStep === 3) {
    nextBtn.style.display = 'none';
    submitBtn.style.display = 'none';
    prevBtn.innerText = 'Edit Details';
  }
}

nextBtn.addEventListener('click', () => {
  if (currentStep < 2) {
    currentStep++;
    updateUI();
  }
});

prevBtn.addEventListener('click', () => {
  if (currentStep === 1) {
    showCustomConfirm('Are you sure you want to reset the valuation form?', () => {
      window.location.reload();
    });
  } else if (currentStep > 1) {
    currentStep--;
    updateUI();
  }
});

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  
  const formData = new FormData(form);
  
  // Show loading state
  submitBtn.disabled = true;
  submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';

  try {
    const response = await fetch(`${BACKEND_URL}/predict_truck_price`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) throw new Error('Valuation failed');

    const result = await response.json();
    currentSessionId = result.session_id;
    displayResults(result);
    currentStep = 3;
    updateUI();

    // Refresh suggestions after a new entry
    fetchSuggestions();
    
    // Show feedback section with error check
    const feedbackBox = document.getElementById('feedbackSection');
    if (feedbackBox) {
      feedbackBox.style.display = 'block';
      document.getElementById('expertScoreRange').value = result.condition.condition_score;
      document.getElementById('expertScoreValue').innerText = result.condition.condition_score;
      
      // Auto-scroll to feedback for better visibility
      setTimeout(() => {
        feedbackBox.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 500);
    }
  } catch (error) {
    alert('Error connecting to AI backend: ' + error.message);
    submitBtn.disabled = false;
    submitBtn.innerHTML = 'Generate Valuation <i class="fas fa-sparkles"></i>';
  }
});

function displayResults(data) {
  const priceDisplay = document.getElementById('estimatedPrice');
  const quickSale = document.getElementById('quickSalePrice');
  const fairMarket = document.getElementById('fairMarketPrice');
  const confidenceValue = document.getElementById('confidenceValue');
  const confidenceFill = document.getElementById('confidenceFill');
  const report = document.getElementById('conditionReport');

  // Format currency
  const fmt = (val) => new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0
  }).format(val);

  priceDisplay.innerText = fmt(data.valuation.fair_market_value);
  quickSale.innerText = fmt(data.valuation.quick_sale_price);
  fairMarket.innerText = fmt(data.valuation.fair_market_value);
  
  const confidence = Math.round(data.confidence.confidence_score);
  confidenceValue.innerText = `${confidence}%`;
  confidenceFill.style.width = `${confidence}%`;

  const damageList = data.image_analysis.damage_summary.map(item => 
    `<li><i class="fas fa-check-circle" style="color: var(--primary);"></i> ${item}</li>`
  ).join('');

  report.innerHTML = `
    <div style="font-weight: 700; border-bottom: 2px solid var(--border); padding-bottom: 8px; margin-bottom: 12px; color: var(--primary);">
      <i class="fas fa-clipboard-list"></i> AI Condition Report
    </div>
    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 15px;">
      <div>
        <span style="color: var(--text-muted); font-size: 0.8rem;">Overall Score</span>
        <div style="font-weight: 700; font-size: 1.1rem;">${(data.condition.condition_score / 10).toFixed(1)} / 10 (${data.condition.condition_label})</div>
      </div>
      <div>
        <span style="color: var(--text-muted); font-size: 0.8rem;">Prediction Range</span>
        <div style="font-weight: 700; font-size: 1.1rem;">${data.valuation.price_range}</div>
      </div>
    </div>
    
    <div style="color: var(--text-muted); font-size: 0.8rem; margin-bottom: 8px;">Visual Assessment Summary</div>
    <ul style="list-style: none; padding: 0; margin: 0; display: grid; gap: 8px;">
      ${damageList}
    </ul>
  `;
}

// Feedback Logic
const expertScoreRange = document.getElementById('expertScoreRange');
const expertScoreValue = document.getElementById('expertScoreValue');
const submitFeedbackBtn = document.getElementById('submitFeedbackBtn');

if (expertScoreRange) {
  expertScoreRange.addEventListener('input', (e) => {
    expertScoreValue.innerText = e.target.value;
  });
}

if (submitFeedbackBtn) {
  submitFeedbackBtn.addEventListener('click', async () => {
    submitFeedbackBtn.disabled = true;
    submitFeedbackBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving...';
    
    try {
      const response = await fetch(`${BACKEND_URL}/submit_feedback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: currentSessionId,
          expert_score: parseInt(expertScoreRange.value)
        })
      });
      
      if (!response.ok) throw new Error('Failed to save feedback');
      
      // Hide form and show thank you message
      const feedbackInner = document.querySelector('#feedbackSection');
      feedbackInner.innerHTML = `
        <div style="text-align: center; padding: 20px; animation: fadeIn 0.5s ease-out;">
          <div style="font-size: 2.5rem; color: #059669; margin-bottom: 15px;">
            <i class="fas fa-check-circle"></i>
          </div>
          <h4 style="color: var(--text-main); margin-bottom: 8px;">Success!</h4>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Thank you for helping us improve our AI accuracy.</p>
        </div>
      `;
    } catch (error) {
      alert('Error saving feedback: ' + error.message);
      submitFeedbackBtn.disabled = false;
      submitFeedbackBtn.innerHTML = 'Confirm & Add to Training Set <i class="fas fa-graduation-cap"></i>';
    }
  });
}

updateUI();
