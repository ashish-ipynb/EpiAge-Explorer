import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.title("🧫 Gene Explorer")
st.caption(
    "Connect predictive CpGs to annotated genes and "
    "known epigenetic-aging biomarkers."
)

path = Path("data/cpg_features.csv")

if not path.exists():
    st.warning("Add `data/cpg_features.csv` first.")
    st.stop()

df = pd.read_csv(path)

GENE_COL = "UCSC_RefGene_Name"
CPG_COL = "cpg" if "cpg" in df.columns else "Name"
COEF_COL = (
    "coefficient"
    if "coefficient" in df.columns
    else "Coefficient"
)

if GENE_COL not in df.columns:
    st.error(f"Missing `{GENE_COL}` annotation column.")
    st.stop()

if CPG_COL not in df.columns:
    st.error("Could not find the CpG identifier column.")
    st.stop()

if COEF_COL not in df.columns:
    st.error("Could not find the coefficient column.")
    st.stop()

df[COEF_COL] = pd.to_numeric(
    df[COEF_COL],
    errors="coerce"
)

canonical = {
    "ELOVL2",
    "FHL2",
    "KLF14",
    "TRIM59",
    "PENK",
    "EDARADD",
    "OTUD7A",
    "ZNF518B",
    "NPTX2",
    "C1orf132",
}

genes = sorted({
    gene.strip()
    for value in df[GENE_COL].dropna().astype(str)
    for gene in value.split(";")
    if gene.strip()
})

if not genes:
    st.warning("No annotated genes found.")
    st.stop()

gene_upper_set = {g.upper() for g in genes}

annotated_mask = (
    df[GENE_COL].notna()
    & (df[GENE_COL].astype(str).str.strip() != "")
)

recovered = sorted(
    g for g in canonical
    if g.upper() in gene_upper_set
)

c1, c2, c3 = st.columns(3)

c1.metric(
    "Annotated CpGs",
    f"{annotated_mask.sum():,}"
)

c2.metric(
    "Unique gene symbols",
    f"{len(genes):,}"
)

c3.metric(
    "Canonical markers recovered",
    f"{len(recovered)} / 10"
)

st.divider()

default_index = (
    genes.index("ELOVL2")
    if "ELOVL2" in genes
    else 0
)

gene = st.selectbox(
    "Select a gene",
    genes,
    index=default_index
)

def contains_gene(value, target):
    if pd.isna(value):
        return False

    symbols = {
        x.strip().upper()
        for x in str(value).split(";")
        if x.strip()
    }

    return target.upper() in symbols

sub = df[
    df[GENE_COL].apply(
        lambda x: contains_gene(x, gene)
    )
].copy()

if gene.upper() in {
    x.upper() for x in canonical
}:
    st.success(
        f"{gene} is part of the canonical "
        "epigenetic-aging biomarker comparison set."
    )
else:
    st.info(
        f"{gene} is a model-associated annotated gene."
    )

c1, c2, c3 = st.columns(3)

c1.metric(
    "Associated selected CpGs",
    f"{len(sub):,}"
)

strongest = sub[COEF_COL].abs().max()

c2.metric(
    "Strongest |coefficient|",
    f"{strongest:.4f}"
    if pd.notna(strongest)
    else "N/A"
)

if "CHR" in sub.columns:
    chromosome_count = (
        sub["CHR"]
        .dropna()
        .astype(str)
        .nunique()
    )

    c3.metric(
        "Chromosomes represented",
        f"{chromosome_count}"
    )

st.divider()

plot_df = (
    sub
    .dropna(subset=[COEF_COL])
    .assign(
        abs_coef=lambda x: x[COEF_COL].abs()
    )
    .nlargest(20, "abs_coef")
    .sort_values(COEF_COL)
)

if not plot_df.empty:
    hover_cols = [
        c for c in [
            "CHR",
            "MAPINFO",
            "UCSC_RefGene_Group",
            "Relation_to_UCSC_CpG_Island"
        ]
        if c in plot_df.columns
    ]

    fig = px.bar(
        plot_df,
        x=COEF_COL,
        y=CPG_COL,
        orientation="h",
        title=f"Top CpG Contributions for {gene}",
        hover_data=hover_cols
    )

    fig.update_layout(
        xaxis_title="ElasticNet coefficient",
        yaxis_title="CpG site"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.subheader(f"CpGs associated with {gene}")

preferred_columns = [
    CPG_COL,
    COEF_COL,
    "CHR",
    "MAPINFO",
    "UCSC_RefGene_Name",
    "UCSC_RefGene_Group",
    "Relation_to_UCSC_CpG_Island",
    "Enhancer",
    "DHS",
]

display_columns = []

for col in preferred_columns:
    if (
        col in sub.columns
        and col not in display_columns
    ):
        display_columns.append(col)

table_df = (
    sub[display_columns]
    .copy()
)

table_df["_sort_abs"] = (
    sub.loc[
        table_df.index,
        COEF_COL
    ].abs()
)

table_df = (
    table_df
    .sort_values(
        "_sort_abs",
        ascending=False
    )
    .drop(
        columns="_sort_abs"
    )
)

st.dataframe(
    table_df,
    use_container_width=True,
    hide_index=True
)

st.divider()
st.subheader("Canonical Aging Biomarker Recovery")

marker_df = pd.DataFrame({
    "Gene": sorted(canonical)
})

marker_df["Recovered"] = (
    marker_df["Gene"]
    .apply(
        lambda g:
        "Yes"
        if g.upper() in gene_upper_set
        else "No"
    )
)

st.dataframe(
    marker_df,
    use_container_width=True,
    hide_index=True
)