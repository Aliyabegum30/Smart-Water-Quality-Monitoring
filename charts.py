"""Vega-Lite charts (rendered by Streamlit itself, so no extra dependency)."""

import numpy as np
import pandas as pd
import streamlit as st

from styles import COLORS

_CONFIG = {
    "view": {"stroke": None},
    "axis": {"labelColor": COLORS["muted"], "titleColor": COLORS["text"], "gridColor": "#E8EFF5",
             "domainColor": "#CBD8E3", "tickColor": "#CBD8E3", "labelLimit": 220},
    "legend": {"labelColor": COLORS["text"], "orient": "bottom", "title": None},
}


def _render(data, spec, height=300):
    spec = {**spec, "config": _CONFIG, "background": "transparent"}
    with st.container(border=True):
        st.vega_lite_chart(data, spec, width="stretch", height=height, theme=None)


def line(data, x, y, x_title, y_title, y_domain=None, y_format=None, tooltip=(), color=None):
    """Trend over reading sequence. `tooltip` is a list of (field, title, type)."""
    y_enc = {"field": y, "type": "quantitative", "title": y_title,
             "scale": {"domain": y_domain} if y_domain else {"zero": False}}
    if y_format:
        y_enc["axis"] = {"format": y_format}
    spec = {
        "mark": {"type": "line", "color": color or COLORS["teal"], "strokeWidth": 2.5,
                 "point": {"filled": True, "size": 55, "color": color or COLORS["teal"]}},
        "encoding": {
            "x": {"field": x, "type": "quantitative", "title": x_title,
                  "scale": {"zero": False}, "axis": {"format": "d", "tickMinStep": 1}},
            "y": y_enc,
            "tooltip": [{"field": f, "title": t, "type": k} for f, t, k in tooltip],
        },
    }
    _render(data, spec)


def histogram(values, title, color=None, bins=30):
    counts, edges = np.histogram(values.dropna(), bins=bins)
    data = pd.DataFrame({"start": edges[:-1], "end": edges[1:], "count": counts})
    spec = {
        "mark": {"type": "bar", "color": color or COLORS["teal"], "binSpacing": 1},
        "encoding": {
            "x": {"field": "start", "type": "quantitative", "bin": {"binned": True},
                  "title": title, "scale": {"zero": False}},
            "x2": {"field": "end"},
            "y": {"field": "count", "type": "quantitative", "title": "Samples"},
            "tooltip": [
                {"field": "start", "title": "From", "type": "quantitative", "format": ".2f"},
                {"field": "end", "title": "To", "type": "quantitative", "format": ".2f"},
                {"field": "count", "title": "Samples", "type": "quantitative"},
            ],
        },
    }
    _render(data, spec)


def donut(data, category, value, domain, colors):
    spec = {
        "mark": {"type": "arc", "innerRadius": 70, "outerRadius": 115, "padAngle": 0.02},
        "encoding": {
            "theta": {"field": value, "type": "quantitative", "stack": True},
            "color": {"field": category, "type": "nominal",
                      "scale": {"domain": domain, "range": colors}},
            "tooltip": [{"field": category, "type": "nominal"},
                        {"field": value, "type": "quantitative"}],
        },
    }
    _render(data, spec)


def bar(data, category, value, title, horizontal=False, value_format=None, color=None):
    category_enc = {"field": category, "type": "nominal", "title": None, "sort": None,
                    "axis": {"labelAngle": 0}}
    value_enc = {"field": value, "type": "quantitative", "title": title}
    if value_format:
        value_enc["axis"] = {"format": value_format}
    spec = {
        "mark": {"type": "bar", "color": color or COLORS["teal"], "cornerRadiusEnd": 4},
        "encoding": {
            "x": value_enc if horizontal else category_enc,
            "y": category_enc if horizontal else value_enc,
            "tooltip": [{"field": category, "type": "nominal"},
                        {"field": value, "type": "quantitative", "format": value_format or ","}],
        },
    }
    _render(data, spec)


def grouped_bar(data, category, group, value, domain):
    spec = {
        "mark": {"type": "bar", "cornerRadiusEnd": 4},
        "encoding": {
            "x": {"field": category, "type": "nominal", "title": None, "sort": None,
                  "axis": {"labelAngle": 0}},
            "xOffset": {"field": group, "sort": domain},
            "y": {"field": value, "type": "quantitative", "title": "Score",
                  "scale": {"domain": [0, 1]}, "axis": {"format": "%"}},
            "color": {"field": group, "type": "nominal",
                      "scale": {"domain": domain, "range": [COLORS["aqua"], COLORS["navy"]]}},
            "tooltip": [{"field": group, "type": "nominal"}, {"field": category, "type": "nominal"},
                        {"field": value, "type": "quantitative", "format": ".2%"}],
        },
    }
    _render(data, spec, height=340)


def heatmap(correlation):
    order = list(correlation.columns)
    data = (
        correlation.rename_axis("row").reset_index()
        .melt(id_vars="row", var_name="column", value_name="r")
    )
    axis = {"title": None, "sort": order, "type": "nominal"}
    spec = {
        "encoding": {
            "x": {"field": "column", **axis, "axis": {"labelAngle": -40}},
            "y": {"field": "row", **axis},
            "tooltip": [{"field": "row", "type": "nominal"}, {"field": "column", "type": "nominal"},
                        {"field": "r", "type": "quantitative", "format": ".3f"}],
        },
        "layer": [
            {"mark": {"type": "rect"},
             "encoding": {"color": {"field": "r", "type": "quantitative",
                                    "scale": {"domain": [-1, 0, 1],
                                              "range": [COLORS["critical"], "#F7FAFC", COLORS["teal"]]},
                                    "legend": {"orient": "right"}}}},
            {"mark": {"type": "text", "fontSize": 10},
             "encoding": {"text": {"field": "r", "type": "quantitative", "format": ".2f"},
                          "color": {"condition": {"test": "abs(datum.r) > 0.55", "value": "#fff"},
                                    "value": COLORS["text"]}}},
        ],
    }
    _render(data, spec, height=460)
