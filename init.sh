#!/usr/bin/env bash
set -e
if [ ! -d ".venv" ]; then python3 -m venv .venv; fi
source .venv/bin/activate
pip install --upgrade pip -q && pip install -r requirements.txt -q
if [ ! -f ".env" ]; then cp .env.example .env && echo "Created .env — fill in your keys"; fi
echo "Setup complete. Run: ./run.sh"
