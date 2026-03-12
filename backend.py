from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from typing import List, Optional

import io
import pandas as pd

from data_processing import compute_final_score, load_and_clean_data, get_scored_leads
from models import Lead, LeadSummary


app = FastAPI(
    title="Leads Scoring API",
    description="API for cleaned and scored leads (prospects) with a simple scoring engine.",
    version="0.1.0",
)

# Allow local streamlit frontend to access the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _make_leads_list(df: pd.DataFrame) -> List[Lead]:
    return [Lead(**row) for row in df.to_dict(orient="records")]


@app.get("/leads", response_model=List[Lead])
def list_leads(
    limit: Optional[int] = Query(None, ge=1, le=1000),
    min_score: Optional[float] = Query(0.0, ge=0.0, le=1.0),
) -> List[Lead]:
    """List leads sorted by final score (desc)."""
    df = get_scored_leads(limit=limit, min_score=min_score)
    return _make_leads_list(df)


@app.get("/leads/{lead_id}", response_model=Lead)
def get_lead(lead_id: int) -> Lead:
    df = get_scored_leads()
    match = df[df["id"] == lead_id]
    if match.empty:
        raise HTTPException(status_code=404, detail="Lead not found")
    return Lead(**match.iloc[0].to_dict())


@app.get("/summary", response_model=LeadSummary)
def summary() -> LeadSummary:
    df = get_scored_leads()
    total = len(df)
    avg_score = float(df["final_score"].mean()) if total else 0.0
    top_professions = (
        df.groupby("profession")["final_score"]
        .mean()
        .sort_values(ascending=False)
        .head(5)
        .index
        .tolist()
    )
    return LeadSummary(total_leads=total, avg_final_score=avg_score, top_5_professions=top_professions)


@app.get("/analysis/professions-interest")
def analysis_professions_interest(top: int = Query(5, ge=1, le=50)) -> dict:
    """Return professions sorted by their average interest score."""
    df = get_scored_leads()
    grouped = df.groupby("profession")["interest_score"].agg(["mean", "count"])
    ranked = (
        grouped.sort_values(by="mean", ascending=False)
        .head(top)
        .reset_index()
        .to_dict(orient="records")
    )
    return {"top_professions_by_interest": ranked}


@app.get("/analysis/revenue-correlation")
def analysis_revenue_correlation() -> dict:
    """Compute correlation between monthly revenue and final score."""
    df = get_scored_leads()
    corr = df["monthly_revenue"].corr(df["final_score"])
    return {
        "metric": "monthly_revenue vs final_score",
        "pearson_correlation": None if pd.isna(corr) else float(corr),
        "interpretation": "+1 = forte corrélation positive, -1 = forte corrélation négative, 0 = pas de corrélation",
    }


@app.get("/analysis/recency-impact")
def analysis_recency_impact(target: str = Query("final_score", regex="^(final_score|interest_score)$")) -> dict:
    """Assess whether recent interactions are linked to higher interest/score."""
    df = get_scored_leads()

    # Use the recency_norm computed in compute_final_score
    if "recency_norm" not in df.columns:
        df = compute_final_score(df)

    corr = df["recency_norm"].corr(df[target])
    return {
        "target": target,
        "pearson_correlation": None if pd.isna(corr) else float(corr),
        "note": "La corrélation mesure la relation linéaire entre récence et le score ciblé.",
    }


@app.get("/download")
def download_leads(
    limit: Optional[int] = Query(None, ge=1, le=1000),
    min_score: Optional[float] = Query(0.0, ge=0.0, le=1.0),
):
    """Download the cleaned + scored leads as a CSV."""
    df = get_scored_leads(limit=limit, min_score=min_score)
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)

    headers = {
        "Content-Disposition": "attachment; filename=leads_scored.csv",
        "Content-Type": "text/csv; charset=utf-8",
    }
    return StreamingResponse(buffer, headers=headers)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}
