import streamlit as st
import pandas as pd
import plotly.express as px

st.title("📊 Model Performance")
st.caption("Leakage-free cross-validation and model comparison.")

metrics = pd.DataFrame({
    "Model": ["ElasticNet", "XGBoost"],
    "MAE_mean": [3.18, 4.06],
    "MAE_sd": [0.20, 0.38],
    "R2_mean": [0.898, 0.864],
    "R2_sd": [0.032, 0.018],
})
c1, c2 = st.columns(2)
with c1:
    fig = px.bar(metrics, x="Model", y="MAE_mean", error_y="MAE_sd", title="CV MAE — lower is better")
    st.plotly_chart(fig, use_container_width=True)
with c2:
    fig = px.bar(metrics, x="Model", y="R2_mean", error_y="R2_sd", title="CV R² — higher is better")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("""
### Leakage-free evaluation protocol
Within each cross-validation fold, CpG–age correlations are recomputed using only the training fold; 
the top 5,000 CpGs are selected; scaling is fit on the training fold; and the model is evaluated on the untouched validation fold.

This avoids allowing validation samples to influence feature selection.
""")
