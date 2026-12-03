"""Replay of dataset rows, one reading per click. No physical sensors."""

import pandas as pd
import streamlit as st

import charts
from database import FEATURES
from services import get_cached_simulation_data, process_reading
from simulation import get_reading
from ui_components import (
    FEATURE_INFO, banner, cards, empty_state, feature_label, page_header, show_result,
)


def reset_simulation_state():
    st.session_state.simulation_index = 0
    st.session_state.last_simulation_result = None
    st.session_state.simulation_history = []


def render():
    page_header(
        "Monitoring", "Simulated Live Water Monitoring",
        "Replay readings from the cleaned dataset. Each click processes one new reading.",
    )
    banner(
        "Simulated monitoring environment",
        "Readings are replayed from a stored dataset, not measured by physical IoT sensors. "
        "The dataset includes rows used in model training, so this is not an accuracy test.",
    )

    st.session_state.setdefault("simulation_index", 0)
    st.session_state.setdefault("last_simulation_result", None)
    st.session_state.setdefault("simulation_history", [])

    try:
        simulation_data = get_cached_simulation_data()
    except Exception as error:
        st.error(f"Could not load simulation data: {error}")
        st.stop()

    st.write("")
    col1, col2 = st.columns([3, 1])
    process_button = col1.button(
        "Process Next Reading", type="primary", icon=":material/play_arrow:", width="stretch"
    )
    reset_button = col2.button("Reset Simulation", icon=":material/restart_alt:", width="stretch")

    if reset_button:
        reset_simulation_state()
        st.rerun()

    if process_button:
        try:
            with st.spinner("Processing simulated reading..."):
                values, index = get_reading(st.session_state.simulation_index)
                result = process_reading(values)
            st.session_state.last_simulation_result = (values, result, index)
            st.session_state.simulation_history.append({
                "sequence": st.session_state.simulation_index + 1,
                "dataset_row": index + 1,
                **values,
                "potable_probability": result[1],
                "anomaly_status": result[2],
                "alert": result[3],
            })
            st.session_state.simulation_index += 1
        except Exception as error:
            st.error(f"Simulation error: {error}")

    processed = st.session_state.simulation_index
    cards([
        {"label": "Simulation Status", "value": "In progress" if processed else "Ready",
         "tone": "success" if processed else "teal", "icon": "📡", "note": "Manual step mode"},
        {"label": "Readings Processed", "value": processed, "icon": "🔁", "note": "Since last reset"},
        {"label": "Next Reading Number", "value": processed + 1, "icon": "⏭️"},
        {"label": "Available Simulation Readings", "value": f"{len(simulation_data):,}", "icon": "🗂️"},
    ])

    if st.session_state.last_simulation_result is None:
        st.write("")
        empty_state("Waiting for the first reading", "Select Process Next Reading to begin.")
        return

    values, result, index = st.session_state.last_simulation_result

    st.subheader(f"Sensor Readings · Processed Reading #{index + 1}")
    cards(
        [
            {"label": feature_label(f, False), "value": f"{values[f]:,.2f}",
             "unit": FEATURE_INFO[f][1]}
            for f in FEATURES
        ],
        compact=True,
    )
    show_result(result)

    history = pd.DataFrame(st.session_state.simulation_history)
    if history.empty:
        return

    st.subheader("Session Trends")
    left, right = st.columns(2)
    with left:
        st.caption("Class 1 probability")
        charts.line(
            history[["sequence", "potable_probability"]], "sequence", "potable_probability",
            "Reading number", "Class 1 probability", y_domain=[0, 1], y_format="%",
            tooltip=[("sequence", "Reading", "quantitative"),
                     ("potable_probability", "Probability", "quantitative")],
        )
    with right:
        feature = st.selectbox("Sensor parameter", FEATURES, format_func=feature_label)
        charts.line(
            history[["sequence", feature]], "sequence", feature, "Reading number",
            feature_label(feature), color="#42B8A5",
            tooltip=[("sequence", "Reading", "quantitative"),
                     (feature, feature_label(feature), "quantitative")],
        )

    st.subheader("Reading History (this session)")
    table = history.iloc[::-1].copy()
    table.insert(
        1, "status",
        ["🔴 Non-potable alert" if a.startswith("Potentially") else
         "🟠 Anomaly" if s == "Anomaly" else "🟢 No alert"
         for a, s in zip(table["alert"], table["anomaly_status"])],
    )
    config = {f: st.column_config.NumberColumn(feature_label(f), format="%.2f") for f in FEATURES}
    config.update({
        "sequence": "Reading", "status": "Status", "dataset_row": "Dataset row",
        "potable_probability": st.column_config.ProgressColumn(
            "Class 1 probability", format="percent", min_value=0.0, max_value=1.0),
        "anomaly_status": "Anomaly status", "alert": "Alert",
    })
    st.dataframe(table, column_config=config, hide_index=True, width="stretch")
