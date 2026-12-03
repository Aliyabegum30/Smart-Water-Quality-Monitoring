"""Landing dashboard. All numbers come from the SQLite database."""

from html import escape

import streamlit as st

import charts
from database import FEATURES, get_all_readings
from services import ANOMALY_PATH, DATA_PATH, MODEL_PATH
from ui_components import (
    ALERT_NONE, alert_feed, cards, empty_state, feature_label, pill, readings_table,
)


def _hero(readings):
    # File presence only: models are loaded lazily when a reading is analysed.
    missing = [p.name for p in (MODEL_PATH, ANOMALY_PATH, DATA_PATH) if not p.exists()]
    if missing:
        status = pill("Missing files: " + ", ".join(missing), "critical")
    else:
        status = pill("System ready · model files present", "success")
    last = readings["timestamp"].iloc[0] if not readings.empty else "No readings yet"
    st.html(
        '<div class="ag-hero"><div><div class="ag-eyebrow">💧 AquaGuard</div>'
        '<div class="ag-title">Smart Water Quality Monitoring and Contamination Alerts</div>'
        '<div class="ag-subtitle">Welcome. Monitor water-quality readings, detect unusual patterns '
        "and review model-based alerts from one place.</div></div>"
        f'<div class="ag-hero-side">{status}'
        f'<div class="ag-hero-meta">Last reading (server time): <b>{escape(str(last))}</b></div>'
        '<div class="ag-hero-meta">Simulated monitoring environment</div></div></div>'
    )


def render():
    readings = get_all_readings()
    _hero(readings)
    st.write("")

    total = len(readings)
    non_potable = int((readings["predicted_potability"] == 0).sum()) if total else 0
    anomalies = int((readings["anomaly_status"] == "Anomaly").sum()) if total else 0
    normal = total - anomalies

    cards([
        {"label": "Total Readings", "value": total, "icon": "📋", "tone": "teal",
         "note": "Stored in the database"},
        {"label": "Potentially Non-potable Readings", "value": non_potable, "icon": "⚠️",
         "tone": "critical", "note": "Predicted non-potable class"},
        {"label": "Anomalies Detected", "value": anomalies, "icon": "🔎", "tone": "warning",
         "note": "Flagged by Isolation Forest"},
        {"label": "Normal Readings", "value": normal, "icon": "✅", "tone": "success",
         "note": "No anomaly (may still be non-potable)"},
    ])

    if not total:
        st.write("")
        empty_state(
            "No monitoring records yet",
            "Open Manual Prediction or Live Simulation in the sidebar to create the first record.",
        )
        return

    ordered = readings.sort_values("id")
    left, right = st.columns(2)
    with left:
        st.subheader("Monitoring Activity")
        charts.line(
            ordered[["id", "timestamp", "potable_probability"]],
            "id", "potable_probability", "Reading ID", "Class 1 probability",
            y_domain=[0, 1], y_format="%",
            tooltip=[("id", "Reading", "quantitative"), ("timestamp", "Time", "nominal"),
                     ("potable_probability", "Probability", "quantitative")],
        )
    with right:
        st.subheader("Water Quality Trends")
        feature = st.selectbox(
            "Parameter", FEATURES, format_func=feature_label, label_visibility="collapsed"
        )
        charts.line(
            ordered[["id", "timestamp", feature]],
            "id", feature, "Reading ID", feature_label(feature), color="#42B8A5",
            tooltip=[("id", "Reading", "quantitative"), ("timestamp", "Time", "nominal"),
                     (feature, feature_label(feature), "quantitative")],
        )

    st.subheader("Recent Monitoring Records")
    readings_table(
        readings.head(10),
        columns=["id", "severity", "timestamp", "predicted_potability", "potable_probability",
                 "anomaly_status", *FEATURES],
    )

    st.subheader("Recent Alerts")
    alerts = readings[readings["alert"] != ALERT_NONE]
    if alerts.empty:
        empty_state("No alerts", "None of the stored readings raised a model alert.")
    else:
        alert_feed(alerts.head(5))
