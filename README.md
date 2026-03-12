# Leads Scoring Challenge

This project provides a full **data cleaning → scoring → API → dashboard** pipeline for a leads dataset.

## ✅ What is included

- **Data cleaning** (normalize names, handle bad revenue values, parse dates, remove duplicates)
- **Scoring engine** (combines revenue, interest, recency, and profession weights)
- **Backend API** (FastAPI) to serve cleaned & scored leads
- **Dashboard** (Streamlit) to explore leads sorted by score with charts

## 🚀 Quick Start (Windows)

1) Create & activate a Python environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Install dependencies:

```powershell
pip install -r requirements.txt
```

3) Start the FastAPI backend:

```powershell
uvicorn backend:app --reload --port 8000
```

4) In another terminal, start the dashboard:

```powershell
streamlit run streamlit_app.py
```

📌 Then open Streamlit in your browser (it usually opens automatically).

## 🔍 API Endpoints

- `GET /leads?limit=50&min_score=0.2` – list scored leads
- `GET /leads/{id}` – get a single lead
- `GET /summary` – summary statistics
- `GET /health` – health check

## 🧠 Scoring logic (what “Score Final” means)

The final score is a weighted combination of:

- **Revenue** (normalized)
- **Interest score** (0–100 normalized)
- **Recency** (more recent interactions score higher)
- **Profession multiplier** (e.g. médecin gets a small boost)

---

If you want a different scoring formula, edit `data_processing.py::compute_final_score()`.
