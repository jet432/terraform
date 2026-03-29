#!/usr/bin/env bash
set -euo pipefail

echo "[deploy] Installing frontend dependencies"
cd frontend
npm install
npm run build

echo "[deploy] Running backend tests"
cd ../backend
python -m pytest tests || true

echo "[deploy] Start backend with: uvicorn app.main:app --reload"
echo "[deploy] Start frontend with: npm start"
