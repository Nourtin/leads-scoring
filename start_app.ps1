# Start backend and frontend for the Leads Scoring app (Windows PowerShell)
# Usage: .\start_app.ps1

# Resolve python executable from PATH (supports python or python3).
# If neither exists, set $python manually to the correct interpreter path.
$python = (Get-Command python -ErrorAction SilentlyContinue)?.Source \
    ?? (Get-Command python3 -ErrorAction SilentlyContinue)?.Source \
    ?? "python"

Write-Host "Using python: $python" -ForegroundColor Yellow

Write-Host "Starting backend (FastAPI)..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath $python -ArgumentList "-m", "uvicorn", "backend:app", "--reload", "--port", "8000"

Start-Sleep -Seconds 2
Write-Host "Starting frontend (Streamlit)..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath $python -ArgumentList "-m", "streamlit", "run", "streamlit_app.py"

Write-Host "OK: backend on http://localhost:8000 and frontend on http://localhost:8501" -ForegroundColor Green
