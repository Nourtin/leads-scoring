import datetime
import unicodedata
from pathlib import Path
from typing import Optional

import pandas as pd


DATA_FILE = Path(__file__).parent / "Leads_data_challenge .txt"


def _normalize_name(name: str) -> str:
    if not isinstance(name, str):
        return ""
    # Fix common corrupted characters and normalize accents
    # Handle common encoding artifacts and normalize known professions
    replacements = {
        "M�decin": "Médecin",
        "M\x8eDecin": "Médecin",
        "Ing�nieur": "Ingénieur",
        "Ing\x8eNieur": "Ingénieur",
        "Etudiant": "Étudiant",
        "Professeur": "Professeur",
        "Commercial": "Commercial",
        "Comptable": "Comptable",
        "Client_": "Client ",
    }
    if name.lower() in {"nan", "none", "n/a", ""}:
        return ""
    for bad, good in replacements.items():
        name = name.replace(bad, good)
    # Remove trailing/leading whitespace and unify spacing
    name = " ".join(name.strip().split())

    # Replace common control-sequence artifacts from bad encodings
    name = name.replace("\x8e", "é")

    # Replace underscores with spaces
    name = name.replace("_", " ")
    # Title-case for readability
    return name.title()


def _parse_date(value: Optional[str]) -> Optional[pd.Timestamp]:
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or value.lower() in {"date_inconnue", "unknown", "n/a", "na"}:
        return None
    try:
        return pd.to_datetime(value, errors="coerce")
    except Exception:
        return None


def _fix_revenue(value: Optional[float]) -> float:
    # Treat negative or unreasonable revenue as missing
    try:
        revenue = float(value)
    except Exception:
        return float("nan")
    if revenue <= 0:
        return float("nan")
    return revenue


def load_and_clean_data(path: Optional[str] = None) -> pd.DataFrame:
    """Load the raw leads dataset and perform basic cleaning.

    - Normalise names
    - Fix encoding issues
    - Convert dates and detect missing dates
    - Replace negative/aberrant revenues with NaN and impute later
    - Remove duplicate rows
    """
    file_path = Path(path) if path else DATA_FILE
    # Attempt to read with UTF-8, fall back to latin-1 for historical encodings.
    try:
        df = pd.read_csv(file_path, encoding="utf-8", sep=",")
    except UnicodeDecodeError:
        df = pd.read_csv(file_path, encoding="latin-1", sep=",")

    # Normalize column names to pythonic style
    df = df.rename(columns={
        "id": "id",
        "nom": "name",
        "revenu_mensuel": "monthly_revenue",
        "profession": "profession",
        "derniere_interaction": "last_interaction",
        "score_interet": "interest_score",
    })

    # Normalize data
    df["name"] = df["name"].apply(_normalize_name)
    df["profession"] = df["profession"].astype(str).apply(_normalize_name)
    # Replace empty profession values with a default label
    df["profession"] = df["profession"].replace("", "Inconnu")
    df["monthly_revenue"] = df["monthly_revenue"].apply(_fix_revenue)
    df["last_interaction"] = df["last_interaction"].apply(_parse_date)

    # Drop duplicates based on 'id' (keep first), then on full row
    df = df.drop_duplicates(subset=["id"], keep="first")
    df = df.drop_duplicates(keep="first")

    # Impute missing revenues with median of the dataset (after removing NaN)
    if df["monthly_revenue"].notna().any():
        median_rev = df["monthly_revenue"].median()
    else:
        median_rev = 0.0
    df["monthly_revenue"] = df["monthly_revenue"].fillna(median_rev)

    # Ensure numeric score
    df["interest_score"] = pd.to_numeric(df["interest_score"], errors="coerce").fillna(0).astype(int)

    return df.reset_index(drop=True)


def compute_final_score(df: pd.DataFrame, reference_date: Optional[datetime.date] = None) -> pd.DataFrame:
    """Add a 'final_score' column to the cleaned leads DataFrame.

    The formula is a weighted combination of:
    - monthly revenue (normalized)
    - interest score (normalized)
    - recency of the last interaction
    - profession multiplier
    """
    df = df.copy()

    if reference_date is None:
        reference_date = datetime.date.today()

    # Normalize revenue to 0-1
    rev = df["monthly_revenue"].astype(float)
    rev_min = rev.min() if not rev.empty else 0.0
    rev_max = rev.max() if not rev.empty else 1.0
    rev_range = max(rev_max - rev_min, 1.0)
    df["revenue_norm"] = ((rev - rev_min) / rev_range).clip(0, 1)

    # Normalize interest score (0-100) to 0-1
    df["interest_norm"] = (df["interest_score"].clip(0, 100) / 100).astype(float)

    # Recency: compute days since last interaction
    def _days_since(dt: Optional[pd.Timestamp]) -> float:
        if pd.isna(dt):
            return float("inf")
        if isinstance(dt, pd.Timestamp):
            dt = dt.date()
        return (reference_date - dt).days

    df["days_since_interaction"] = df["last_interaction"].apply(_days_since)
    max_days = df["days_since_interaction"].replace([float("inf")], pd.NA).max()
    if pd.isna(max_days) or max_days <= 0:
        max_days = 1
    # treat missing dates as worst recency (0)
    df["recency_norm"] = df["days_since_interaction"].apply(
        lambda d: 0.0 if d == float("inf") else max(0.0, 1 - (d / max_days))
    )

    # Profession multipliers (higher multiplier means more desirable)
    profession_weights = {
        "Médecin": 1.1,
        "Ingénieur": 1.05,
        "Professeur": 1.0,
        "Commercial": 0.95,
        "Comptable": 0.9,
        "Étudiant": 0.8,
    }
    df["profession_weight"] = df["profession"].map(profession_weights).fillna(1.0)

    # Final score formula
    w_rev = 0.4
    w_interest = 0.4
    w_recency = 0.2

    df["final_score"] = (
        (df["revenue_norm"] * w_rev)
        + (df["interest_norm"] * w_interest)
        + (df["recency_norm"] * w_recency)
    )

    # Apply profession multiplier (small adjustment)
    df["final_score"] = (df["final_score"] * df["profession_weight"]).clip(0, 1)

    # Keep columns useful for output
    return df


def get_scored_leads(limit: Optional[int] = None, min_score: float = 0.0):
    df = load_and_clean_data()
    df = compute_final_score(df)
    df = df.sort_values("final_score", ascending=False)
    if min_score is not None:
        df = df[df["final_score"] >= min_score]
    if limit is not None:
        df = df.head(limit)
    return df.reset_index(drop=True)
