# Start backend and frontend for the Leads Scoring app (Windows PowerShell)
# Usage: .\start_app.ps1

$python = "C:/Users/um6p/AppData/Local/Programs/Python/Python311/python.exe"

Write-Host "Starting backend (FastAPI)..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath $python -ArgumentList "-m", "uvicorn", "backend:app", "--reload", "--port", "8000"

Start-Sleep -Seconds 2
Write-Host "Starting frontend (Streamlit)..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath $python -ArgumentList "-m", "streamlit", "run", "streamlit_app.py"

Write-Host "OK: backend on http://localhost:8000 and frontend on http://localhost:8501" -ForegroundColor Green
