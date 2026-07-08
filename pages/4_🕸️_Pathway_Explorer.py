import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.title("🕸️ Pathway Explorer")
st.caption("Explore enriched pathways linked to the methylation-derived aging signature.")
st.warning(
    "Interpretation note: pathways are ranked by nominal "
    "enrichment p-value. In this analysis, the displayed "
    "pathways did not remain significant at FDR < 0.05."
)

path = Path("data/kegg_pathways.csv")
if not path.exists():
    st.warning("Add `data/kegg_pathways.csv`. Recommended columns: pathway, p_value, adjusted_p_value, gene_count, genes.")
    st.stop()

df = pd.read_csv(path)
if "pathway" not in df.columns:
    st.error("Required column: pathway")
    st.stop()

if "p_value" in df.columns:
    import numpy as np
    df["minus_log10_p"] = -np.log10(df["p_value"].clip(lower=1e-300))
    fig = px.scatter(df.sort_values("minus_log10_p"),
                     x="minus_log10_p", y="pathway",
                     size="gene_count" if "gene_count" in df.columns else None,
                     hover_data=[c for c in ["adjusted_p_value","genes"] if c in df.columns],
                     title="KEGG Pathway Enrichment")
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(df, use_container_width=True, hide_index=True)
