# Truck Price Prediction AI System (India)

A production-style AI system designed to value used trucks in the Indian market using a combination of structured technical metadata and multi-angle image analysis.

## 🚀 Overview
This system integrates:
- **Advanced Image Analysis**: Integrated **PyTorch MobileNetV2** for deep learning-based condition scoring.
- **Expert Feedback Loop**: "Human-in-the-loop" learning where experts can verify AI scores to improve accuracy.
- **Condition Engine**: A weighted scoring system (Age, Mileage, History, Visuals).
- **Price Engine**: A Scikit-learn Random Forest regressor trained on Indian truck market data.
- **Valuation Logic**: Derives Fair Market Value, Quick Sale Price, and typical price ranges.
- **Confidence Engine**: Assesses the reliability of the prediction based on data completeness and image quality.
- **Brand Consistency**: Premium Light Dashboard themed specifically to match the **TruckMitr** company logo.

## 📂 Folder Structure
```text
truck_price_ai/
├── api/
│   └── main.py              # FastAPI endpoints
├── models/
│   └── price_model.pkl      # Trained Random Forest model
├── datasets/
│   └── sample_truck_data.csv # Synthetic training data
├── uploads/                  # Temporary storage for uploaded images
├── utils/
│   ├── image_utils.py       # OpenCV helpers
│   └── helpers.py           # INR formatting and labels
├── image_analyzer.py        # Visual damage detection logic
├── condition_engine.py      # Weighted condition scoring
├── price_model.py           # Training and prediction pipe
├── confidence_engine.py     # Reliability scoring
├── valuation_engine.py      # Price range and business logic
├── schemas.py               # Pydantic data models
├── requirements.txt         # Project dependencies
├── .env.example             # Environment variable template
├── setup.bat                # Windows automated setup
├── run.bat                  # Windows server start
├── setup.sh                 # Linux automated setup
└── run.sh                   # Linux server start
```

## 🛠️ Installation & Setup

1. Double-click `run_all.bat`. This will:
   - Start the FastAPI backend on `http://127.0.0.1:8000`.
   - Automatically open the dashboard in your default browser.

### 🧠 How to Train the AI (Learning Mode)
1. Use the system and upload truck images.
2. On the results page, use the **Expert Verification** slider to confirm or adjust the condition score.
3. Once you have collected feedback for several trucks, run:
   ```bash
   .\retrain_on_uploads.bat
   ```
4. The AI will now "learn" from your expert corrections and become more accurate!

### Linux/macOS
1. Run `chmod +x setup.sh run.sh`.
2. Execute `./setup.sh`.
3. Execute `./run.sh`.

### Manual Setup
```bash
python -m venv venv
source venv/bin/activate  # venv\Scripts\activate on Windows
pip install -r requirements.txt
python price_model.py     # To generate data and train
uvicorn api.main:app --reload
```

## 📡 API Usage

### Health Check
`GET http://localhost:8000/health`

### Predict Truck Price
`POST http://localhost:8000/predict_truck_price`

**Parameters (Form-Data):**
- `brand`: Tata
- `model`: LPT 1613
- `year`: 2018
- `km_driven`: 150000
- `owner_count`: 1
- `fuel_type`: Diesel
- `body_type`: Open Body
- `location`: Mumbai
- `accident_history`: false
- `images`: [Multiple Files]

## 🧠 Future Improvement Roadmap
1. **CNN Integration**: Replace the OpenCV-based `ImageAnalyzer` with a fine-tuned **EfficientNet** model trained on annotated truck damage datasets (dents, bent chassis, tyre tread depth).
2. **Real-time Market Data**: Integrate APIs from Indian vehicle portals to fetch live market trends.
3. **OCR for Documents**: Add a module to scan and verify RC (Registration Certificate) and Fitness Certificate images.
4. **Damage Localization**: Use **YOLO** for bounding-box detection of specific broken parts like headlights, mirrors, or windshields.

## 📝 License
MIT License. Created for internal valuation systems.
