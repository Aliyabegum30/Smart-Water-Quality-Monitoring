"""Analytics from the project's dataset and exported notebook results."""

import pandas as pd
import streamlit as st

import charts
from database import FEATURES
from services import BASE_DIR, load_dataset
from ui_components import cards, empty_state, feature_label, page_header

COMPARISON_PATH = BASE_DIR / "data" / "model_comparison.csv"
IMPORTANCE_PATH = BASE_DIR / "data" / "feature_importance.csv"
NOTEBOOK_ALERTS_PATH = BASE_DIR / "data" / "water_quality_alerts.csv"
CLASS_NAMES = {0: "Non-potable", 1: "Potable"}


@st.cache_data
def _load_export(path):
    return pd.read_csv(path)


def _export(path):
    """Notebook export, or None with a notice if the file is absent."""
    if not path.exists():
        empty_state("Result file not found", f"Add data/{path.name} to show this section.")
        return None
    return _load_export(str(path))


def _overview(dataset):
    st.subheader("Dataset Preview")
    st.dataframe(dataset.head(20), hide_index=True, width="stretch")
    st.subheader("Descriptive Statistics")
    st.dataframe(dataset[FEATURES].describe().round(3), width="stretch")
    st.subheader("Median, Variance and Skew")
    st.dataframe(
        dataset[FEATURES].agg(["median", "var", "skew"]).T.round(3), width="stretch"
    )


def _distributions(dataset):
    left, right = st.columns(2)
    if "Potability" in dataset.columns:
        with left:
            st.subheader("Water Potability")
            counts = dataset["Potability"].map(CLASS_NAMES).value_counts()
            counts = counts.rename_axis("Class").reset_index(name="Samples")
            charts.donut(counts, "Class", "Samples", ["Non-potable", "Potable"],
                         ["#10243A", "#42B8A5"])
    with right:
        st.subheader("pH Distribution")
        charts.histogram(dataset["ph"], "pH")

    left, right = st.columns(2)
    with left:
        st.subheader("Turbidity Distribution")
        charts.histogram(dataset["Turbidity"], "Turbidity (NTU)", color="#42B8A5")
    with right:
        st.subheader("Any Parameter")
        feature = st.selectbox("Select parameter", FEATURES, format_func=feature_label)
        charts.histogram(dataset[feature], feature_label(feature))

    if "Potability" in dataset.columns:
        st.subheader("Parameter Summary by Potability Class")
        summary = dataset.groupby(dataset["Potability"].map(CLASS_NAMES))[FEATURES].mean()
        st.dataframe(summary.T.rename(columns=lambda c: f"Mean ({c})").round(3), width="stretch")


def _correlations(dataset):
    st.subheader("Correlation Heatmap")
    columns = FEATURES + (["Potability"] if "Potability" in dataset.columns else [])
    charts.heatmap(dataset[columns].corr())
    st.caption("Pearson correlation. Values near zero indicate little linear relationship.")


def _models():
    st.subheader("Model Performance Comparison")
    comparison = _export(COMPARISON_PATH)
    if comparison is not None:
        long = comparison.melt(id_vars="Model", var_name="Metric", value_name="Score")
        charts.grouped_bar(long, "Metric", "Model", "Score", comparison["Model"].tolist())
        st.dataframe(comparison.round(4), hide_index=True, width="stretch")
        st.caption(
            "Test-set results exported from the project notebook. Precision, recall and F1 refer "
            "to the potable class. The app predicts with the Random Forest model."
        )

    st.subheader("Random Forest Feature Importance")
    importance = _export(IMPORTANCE_PATH)
    if importance is not None:
        importance = importance.sort_values("Importance", ascending=False)
        importance["Parameter"] = importance["Feature"].map(lambda f: feature_label(f, False))
        charts.bar(importance[["Parameter", "Importance"]], "Parameter", "Importance",
                   "Importance", horizontal=True, value_format=".3f")


def _anomalies():
    st.subheader("Anomaly Detection Results")
    results = _export(NOTEBOOK_ALERTS_PATH)
    if results is None:
        return
    total = len(results)
    anomalies = int((results["Anomaly_Status"] == "Anomaly").sum())
    cards([
        {"label": "Test Readings Evaluated", "value": f"{total:,}", "tone": "teal"},
        {"label": "Normal", "value": f"{total - anomalies:,}", "tone": "success"},
        {"label": "Anomalies", "value": f"{anomalies:,}", "tone": "warning"},
        {"label": "Anomaly Rate", "value": f"{anomalies / total:.2%}" if total else "—"},
    ])
    st.write("")
    counts = results["Alert"].value_counts().rename_axis("Alert").reset_index(name="Readings")
    charts.bar(counts, "Alert", "Readings", "Readings", horizontal=True)
    st.caption(
        "Offline results exported from the project notebook (Isolation Forest, test split). "
        "They are separate from the readings stored by this app."
    )


def render():
    page_header(
        "Intelligence", "Water Dataset Analytics",
        "Explore the cleaned dataset (missing values median-filled) and the model results.",
    )

    try:
        dataset = load_dataset()
    except Exception as error:
        st.error(f"Could not load dataset: {error}")
        st.stop()

    items = [
        {"label": "Dataset Rows", "value": f"{len(dataset):,}", "tone": "teal", "icon": "🗂️"},
        {"label": "Dataset Columns", "value": len(dataset.columns), "icon": "🧮"},
    ]
    if "Potability" in dataset.columns:
        items.append({"label": "Potability Classes", "value": dataset["Potability"].nunique(),
                      "icon": "💧"})
        items.append({"label": "Potable Share", "value": f"{dataset['Potability'].mean():.1%}",
                      "tone": "success", "icon": "📊"})
    cards(items)
    st.write("")

    tabs = st.tabs(["Overview", "Distributions", "Correlations", "Model Performance", "Anomalies"])
    with tabs[0]:
        _overview(dataset)
    with tabs[1]:
        _distributions(dataset)
    with tabs[2]:
        _correlations(dataset)
    with tabs[3]:
        _models()
    with tabs[4]:
        _anomalies()
