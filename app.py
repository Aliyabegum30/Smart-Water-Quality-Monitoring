"""AquaGuard - Smart Water Quality Monitoring and Contamination Alerts.

Entry point: page configuration, theme, navigation and footer.
Page layouts live in views/, backend logic in services.py, database.py
and simulation.py.
"""

import streamlit as st

from database import initialize_database
from styles import apply_styles
from ui_components import footer, sidebar
from views import (
    alert_management,
    dashboard,
    dataset_analytics,
    historical_readings,
    live_simulation,
    manual_prediction,
)

st.set_page_config(
    page_title="AquaGuard | Smart Water Intelligence",
    page_icon="💧",
    layout="wide",
)

initialize_database()
apply_styles()


# ---------------- Navigation ----------------

def _page(module, title, icon, url_path, default=False):
    return st.Page(
        module.render,
        title=title,
        icon=f":material/{icon}:",
        url_path=url_path,
        default=default,
    )


NAVIGATION = {
    "Overview": [
        _page(dashboard, "Dashboard", "dashboard", "dashboard", default=True),
    ],
    "Monitoring": [
        _page(manual_prediction, "Manual Prediction", "science", "manual-prediction"),
        _page(live_simulation, "Live Simulation", "sensors", "live-simulation"),
        _page(historical_readings, "Historical Readings", "history", "historical-readings"),
    ],
    "Intelligence": [
        _page(alert_management, "Alert Management", "notifications_active", "alert-management"),
        _page(dataset_analytics, "Dataset Analytics", "monitoring", "dataset-analytics"),
    ],
}

# The built-in menu is hidden so the sidebar can show branding above the groups.
current_page = st.navigation(
    [page for group in NAVIGATION.values() for page in group],
    position="hidden",
)

sidebar(NAVIGATION)
current_page.run()
footer()
