from datetime import date
from typing import Optional

from pydantic import BaseModel


class Lead(BaseModel):
    id: int
    name: str
    profession: Optional[str]
    monthly_revenue: float
    interest_score: int
    last_interaction: Optional[date]
    final_score: float


class LeadSummary(BaseModel):
    total_leads: int
    avg_final_score: float
    top_5_professions: list[str]
