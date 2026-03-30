#!/bin/bash
echo "[1/8] Checking Python installation..."
python3 --version >/dev/null 2>&1 || { echo >&2 "Python3 is required but not installed. Aborting."; exit 1; }

echo "[2/8] Creating virtual environment (venv)..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

echo "[3/8] Activating virtual environment..."
source venv/bin/activate

echo "[4/8] Upgrading pip..."
pip install --upgrade pip

echo "[5/8] Installing requirements..."
pip install -r requirements.txt

echo "[6/8] Creating necessary folders..."
mkdir -p uploads models datasets api utils

echo "[7/8] Checking for model file..."
if [ ! -f "models/price_model.pkl" ]; then
    echo "Model file missing. Training with sample data..."
    python3 price_model.py
fi

echo "[8/8] Setup complete!"
echo "To start the server, run: ./run.sh"
