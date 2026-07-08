import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.title("🔬 Cohort Explorer")
st.caption("Inspect actual age, predicted age, residuals, and age-gap patterns.")

path = Path("data/predictions.csv")
if not path.exists():
    st.warning("Add `data/predictions.csv` with columns: sample_id, actual_age, predicted_age.")
    st.code("sample_id,actual_age,predicted_age\nGSM001,42,44.1\nGSM002,67,63.8")
    st.stop()

df = pd.read_csv(path)
required = {"sample_id", "actual_age", "predicted_age"}
if not required.issubset(df.columns):
    st.error(f"Missing columns: {sorted(required - set(df.columns))}")
    st.stop()

df["age_gap"] = df["predicted_age"] - df["actual_age"]

c1, c2, c3 = st.columns(3)
c1.metric("Samples", f"{len(df):,}")
c2.metric("Mean |Age Gap|", f"{df['age_gap'].abs().mean():.2f} yrs")
c3.metric("Mean Age Gap", f"{df['age_gap'].mean():+.2f} yrs")

fig = px.scatter(
    df, x="actual_age", y="predicted_age", hover_name="sample_id",
    labels={"actual_age":"Chronological age", "predicted_age":"Predicted age"},
    title="Actual vs Predicted Age"
)
mn = min(df.actual_age.min(), df.predicted_age.min())
mx = max(df.actual_age.max(), df.predicted_age.max())
fig.add_shape(type="line", x0=mn, y0=mn, x1=mx, y1=mx, line=dict(dash="dash"))
st.plotly_chart(fig, use_container_width=True)

fig2 = px.histogram(df, x="age_gap", nbins=30, title="Age-Gap Distribution",
                    labels={"age_gap":"Predicted age − chronological age (years)"})
st.plotly_chart(fig2, use_container_width=True)

sample = st.selectbox("Inspect a sample", df["sample_id"].astype(str))
row = df[df["sample_id"].astype(str) == sample].iloc[0]
c1, c2, c3 = st.columns(3)
c1.metric("Chronological age", f"{row.actual_age:.1f}")
c2.metric("Predicted age", f"{row.predicted_age:.1f}")
c3.metric("Age gap", f"{row.age_gap:+.1f} yrs")
