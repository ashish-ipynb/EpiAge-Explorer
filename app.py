import streamlit as st

st.set_page_config(
    page_title="EpiAge Explorer",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1400px;}
[data-testid="stMetric"] {
    background: rgba(22, 101, 52, 0.06);
    border: 1px solid rgba(22, 101, 52, 0.18);
    padding: 16px;
    border-radius: 14px;
}
.hero {
    padding: 2rem;
    border-radius: 20px;
    background: linear-gradient(135deg, #0f5132 0%, #157347 55%, #1f8f5f 100%);
    color: white;
    margin-bottom: 1.5rem;
}
.hero h1 {font-size: 2.7rem; margin: 0 0 .4rem 0;}
.hero p {font-size: 1.1rem; opacity: .92; margin: 0;}
.small-note {opacity: .75; font-size: .9rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🧬 EpiAge Explorer</h1>
  <p>Interactive DNA methylation age prediction, age-gap analysis, and biomarker interpretation.</p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Individuals", "656")
c2.metric("CpGs measured", "≈485K")
c3.metric("Selected CpGs", "1,661")
c4.metric("Annotated genes", "1,187")

st.subheader("Model performance")
c1, c2, c3, c4 = st.columns(4)
c1.metric("CV MAE", "3.18 ± 0.20 yrs")
c2.metric("CV R²", "0.898 ± 0.032")
c3.metric("Held-out R²", "0.921")
c4.metric("Known markers recovered", "8 / 10")

st.markdown("""
### What this platform does
EpiAge Explorer turns an interpretable ElasticNet epigenetic clock into an interactive research application. 
Use the pages in the sidebar to inspect cohort predictions, explore CpG biomarkers and genes, examine pathway-level biology, and review model performance.

> **Research-use note:** The model estimates methylation-derived age from a healthy whole-blood cohort. 
> Age-gap values are exploratory and should not be interpreted as a clinical diagnosis or validated measure of disease risk.
""")

st.success(
    "Platform connected to exported model artifacts, "
    "held-out predictions, CpG annotations, and KEGG results."
)
