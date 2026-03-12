"""Utility script to clean raw leads data and export a cleaned CSV."""

from pathlib import Path

import pandas as pd

from data_processing import compute_final_score, load_and_clean_data


def main() -> None:
    output = Path(__file__).parent.parent / "leads_cleaned.csv"
    df = load_and_clean_data()
    df = compute_final_score(df)

    # Ensure empty dates are explicit in the CSV output (rather than blank cells)
    df_out = df.copy()
    df_out["last_interaction"] = df_out["last_interaction"].astype("string").fillna("Nan")

    df_out.to_csv(output, index=False)
    print(f"Cleaned data written to: {output}")


if __name__ == "__main__":
    main()
