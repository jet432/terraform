$ErrorActionPreference = "Stop"

Write-Host "[deploy] Installing frontend dependencies"
Push-Location frontend
npm install
npm run build
Pop-Location

Write-Host "[deploy] Running backend tests"
Push-Location backend
python -m pytest tests
Pop-Location

Write-Host "[deploy] Start backend with: uvicorn app.main:app --reload"
Write-Host "[deploy] Start frontend with: npm start"
