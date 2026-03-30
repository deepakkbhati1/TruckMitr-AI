#!/bin/bash
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment (venv) not found. Please run ./setup.sh first."
    exit 1
fi
source venv/bin/activate

if [ ! -f ".env" ]; then
    echo "Warning: .env file missing. Copying from .env.example..."
    cp .env.example .env
fi

echo "Starting FastAPI server..."
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
