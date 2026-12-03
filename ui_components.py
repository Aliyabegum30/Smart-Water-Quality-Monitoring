"""Reusable presentation helpers. No business logic lives here."""

from html import escape

import pandas as pd
import streamlit as st

from database import FEATURES

# Alert strings produced by services.analyze_water (do not edit these).
ALERT_UNSAFE = "Potentially Unsafe - Verification Required"
ALERT_UNUSUAL = "Unusual Reading - Investigation Required"
ALERT_NONE = "No Model Alert - Testing Still Required"

# Display metadata for each model feature: (label, unit, help text).
FEATURE_INFO = {
    "ph": ("pH", "", "Acidity or alkalinity on a 0-14 scale; 7 is neutral."),
    "Hardness": ("Hardness", "mg/L", "Dissolved calcium and magnesium."),
    "Solids": ("Total Dissolved Solids", "ppm", "Total dissolved minerals and salts."),
    "Chloramines": ("Chloramines", "ppm", "Disinfectant formed from chlorine and ammonia."),
    "Sulfate": ("Sulfate", "mg/L", "Dissolved sulfate concentration."),
    "Conductivity": ("Conductivity", "μS/cm", "Ability to conduct electricity; rises with dissolved ions."),
    "Organic_carbon": ("Organic Carbon", "ppm", "Total carbon in organic compounds."),
    "Trihalomethanes": ("Trihalomethanes", "μg/L", "By-products of chlorine disinfection."),
    "Turbidity": ("Turbidity", "NTU", "Cloudiness caused by suspended particles."),
}


def feature_label(feature, with_unit=True):
    label, unit, _ = FEATURE_INFO[feature]
    return f"{label} ({unit})" if with_unit and unit else label


def severity(alert):
    """Display severity for an existing alert string."""
    if alert == ALERT_UNSAFE:
        return "Critical"
    if alert == ALERT_UNUSUAL:
        return "Warning"
    if alert == ALERT_NONE:
        return "No alert"
    return "Other"


SEVERITY_ICON = {"Critical": "🔴", "Warning": "🟠", "No alert": "🟢", "Other": "⚪"}
SEVERITY_TONE = {"Critical": "critical", "Warning": "warning", "No alert": "success", "Other": "info"}


# ---------------- Layout blocks ----------------

def sidebar(navigation):
    with st.sidebar:
        st.html(
            '<div class="ag-brand"><div class="ag-brand-name">💧 AquaGuard</div>'
            '<div class="ag-brand-sub">Smart Water Intelligence Platform</div></div>'
        )
        for group, pages in navigation.items():
            st.html(f'<div class="ag-nav-group">{escape(group.upper())}</div>')
            for page in pages:
                # st.page_link highlights the active page automatically.
                st.page_link(page, label=page.title, icon=page.icon, width="stretch")
        st.html(
            '<div class="ag-note"><b>Academic prototype</b><br>Uses trained machine-learning '
            "models and simulated dataset readings. No physical sensors are connected.</div>"
        )


def page_header(eyebrow, title, subtitle):
    st.html(
        f'<div class="ag-header"><div><div class="ag-eyebrow">{escape(eyebrow)}</div>'
        f'<div class="ag-title">{escape(title)}</div>'
        f'<div class="ag-subtitle">{escape(subtitle)}</div></div></div>'
    )


def footer():
    st.html(
        '<div class="ag-footer">Smart Water Quality Monitoring and Contamination Alerts '
        "| Academic Machine Learning Prototype</div>"
    )


def pill(text, tone="info"):
    return f'<span class="ag-pill {tone}">{escape(str(text))}</span>'


def cards(items, compact=False):
    """Responsive card grid. Each item: dict(label, value, note, tone, icon, unit, meter)."""
    html = []
    for item in items:
        unit = item.get("unit")
        unit_html = f'<span class="ag-card-unit">{escape(unit)}</span>' if unit else ""
        meter = item.get("meter")
        meter_html = (
            f'<div class="ag-meter"><div style="width:{meter * 100:.2f}%"></div></div>'
            if meter is not None else ""
        )
        note = item.get("note")
        note_html = f'<div class="ag-card-note">{escape(note)}</div>' if note else ""
        html.append(
            f'<div class="ag-card {item.get("tone", "")}"><div class="ag-card-head">'
            f'<span>{escape(item["label"])}</span><span>{item.get("icon", "")}</span></div>'
            f'<div class="ag-card-value">{escape(str(item["value"]))}{unit_html}</div>'
            f"{note_html}{meter_html}</div>"
        )
    grid = "ag-grid compact" if compact else "ag-grid"
    st.html(f'<div class="{grid}">{"".join(html)}</div>')


