"""Backend services for AquaGuard.

Everything below the imports was moved here, unchanged, from the original
app.py so that the page modules can share it. No model, preprocessing,
prediction, alert or database logic has been edited.
"""

import streamlit as st
import pandas as pd
import joblib

from pathlib import Path

from database import (
    save_reading,
    FEATURES
)

from simulation import (
    load_simulation_data
)


# ==================================================
# 2. PATHS AND CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "water_model.pkl"
ANOMALY_PATH = BASE_DIR / "models" / "anomaly_model.pkl"
DATA_PATH = BASE_DIR / "data" / "cleaned_water_dataset.csv"


# ==================================================
# 3. LOAD TRAINED MODELS
# ==================================================

@st.cache_resource
def load_models():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Water model not found: {MODEL_PATH}"
        )

    if not ANOMALY_PATH.exists():
        raise FileNotFoundError(
            f"Anomaly model not found: {ANOMALY_PATH}"
        )

    water_model = joblib.load(MODEL_PATH)
    anomaly_model = joblib.load(ANOMALY_PATH)

    return water_model, anomaly_model


# ==================================================
# 4. LOAD DATASET ONLY WHEN REQUIRED
# ==================================================

@st.cache_data
def load_dataset():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    missing = [
        col for col in FEATURES
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Dataset is missing columns: {missing}"
        )

    return df


# ==================================================
# 5. CACHE SIMULATION DATA
# ==================================================

@st.cache_data
def get_cached_simulation_data():

    return load_simulation_data()


# ==================================================
# 6. PREDICTION FUNCTION
# ==================================================

def analyze_water(values):

    water_model, anomaly_model = load_models()

    input_df = pd.DataFrame(
        [[values[feature] for feature in FEATURES]],
        columns=FEATURES
    )

    prediction = int(
        water_model.predict(input_df)[0]
    )

    probability = 0.0

    if hasattr(water_model, "predict_proba"):

        probabilities = water_model.predict_proba(
            input_df
        )[0]

        classes = list(water_model.classes_)

        if 1 in classes:
            probability = float(
                probabilities[classes.index(1)]
            )

    anomaly_prediction = int(
        anomaly_model.predict(input_df)[0]
    )

    if prediction == 0:

        alert = (
            "Potentially Unsafe - "
            "Verification Required"
        )

    elif anomaly_prediction == -1:

        alert = (
            "Unusual Reading - "
            "Investigation Required"
        )

    else:

        alert = (
            "No Model Alert - "
            "Testing Still Required"
        )

    anomaly_status = (
        "Anomaly"
        if anomaly_prediction == -1
        else "Normal"
    )

    return (
        prediction,
        probability,
        anomaly_status,
        alert
    )


# ==================================================
# 7. SAVE A READING
# ==================================================

def process_reading(values):

    (
        prediction,
        probability,
        anomaly_status,
        alert
    ) = analyze_water(values)

    save_reading(
        values,
        prediction,
        probability,
        anomaly_status,
        alert
    )

    return (
        prediction,
        probability,
        anomaly_status,
        alert
    )
