"""Alert history, filtering, export and database management."""

import streamlit as st

from database import clear_readings, get_all_readings
from ui_components import (
    ALERT_NONE, cards, empty_state, page_header, reading_details, readings_table, severity,
)
from views.live_simulation import reset_simulation_state

SORT_OPTIONS = {
    "Newest first": ("id", False),
    "Oldest first": ("id", True),
    "Lowest class 1 probability": ("potable_probability", True),
    "Highest class 1 probability": ("potable_probability", False),
}


def _alert_history(alerts):
    levels = alerts["alert"].map(severity)

    cards([
        {"label": "Total Alerts", "value": len(alerts), "icon": "🔔", "tone": "teal"},
        {"label": "Critical Alerts", "value": int((levels == "Critical").sum()), "icon": "🔴",
         "tone": "critical", "note": "Potentially unsafe"},
        {"label": "Warning Alerts", "value": int((levels == "Warning").sum()), "icon": "🟠",
         "tone": "warning", "note": "Unusual reading only"},
        {"label": "Anomaly Alerts", "value": int((alerts["anomaly_status"] == "Anomaly").sum()),
         "icon": "🔎", "note": "May overlap with critical"},
    ])

    st.subheader("Alert History")
    c1, c2, c3 = st.columns(3)
    chosen_levels = c1.multiselect("Severity", sorted(levels.unique()), placeholder="All severities")
    chosen_status = c2.multiselect(
        "Anomaly status", sorted(alerts["anomaly_status"].unique()), placeholder="All statuses"
    )
    sort_by = c3.selectbox("Sort by", list(SORT_OPTIONS))

    view = alerts
    if chosen_levels:
        view = view[view["alert"].map(severity).isin(chosen_levels)]
    if chosen_status:
        view = view[view["anomaly_status"].isin(chosen_status)]
    column, ascending = SORT_OPTIONS[sort_by]
    view = view.sort_values(column, ascending=ascending)

    if view.empty:
        empty_state("No matching alerts", "Change the filters to see more records.")
    else:
        readings_table(
            view,
            columns=["id", "severity", "timestamp", "alert", "predicted_potability",
                     "potable_probability", "anomaly_status"],
        )
        with st.expander("Reading information"):
            chosen = st.selectbox("Alert reading ID", view["id"].tolist())
            reading_details(view[view["id"] == chosen].iloc[0])

    d1, d2 = st.columns(2)
    d1.download_button(
        "Download Alert Records",
        data=alerts.to_csv(index=False).encode("utf-8"),
        file_name="water_alerts.csv",
        mime="text/csv",
        icon=":material/download:",
        width="stretch",
    )
    d2.download_button(
        "Download Filtered View",
        data=view.to_csv(index=False).encode("utf-8"),
        file_name="water_alerts_filtered.csv",
        mime="text/csv",
        icon=":material/filter_alt:",
        disabled=view.empty,
        width="stretch",
    )


def render():
    page_header(
        "Intelligence", "Alert Management",
        "Review, filter and export the alerts raised for stored readings.",
    )

    if st.session_state.pop("records_cleared", False):
        st.success("Monitoring records cleared.")

    readings = get_all_readings()

    if readings.empty:
        empty_state("No alerts generated yet", "Alerts appear after readings are analyzed.")
    else:
        alerts = readings[readings["alert"] != ALERT_NONE]
        if alerts.empty:
            st.success("No model alerts in stored readings.")
        else:
            _alert_history(alerts)

    st.divider()
    with st.container(border=True):
        st.subheader("🗄️ Database Management")
        confirm_clear = st.checkbox(
            "I understand that clearing records permanently deletes all saved monitoring readings."
        )
        if st.button("Clear All Monitoring Records", disabled=not confirm_clear,
                     icon=":material/delete_forever:"):
            clear_readings()
            reset_simulation_state()
            st.session_state.records_cleared = True
            st.rerun()
