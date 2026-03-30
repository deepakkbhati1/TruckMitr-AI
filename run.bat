echo [1/3] Activating virtual environment...
if not exist venv (
    echo Error: Virtual environment (venv) not found. Please run setup.bat first.
    pause
    exit /b 1
)
call venv\Scripts\activate

echo [2/3] Checking for .env file...
if not exist .env (
    echo Warning: .env file missing. Copying from .env.example...
    copy .env.example .env
)

echo [3/3] Starting FastAPI server...
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
