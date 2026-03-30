@echo off
echo Starting Truck Price Prediction AI System...

:: Start the FastAPI backend in a new window
start cmd /k "venv\Scripts\activate && uvicorn api.main:app --reload --port 8000"

:: Start the Frontend dev server
echo Starting Frontend...
cd frontend
npm run dev

pause
