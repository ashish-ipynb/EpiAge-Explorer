import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
from pathlib import Path

# ============================================================
# PAGE CONFIG
# ============================================================

st.title("🔮 Age Prediction")
st.caption(
    "Run the deployed ElasticNet epigenetic clock on real "
    "held-out samples or upload a compatible methylation profile."
)

# ============================================================
# PATHS
# ============================================================

MODEL_PATH = Path("models/epiage_pipeline.joblib")
FEATURES_PATH = Path("models/model_features.csv")
DEMO_PATH = Path("data/demo_samples.csv.gz")
PREDICTIONS_PATH = Path("data/predictions.csv")

# ============================================================
# VALIDATE REQUIRED FILES
# ============================================================

missing_files = []

for path in [
    MODEL_PATH,
    FEATURES_PATH,
]:
    if not path.exists():
        missing_files.append(str(path))

if missing_files:
    st.error(
        "Required prediction artifacts are missing:\n\n"
        + "\n".join(missing_files)
    )
    st.stop()

# ============================================================
# LOAD ARTIFACTS
# ============================================================

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_features():
    return (
        pd.read_csv(FEATURES_PATH)["cpg"]
        .astype(str)
        .tolist()
    )


@st.cache_data
def load_demo_samples():
    if DEMO_PATH.exists():
        return pd.read_csv(DEMO_PATH)
    return None


@st.cache_data
def load_saved_predictions():
    if PREDICTIONS_PATH.exists():
        return pd.read_csv(PREDICTIONS_PATH)
    return None


model = load_model()
features = load_features()
demo_df = load_demo_samples()
saved_predictions = load_saved_predictions()

# ============================================================
# MODEL SUMMARY
# ============================================================

c1, c2, c3 = st.columns(3)

c1.metric(
    "Model input CpGs",
    f"{len(features):,}"
)

c2.metric(
    "Model type",
    "ElasticNet"
)

c3.metric(
    "CV MAE",
    "3.18 ± 0.20 yrs"
)

st.divider()

# ============================================================
# MODE SELECTOR
# ============================================================

mode = st.radio(
    "Prediction mode",
    [
        "Demo Sample",
        "Upload Profile"
    ],
    horizontal=True
)

# ============================================================
# HELPER FUNCTION
# ============================================================

def make_prediction(input_df):
    """
    Run prediction while preserving the exact ordered
    5,000-CpG feature structure expected by the model.
    """

    X = input_df[features].copy()

    # Ensure numeric beta values
    X = X.apply(
        pd.to_numeric,
        errors="coerce"
    )

    if X.isna().any().any():
        missing_count = int(
            X.isna().sum().sum()
        )

        raise ValueError(
            f"Input contains {missing_count:,} "
            "missing or non-numeric beta values."
        )

    prediction = model.predict(X)

    return float(prediction[0])


# ============================================================
# DEMO SAMPLE MODE
# ============================================================

