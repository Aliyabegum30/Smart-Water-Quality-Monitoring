"""Manual water-quality analysis form."""

import streamlit as st

from database import FEATURES
from services import load_dataset, process_reading
from ui_components import FEATURE_INFO, feature_label, page_header, show_result

# Visual grouping only. Model feature order is fixed by services.analyze_water.
GROUPS = [
    ("🌊 Physical Parameters", ["Turbidity", "Conductivity", "Solids"]),
    ("⚗️ Chemical Parameters", ["ph", "Hardness", "Chloramines", "Sulfate"]),
    ("🧫 Water Quality Parameters", ["Organic_carbon", "Trihalomethanes"]),
]


def render():
    page_header(
        "Monitoring", "Manual Water Quality Analysis",
        "Enter the nine water-quality parameters to generate a model-based screening result. "
        "Fields start at the dataset median.",
    )

    try:
        dataset = load_dataset()
        defaults = dataset[FEATURES].median()
    except Exception as error:
        st.error(f"Could not load dataset: {error}")
        st.stop()

    values = {}
    with st.form("manual_prediction_form"):
        for column, (title, features) in zip(st.columns(3), GROUPS):
            with column, st.container(border=True):
                st.subheader(title)
                for feature in features:
                    values[feature] = st.number_input(
                        feature_label(feature),
                        min_value=0.0,
                        max_value=14.0 if feature == "ph" else None,
                        value=float(defaults[feature]),
                        format="%.4f",
                        help=FEATURE_INFO[feature][2],
                    )
        submitted = st.form_submit_button(
            "Predict Water Quality", type="primary", icon=":material/water_drop:", width="stretch"
        )

    if not submitted:
        return

    try:
        with st.spinner("Analyzing water sample..."):
            result = process_reading(values)
    except Exception as error:
        st.error(f"Prediction failed: {error}")
        return

    st.success("Reading analyzed and saved successfully.")
    show_result(result)

    outside = [
        feature_label(f, False) for f in FEATURES
        if not dataset[f].min() <= values[f] <= dataset[f].max()
    ]
    if outside:
        st.warning(
            "Outside the range seen in the dataset, so treat the result with extra caution: "
            + ", ".join(outside)
        )
