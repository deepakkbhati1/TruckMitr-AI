from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from typing import List, Optional
import os
import sys
import shutil
import uuid
import json

# Add parent directory to path to allow importing from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from schemas import TruckDetails, ValuationResponse, FuelType, BodyType, FeedbackRequest
from image_analyzer import ImageAnalyzer
from condition_engine import ConditionEngine
from price_model import PriceModel
from confidence_engine import ConfidenceEngine
from valuation_engine import ValuationEngine
from api.suggestions_manager import get_suggestions, add_suggestions

app = FastAPI(title="Truck Price Prediction AI System", description="API for used truck valuation in India")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the actual frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define absolute path for static files
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Initialize engines
image_analyzer = ImageAnalyzer()
condition_engine = ConditionEngine()
price_model = PriceModel()
confidence_engine = ConfidenceEngine()
valuation_engine = ValuationEngine()

@app.on_event("startup")
def startup_event():
    # Pre-load the model to memory
    price_model.load_model()

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
def read_root():
    return RedirectResponse(url="/static/index.html")

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": price_model.model is not None}

@app.get("/suggestions")
def read_suggestions():
    return get_suggestions()

@app.post("/predict_truck_price", response_model=ValuationResponse)
async def predict_truck_price(
    brand: str = Form(...),
    model: str = Form(...),
    year: int = Form(...),
    km_driven: int = Form(...),
    owner_count: int = Form(...),
    fuel_type: FuelType = Form(...),
    body_type: BodyType = Form(...),
    location: str = Form(...),
    accident_history: bool = Form(False),
    images: List[UploadFile] = File(...)
):
    try:
        # 1. Create truck details object
        truck_details = TruckDetails(
            brand=brand,
            model=model,
            year=year,
            km_driven=km_driven,
            owner_count=owner_count,
            fuel_type=fuel_type,
            body_type=body_type,
            location=location,
            accident_history=accident_history
        )

        # 2. Save uploaded images temporarily
        session_id = str(uuid.uuid4())
        session_dir = os.path.join(UPLOAD_DIR, session_id)
        os.makedirs(session_dir, exist_ok=True)
        
        image_paths = []
        for img in images:
            file_path = os.path.join(session_dir, img.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(img.file, buffer)
            image_paths.append(file_path)

        # 3. Analyze Images
        visual_analysis = image_analyzer.analyze_images(image_paths)

        # 4. Calculate Condition Score
        condition_info = condition_engine.calculate_score(truck_details, visual_analysis)

        # 5. Predict Base Price
        predicted_base_price = price_model.predict(truck_details, condition_info['condition_score'])

        # 6. Apply Valuation Logic
        valuation_info = valuation_engine.get_valuation(predicted_base_price, condition_info['condition_score'])

        # 7. Calculate Confidence
        confidence_info = {
            "confidence_score": confidence_engine.calculate_confidence(truck_details, visual_analysis, len(images))
        }

        # 8. Save Suggestions (Global Autocomplete)
        add_suggestions(truck_details)

        # 9. Cleanup: In production, you might want to keep images for a while or move to S3.
        # For this demo, we keep them in session_dir.

        return {
            "session_id": session_id,
            "truck_info": truck_details.dict(),
            "image_analysis": visual_analysis,
            "condition": condition_info,
            "valuation": valuation_info,
            "confidence": confidence_info
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/submit_feedback")
async def submit_feedback(feedback: FeedbackRequest):
    try:
        # 1. Retrieve the original truck data for this session
        # In a real app, this would be in a DB. Here we check the uploads folder or a cache.
        # For simplicity, we'll expect the frontend to send the session_id
        # and we will look for the truck_info in our session storage (if we had one)
        # OR we can just append to a dedicated enriched dataset.
        
        # Save feedback to CSV for training
        enriched_file = "training_data/enriched_truck_data.csv"
        os.makedirs("training_data", exist_ok=True)
        
        # We need the truck details to make it useful for PriceModel training
        # For now, let's just log the expert score. 
        # IMPROVEMENT: The PriceModel will use these corrected scores to refine its logic.
        
        feedback_file = "training_data/manual_labels.csv"
        file_exists = os.path.isfile(feedback_file)
        with open(feedback_file, "a") as f:
            if not file_exists:
                f.write("session_id,expert_score,comments\n")
            f.write(f"{feedback.session_id},{feedback.expert_score},{feedback.comments or ''}\n")
        
        # Trigger model retraining in background (Optional/Periodic)
        # price_model.train_on_enriched_data() 
        
        return {"status": "success", "message": "Expert verification saved for next training cycle"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Train model if doesn't exist
    if not os.path.exists('models/price_model.pkl'):
        price_model.train_on_sample_data()
    uvicorn.run(app, host="0.0.0.0", port=8000)
