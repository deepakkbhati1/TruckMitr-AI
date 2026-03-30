@echo off
setlocal

echo [1/8] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed. Please install Python and try again.
    exit /b 1
)

echo [2/8] Creating virtual environment (venv)...
if not exist venv (
    python -m venv venv
)

echo [3/8] Activating virtual environment...
call venv\Scripts\activate

echo [4/8] Upgrading pip...
python -m pip install --upgrade pip

echo [5/8] Installing requirements...
pip install -r requirements.txt

echo [6/8] Creating necessary folders...
if not exist uploads mkdir uploads
if not exist models mkdir models
if not exist datasets mkdir datasets
if not exist api mkdir api
if not exist utils mkdir utils

echo [7/8] Checking for model file...
if not exist models\price_model.pkl (
    echo Model file missing. Training with sample data...
    python price_model.py
)

echo [8/8] Setup complete!
echo To start the server, run: run.bat

pause
