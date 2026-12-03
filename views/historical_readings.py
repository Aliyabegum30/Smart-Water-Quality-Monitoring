"""Search, filter, inspect and export every stored reading."""

import pandas as pd
import streamlit as st

from database import get_all_readings
from ui_components import (
    empty_state, page_header, reading_details, readings_table, severity,
)

PREDICTIONS = {"Potable class": 1, "Non-potable class": 0}


def _matches(readings, query):
    """Case-insensitive plain-text search over the descriptive columns."""
    haystack = (
        "#" + readings["id"].astype(str) + " " + readings["timestamp"].astype(str) + " "
        + readings["alert"].astype(str) + " " + readings["anomaly_status"].astype(str) + " "
        + readings["alert"].map(severity)
    )
    return haystack.str.contains(query, case=False, regex=False)


def render():
    page_header(
        "Monitoring", "Historical Water Readings",
        "All manual and simulated readings stored in the SQLite database.",
    )

    readings = get_all_readings()
    if readings.empty:
        empty_state("No historical readings available", "Analyze a reading to start the history.")
        return

    dates = pd.to_datetime(readings["timestamp"], errors="coerce").dt.date
    first, last = dates.dropna().min(), dates.dropna().max()

    with st.container(border=True):
        c1, c2 = st.columns([3, 2])
        query = c1.text_input("Search", placeholder="ID (#12), date, alert text, severity...")
        period = c2.date_input("Date range", value=(first, last), min_value=first, max_value=last)
        c3, c4 = st.columns(2)
        predictions = c3.multiselect("Prediction", list(PREDICTIONS), placeholder="All predictions")
        statuses = c4.multiselect(
            "Anomaly status", sorted(readings["anomaly_status"].unique()), placeholder="All statuses"
        )

    mask = pd.Series(True, index=readings.index)
    if query.strip():
        mask &= _matches(readings, query.strip())
    # While a range is half-selected the widget returns only the start date.
    if isinstance(period, (tuple, list)) and period:
        start, end = period[0], period[-1]
        mask &= (dates >= start) & (dates <= end)
    if predictions:
        mask &= readings["predicted_potability"].isin([PREDICTIONS[p] for p in predictions])
    if statuses:
        mask &= readings["anomaly_status"].isin(statuses)
    view = readings[mask]

    st.caption(f"Showing {len(view):,} of {len(readings):,} records")

    if view.empty:
        empty_state("No matching records", "Try a different search or widen the filters.")
    else:
        readings_table(view, height=420)

    d1, d2 = st.columns(2)
    d1.download_button(
        "Download All Historical Readings",
        data=readings.to_csv(index=False).encode("utf-8"),
        file_name="historical_water_readings.csv",
        mime="text/csv",
        icon=":material/download:",
        width="stretch",
    )
    d2.download_button(
        "Download Filtered Readings",
        data=view.to_csv(index=False).encode("utf-8"),
        file_name="historical_water_readings_filtered.csv",
        mime="text/csv",
        icon=":material/filter_alt:",
        disabled=view.empty,
        width="stretch",
    )

    if not view.empty:
        st.subheader("Reading Details")
        chosen = st.selectbox("Reading ID", view["id"].tolist())
        reading_details(view[view["id"] == chosen].iloc[0])
