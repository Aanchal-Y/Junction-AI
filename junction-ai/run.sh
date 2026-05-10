#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [ ! -f .env ]; then
  echo "→ creating .env from .env.example"
  cp .env.example .env
  echo "  edit .env and add your TOMTOM_API_KEY"
fi

if [ ! -d .venv ]; then
  echo "→ creating virtualenv"
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -r backend/requirements.txt

echo ""
echo "  ✦  starting Junction AI on http://localhost:5000"
echo ""

cd backend
python app.py
