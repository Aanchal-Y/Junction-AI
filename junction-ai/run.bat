@echo off
cd /d "%~dp0"

if not exist .env (
  echo Creating .env from .env.example
  copy .env.example .env
  echo Please edit .env and add your TOMTOM_API_KEY
)

if not exist .venv (
  echo Creating virtualenv
  python -m venv .venv
)

call .venv\Scripts\activate
pip install -q -r backend\requirements.txt

echo.
echo   Junction AI starting on http://localhost:5000
echo.

cd backend
python app.py