def banner(title, text, tone="info"):
    st.html(
        f'<div class="ag-banner {tone}"><strong>{escape(title)}</strong>{escape(text)}</div>'
    )


def empty_state(title, text):
    st.html(f'<div class="ag-empty"><strong>{escape(title)}</strong><span>{escape(text)}</span></div>')


def alert_feed(alerts):
    items = []
    for row in alerts.itertuples():
        level = severity(row.alert)
        items.append(
            f'<div class="ag-feed-item {SEVERITY_TONE[level]}"><div>'
            f'<div class="ag-feed-title">{escape(str(row.alert))}</div>'
            f'<div class="ag-feed-meta">Reading #{row.id} · {escape(str(row.timestamp))} · '
            f"Anomaly status: {escape(str(row.anomaly_status))}</div></div>"
            f"<div>{pill(level, SEVERITY_TONE[level])}</div></div>"
        )
    st.html("".join(items))


# ---------------- Tables ----------------

def readings_table(readings, columns=None, height="auto"):
    """Show database records with friendly headers; underlying data is untouched."""
    table = readings.copy()
    table.insert(
        1, "severity",
        [f"{SEVERITY_ICON[severity(a)]} {severity(a)}" for a in table["alert"]],
    )
    table["predicted_potability"] = table["predicted_potability"].map(
        {1: "Potable class", 0: "Non-potable class"}
    )
    config = {
        "id": st.column_config.NumberColumn("ID", format="%d"),
        "severity": "Severity",
        "timestamp": "Timestamp",
        "predicted_potability": "Prediction",
        "potable_probability": st.column_config.ProgressColumn(
            "Class 1 probability", format="percent", min_value=0.0, max_value=1.0
        ),
        "anomaly_status": "Anomaly status",
        "alert": "Alert",
    }
    for feature in FEATURES:
        config[feature] = st.column_config.NumberColumn(feature_label(feature), format="%.2f")
    st.dataframe(
        table,
        column_order=columns,
        column_config=config,
        hide_index=True,
        width="stretch",
        height=height,
    )


def reading_details(row):
    """Detail view for one stored record."""
    level = severity(row["alert"])
    banner(
        f"Reading #{int(row['id'])} · {row['timestamp']}",
        str(row["alert"]),
        SEVERITY_TONE[level],
    )
    cards(
        [
            {"label": feature_label(f, False), "value": f"{row[f]:,.2f}" if pd.notna(row[f]) else "—",
             "unit": FEATURE_INFO[f][1]}
            for f in FEATURES
        ],
        compact=True,
    )
    potable = int(row["predicted_potability"]) == 1
    st.caption(
        f"Prediction: {'Potable' if potable else 'Non-potable'} class · "
        f"Class 1 probability: {row['potable_probability'] * 100:.2f}% · "
        f"Anomaly status: {row['anomaly_status']}"
    )


# ---------------- Model result ----------------

def show_result(result):
    """Present the tuple returned by services.analyze_water / process_reading."""
    prediction, probability, anomaly_status, alert = result
    potable = prediction == 1
    anomaly = anomaly_status == "Anomaly"

    st.subheader("Analysis Result")
    cards([
        {"label": "Model Prediction", "value": "Potable class" if potable else "Non-potable class",
         "tone": "success" if potable else "critical", "icon": "💧"},
        {"label": "Class 1 Probability", "value": f"{probability * 100:.2f}%",
         "note": "Model probability of the potable class", "meter": probability, "icon": "📈"},
        {"label": "Anomaly Status", "value": anomaly_status,
         "tone": "warning" if anomaly else "success", "icon": "🔎"},
    ])

    level = severity(alert)
    next_step = {
        "Critical": "Risk: the model places this sample in the non-potable class. "
                    "Have the water verified by testing before any use.",
        "Warning": "Risk: the pattern is unusual compared with training data. "
                   "Check the measurements and investigate the source.",
        "No alert": "No model alert was raised. Routine testing is still required.",
    }.get(level, "")
    if anomaly and level == "Critical":
        next_step += " The reading is also flagged as an anomaly."
    st.write("")
    banner(alert, next_step, SEVERITY_TONE[level])

    st.caption(
        "A model prediction is only a screening result. It does not certify drinking-water "
        "safety. Laboratory testing and applicable standards are required."
    )
