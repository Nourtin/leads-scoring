import streamlit as st
import pandas as pd
import requests

API_URL = "http://localhost:8000"


@st.cache_data(show_spinner=False)
def fetch_leads(limit: int = 100, min_score: float = 0.0) -> pd.DataFrame:
    params = {"limit": limit, "min_score": min_score}
    r = requests.get(f"{API_URL}/leads", params=params, timeout=10)
    r.raise_for_status()
    return pd.DataFrame(r.json())


@st.cache_data(show_spinner=False)
def fetch_summary() -> dict:
    r = requests.get(f"{API_URL}/summary", timeout=10)
    r.raise_for_status()
    return r.json()


def main():
    st.set_page_config(page_title="Leads Dashboard", layout="wide")
    st.title("🎯 Leads Scoring Dashboard")

    st.sidebar.header("Filter")
    min_score = st.sidebar.slider("Minimum final score", min_value=0.0, max_value=1.0, value=0.0, step=0.01)
    top_n = st.sidebar.number_input("Top N leads", min_value=5, max_value=200, value=50, step=5)

    summary = fetch_summary()
    st.metric("Total leads", summary.get("total_leads", 0))
    st.metric("Average score", f"{summary.get('avg_final_score', 0):.3f}")

    st.markdown("---")

    st.subheader("Leads (scored and sorted)")
    leads = fetch_leads(limit=top_n, min_score=min_score)
    if leads.empty:
        st.warning("No leads match the current filter settings.")
        return

    leads["final_score"] = leads["final_score"].round(3)
    leads["last_interaction"] = pd.to_datetime(leads["last_interaction"]).dt.date

    st.data_editor(
        leads.sort_values("final_score", ascending=False),
        use_container_width=True,
    )

    st.markdown("---")
    st.subheader("Score distribution")
    st.bar_chart(leads.set_index("name")["final_score"].sort_values(ascending=False))

    st.subheader("Professions breakdown")
    prof_counts = leads["profession"].value_counts().rename_axis("profession").reset_index(name="count")
    st.bar_chart(prof_counts.set_index("profession"))


if __name__ == "__main__":
    main()
