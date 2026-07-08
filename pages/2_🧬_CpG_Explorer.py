import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.title("🧬 CpG Biomarker Explorer")
st.caption("Search and rank model-selected CpGs by ElasticNet coefficient magnitude.")

path = Path("data/cpg_features.csv")
if not path.exists():
    st.warning("Add `data/cpg_features.csv`. Recommended columns: cpg, coefficient, gene, chromosome, gene_region, island_context.")
    st.stop()

df = pd.read_csv(path)
if "cpg" not in df.columns or "coefficient" not in df.columns:
    st.error("Required columns: cpg, coefficient")
    st.stop()

df["abs_coefficient"] = df["coefficient"].abs()
query = st.text_input("Search CpG or gene")
view = df.copy()
if query:
    mask = view.astype(str).apply(lambda c: c.str.contains(query, case=False, na=False)).any(axis=1)
    view = view[mask]

top_n = st.slider("Top features to plot", 10, 50, 20)
top = view.nlargest(top_n, "abs_coefficient").sort_values("abs_coefficient")

fig = px.bar(top, x="coefficient", y="cpg", orientation="h",
             hover_data=[c for c in ["gene","chromosome","gene_region","island_context"] if c in top.columns],
             title=f"Top {top_n} CpGs by |ElasticNet coefficient|")
st.plotly_chart(fig, use_container_width=True)
st.dataframe(view.sort_values("abs_coefficient", ascending=False), use_container_width=True, hide_index=True)