if mode == "Demo Sample":

    st.subheader("Held-Out Sample Prediction")

    st.markdown(
        """
        Select a subject from the held-out test set. The model
        receives that subject's **5,000 CpG beta values** and
        generates a methylation-derived age estimate.
        """
    )

    if demo_df is None:
        st.warning(
            "`data/demo_samples.csv.gz` was not found."
        )
        st.stop()

    # --------------------------------------------
    # Validate demo structure
    # --------------------------------------------

    required_meta = {
        "sample_id",
        "actual_age"
    }

    if not required_meta.issubset(
        demo_df.columns
    ):
        st.error(
            "Demo file must contain "
            "`sample_id` and `actual_age`."
        )
        st.stop()

    missing_features = [
        f for f in features
        if f not in demo_df.columns
    ]

    if missing_features:
        st.error(
            f"Demo dataset is missing "
            f"{len(missing_features):,} "
            "required model CpGs."
        )

        with st.expander(
            "Show first missing CpGs"
        ):
            st.write(
                missing_features[:50]
            )

        st.stop()

    # --------------------------------------------
    # Subject selector
    # --------------------------------------------

    sample_ids = (
        demo_df["sample_id"]
        .astype(str)
        .tolist()
    )

    selected_id = st.selectbox(
        "Select held-out subject",
        sample_ids
    )

    selected_row = demo_df[
        demo_df["sample_id"]
        .astype(str)
        == str(selected_id)
    ].iloc[[0]]

    actual_age = float(
        selected_row["actual_age"].iloc[0]
    )

    # --------------------------------------------
    # Preview before prediction
    # --------------------------------------------

    c1, c2 = st.columns(2)

    c1.metric(
        "Selected subject",
        selected_id
    )

    c2.metric(
        "Chronological age",
        f"{actual_age:.1f} yrs"
    )

    # --------------------------------------------
    # Predict button
    # --------------------------------------------

    if st.button(
        "🧬 Predict Methylation-Derived Age",
        type="primary",
        use_container_width=True
    ):

        try:
            with st.spinner(
                "Running 5,000-CpG profile "
                "through the ElasticNet model..."
            ):

                predicted_age = make_prediction(
                    selected_row
                )

            age_gap = (
                predicted_age - actual_age
            )

            absolute_error = abs(age_gap)

            st.success(
                "Prediction completed successfully."
            )

            st.divider()

            # ------------------------------------
            # Main result metrics
            # ------------------------------------

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Chronological Age",
                f"{actual_age:.1f} yrs"
            )

            c2.metric(
                "Predicted Age",
                f"{predicted_age:.1f} yrs"
            )

            c3.metric(
                "Age Gap",
                f"{age_gap:+.1f} yrs"
            )

            # ------------------------------------
            # Interpretation
            # ------------------------------------

            st.subheader(
                "Prediction Interpretation"
            )

            if age_gap > 5:
                st.warning(
                    "This sample shows a positive "
                    "methylation-derived age deviation "
                    "greater than 5 years."
                )

            elif age_gap < -5:
                st.info(
                    "This sample shows a negative "
                    "methylation-derived age deviation "
                    "greater than 5 years in magnitude."
                )

            else:
                st.success(
                    "The predicted age is relatively "
                    "close to chronological age."
                )

            st.caption(
                "Age gap = predicted methylation-derived "
                "age − chronological age. This is an "
                "exploratory model residual and is not "
                "a clinical diagnosis."
            )

            # ------------------------------------
            # Gauge visualization
            # ------------------------------------

            max_age = max(
                105,
                actual_age + 15,
                predicted_age + 15
            )

            fig = go.Figure()

            fig.add_trace(
                go.Indicator(
                    mode="gauge+number",
                    value=predicted_age,
                    number={
                        "suffix": " yrs",
                        "valueformat": ".1f"
                    },
                    title={
                        "text":
                        "Predicted Methylation-Derived Age"
                    },
                    gauge={
                        "axis": {
                            "range": [0, max_age]
                        },
                        "bar": {
                            "thickness": 0.28
                        },
                        "threshold": {
                            "line": {
                                "width": 4
                            },
                            "thickness": 0.8,
                            "value": actual_age
                        }
                    }
                )
            )

            fig.update_layout(
                height=360,
                margin=dict(
                    l=30,
                    r=30,
                    t=70,
                    b=20
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.caption(
                "The threshold marker indicates the "
                "subject's chronological age."
            )

            # ------------------------------------
            # Compare with previously exported
            # prediction
            # ------------------------------------

            if saved_predictions is not None:

                match = saved_predictions[
                    saved_predictions[
                        "sample_id"
                    ].astype(str)
                    == str(selected_id)
                ]

                if not match.empty:

                    stored_pred = float(
                        match[
                            "predicted_age"
                        ].iloc[0]
                    )

                    difference = abs(
                        predicted_age
                        - stored_pred
                    )

                    with st.expander(
                        "Prediction reproducibility check"
                    ):

                        st.write(
                            f"**Current model prediction:** "
                            f"{predicted_age:.4f}"
                        )

                        st.write(
                            f"**Previously exported prediction:** "
                            f"{stored_pred:.4f}"
                        )

                        st.write(
                            f"**Absolute difference:** "
                            f"{difference:.8f}"
                        )

                        if difference < 1e-5:
                            st.success(
                                "Prediction reproduced "
                                "successfully."
                            )
                        else:
                            st.warning(
                                "Current prediction differs "
                                "from the previously exported "
                                "prediction. Check model and "
                                "feature consistency."
                            )

            # ------------------------------------
            # Technical details
            # ------------------------------------

            with st.expander(
                "Technical prediction details"
            ):

                st.write(
                    f"**Subject:** {selected_id}"
                )

                st.write(
                    f"**Input CpGs:** "
                    f"{len(features):,}"
                )

                st.write(
                    "**Model:** ElasticNet pipeline"
                )

                st.write(
                    f"**Absolute prediction error:** "
                    f"{absolute_error:.2f} years"
                )

                st.write(
                    "**Input type:** Held-out "
                    "whole-blood methylation profile"
                )

        except Exception as e:

            st.error(
                "Prediction failed."
            )

            st.exception(e)


# ============================================================
# UPLOAD PROFILE MODE
# ============================================================

else:

    st.subheader(
        "Upload Methylation Profile"
    )

    st.markdown(
        """
        Upload a compatible one-sample methylation profile.
        The file must contain all **5,000 CpGs** required by
        the deployed model.
        """
    )

    upload_format = st.radio(
        "CSV format",
        [
            "Long format: cpg, beta",
            "Wide format: CpGs as columns"
        ]
    )

    uploaded = st.file_uploader(
        "Upload one-sample CpG profile CSV",
        type="csv"
    )

    if uploaded is not None:

        try:
            raw = pd.read_csv(uploaded)

            st.subheader("Uploaded File Preview")

            st.dataframe(
                raw.head(10),
                use_container_width=True,
                hide_index=True
            )

            # ------------------------------------
            # LONG FORMAT
            # ------------------------------------

            if upload_format.startswith(
                "Long format"
            ):

                required_cols = {
                    "cpg",
                    "beta"
                }

                if not required_cols.issubset(
                    raw.columns
                ):
                    st.error(
                        "Long-format CSV must contain "
                        "columns named `cpg` and `beta`."
                    )
                    st.stop()

                sample_series = (
                    raw
                    .drop_duplicates(
                        subset="cpg",
                        keep="first"
                    )
                    .set_index("cpg")["beta"]
                )

                missing = [
                    f for f in features
                    if f not in sample_series.index
                ]

                if missing:
                    st.error(
                        f"Missing {len(missing):,} "
                        "required CpGs."
                    )

                    with st.expander(
                        "Show first missing CpGs"
                    ):
                        st.write(
                            missing[:50]
                        )

                    st.stop()

                X_upload = pd.DataFrame(
                    [[
                        sample_series[f]
                        for f in features
                    ]],
                    columns=features
                )

            # ------------------------------------
            # WIDE FORMAT
            # ------------------------------------

            else:

                missing = [
                    f for f in features
                    if f not in raw.columns
                ]

                if missing:
                    st.error(
                        f"Missing {len(missing):,} "
                        "required CpGs."
                    )

                    with st.expander(
                        "Show first missing CpGs"
                    ):
                        st.write(
                            missing[:50]
                        )

                    st.stop()

                X_upload = (
                    raw[features]
                    .iloc[[0]]
                    .copy()
                )

            # ------------------------------------
            # Optional chronological age
            # ------------------------------------

            chronological_age = st.number_input(
                "Chronological age (optional)",
                min_value=0.0,
                max_value=120.0,
                value=0.0,
                step=1.0
            )

            # ------------------------------------
            # Predict
            # ------------------------------------

            if st.button(
                "🧬 Run Prediction",
                type="primary",
                use_container_width=True
            ):

                predicted_age = make_prediction(
                    X_upload
                )

                st.success(
                    "Prediction completed."
                )

                c1, c2 = st.columns(2)

                c1.metric(
                    "Predicted Age",
                    f"{predicted_age:.1f} yrs"
                )

                if chronological_age > 0:

                    gap = (
                        predicted_age
                        - chronological_age
                    )

                    c2.metric(
                        "Exploratory Age Gap",
                        f"{gap:+.1f} yrs"
                    )

                else:

                    c2.metric(
                        "Model Input CpGs",
                        f"{len(features):,}"
                    )

                st.caption(
                    "This prediction is for research "
                    "and educational use only."
                )

        except Exception as e:

            st.error(
                "Could not process the uploaded file."
            )

            st.exception(e)


# ============================================================
# FOOTNOTE
# ============================================================

st.divider()

st.caption(
    "EpiAge Explorer • ElasticNet-based methylation age "
    "estimation • Whole-blood GSE40279 cohort • "
    "Research use only"
)