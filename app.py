
import streamlit as st
import pandas as pd
import joblib

from pathlib import Path

from database import (
    initialize_database,
    save_reading,
    get_all_readings,
    clear_readings,
    FEATURES
)

from simulation import (
    load_simulation_data,
    get_reading
)


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Smart Water Monitoring",
    page_icon="💧",
    layout="wide"
)


# ==================================================
# 2. PATHS AND CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "water_model.pkl"
ANOMALY_PATH = BASE_DIR / "models" / "anomaly_model.pkl"
DATA_PATH = BASE_DIR / "data" / "cleaned_water_dataset.csv"

initialize_database()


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


# ==================================================
# 8. CUSTOM STYLING
# ==================================================

st.markdown("""
<style>

.main {
    background-color: #f5f8fc;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.metric-card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e4eaf2;
}

h1, h2, h3 {
    color: #12345a;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 9. SIDEBAR
# ==================================================

st.sidebar.title("💧 AquaGuard")

st.sidebar.caption(
    "Smart Water Quality Monitoring System"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Manual Prediction",
        "Live Simulation",
        "Alert Management",
        "Historical Readings",
        "Dataset Analytics"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Academic prototype using a trained ML model "
    "and simulated dataset readings."
)


# ==================================================
# 10. COMMON RESULT DISPLAY
# ==================================================

def show_result(result):

    (
        prediction,
        probability,
        anomaly_status,
        alert
    ) = result

    st.subheader("Analysis Result")

    col1, col2, col3 = st.columns(3)

    with col1:

        if prediction == 1:
            st.metric(
                "Model Prediction",
                "Potable class"
            )
        else:
            st.metric(
                "Model Prediction",
                "Non-potable class"
            )

    with col2:

        st.metric(
            "Class 1 Probability",
            f"{probability * 100:.2f}%"
        )

    with col3:

        st.metric(
            "Anomaly Status",
            anomaly_status
        )

    if prediction == 0 or anomaly_status == "Anomaly":

        st.warning(alert)

    else:

        st.success(alert)

    st.caption(
        "A model prediction is only a screening result. "
        "It does not certify drinking-water safety. "
        "Laboratory testing and applicable standards "
        "are required."
    )


# ==================================================
# 11. DASHBOARD
# ==================================================

if page == "Dashboard":

    st.title("💧 Smart Water Quality Dashboard")

    st.write(
        "Monitor water-quality readings, detect unusual "
        "patterns and generate model-based alerts."
    )

    readings = get_all_readings()

    total = len(readings)

    if total > 0:

        non_potable = int(
            (readings["predicted_potability"] == 0).sum()
        )

        anomalies = int(
            (readings["anomaly_status"] == "Anomaly").sum()
        )

        normal = total - anomalies

    else:

        non_potable = 0
        anomalies = 0
        normal = 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Readings", total)

    c2.metric(
        "Potentially Non-potable",
        non_potable
    )

    c3.metric(
        "Anomalies Detected",
        anomalies
    )

    c4.metric(
        "Normal Anomaly Status",
        normal
    )

    st.divider()

    st.subheader("Recent Monitoring Records")

    if total > 0:

        st.dataframe(
            readings.head(10),
            use_container_width=True,
            hide_index=True
        )

        chart_data = readings[
            ["timestamp", "potable_probability"]
        ].copy()

        chart_data["timestamp"] = pd.to_datetime(
            chart_data["timestamp"]
        )

        chart_data = chart_data.sort_values(
            "timestamp"
        )

        st.subheader("Monitoring Activity")

        st.line_chart(
            chart_data.set_index("timestamp")[
                ["potable_probability"]
            ]
        )

    else:

        st.info(
            "No monitoring records yet. Start with Manual "
            "Prediction or Live Simulation."
        )


# ==================================================
# 12. MANUAL PREDICTION
# ==================================================

elif page == "Manual Prediction":

    st.title("🧪 Manual Water Quality Analysis")

    st.write(
        "Enter the nine water-quality parameters to "
        "generate a model-based screening result."
    )

    try:

        dataset = load_dataset()

        defaults = dataset[FEATURES].median()

    except Exception as error:

        st.error(
            f"Could not load dataset: {error}"
        )

        st.stop()

    with st.form("manual_prediction_form"):

        st.subheader("Water Parameters")

        values = {}

        col1, col2, col3 = st.columns(3)

        for i, feature in enumerate(FEATURES):

            target_col = [
                col1,
                col2,
                col3
            ][i % 3]

            with target_col:

                values[feature] = st.number_input(
                    feature.replace("_", " ").title(),
                    value=float(defaults[feature]),
                    format="%.4f"
                )

        submitted = st.form_submit_button(
            "Analyze Water Quality",
            use_container_width=True
        )

    if submitted:

        try:

            result = process_reading(values)

            st.success(
                "Reading analyzed and saved successfully."
            )

            show_result(result)

        except Exception as error:

            st.error(
                f"Prediction failed: {error}"
            )


# ==================================================
# 13. LIVE SIMULATION
# ==================================================

elif page == "Live Simulation":

    st.title("📡 Simulated Live Water Monitoring")

    st.write(
        "Replay readings from the cleaned dataset. "
        "Each click processes one new reading."
    )

    if "simulation_index" not in st.session_state:

        st.session_state.simulation_index = 0

    if "last_simulation_result" not in st.session_state:

        st.session_state.last_simulation_result = None

    try:

        simulation_data = get_cached_simulation_data()

    except Exception as error:

        st.error(
            f"Could not load simulation data: {error}"
        )

        st.stop()

    st.metric(
        "Available Simulation Readings",
        len(simulation_data)
    )

    st.write(
        f"Next reading number: "
        f"{st.session_state.simulation_index + 1}"
    )

    col1, col2 = st.columns(2)

    with col1:

        process_button = st.button(
            "▶ Process Next Reading",
            use_container_width=True
        )

    with col2:

        reset_button = st.button(
            "↻ Reset Simulation",
            use_container_width=True
        )

    if reset_button:

        st.session_state.simulation_index = 0

        st.session_state.last_simulation_result = None

        st.rerun()

    if process_button:

        try:

            values, index = get_reading(
                st.session_state.simulation_index
            )

            result = process_reading(values)

            st.session_state.last_simulation_result = (
                values,
                result,
                index
            )

            st.session_state.simulation_index += 1

        except Exception as error:

            st.error(
                f"Simulation error: {error}"
            )

    if st.session_state.last_simulation_result is not None:

        (
            values,
            result,
            index
        ) = st.session_state.last_simulation_result

        st.subheader(
            f"Processed Reading #{index + 1}"
        )

        st.dataframe(
            pd.DataFrame([values]),
            use_container_width=True,
            hide_index=True
        )

        show_result(result)


# ==================================================
# 14. ALERT MANAGEMENT
# ==================================================

elif page == "Alert Management":

    st.title("🚨 Alert Management")

    readings = get_all_readings()

    if readings.empty:

        st.info("No alerts generated yet.")

    else:

        alerts = readings[
            readings["alert"] !=
            "No Model Alert - Testing Still Required"
        ]

        st.metric(
            "Total Alerts",
            len(alerts)
        )

        if not alerts.empty:

            st.dataframe(
                alerts[
                    [
                        "id",
                        "timestamp",
                        "predicted_potability",
                        "anomaly_status",
                        "alert"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            csv = alerts.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download Alert Records",
                data=csv,
                file_name="water_alerts.csv",
                mime="text/csv"
            )

        else:

            st.success(
                "No model alerts in stored readings."
            )

    st.divider()

    st.subheader("Database Management")

    confirm_clear = st.checkbox(
        "I understand that clearing records permanently "
        "deletes all saved monitoring readings."
    )

    if st.button(
        "Clear All Monitoring Records",
        disabled=not confirm_clear
    ):

        clear_readings()

        st.session_state.simulation_index = 0

        st.session_state.last_simulation_result = None

        st.success(
            "Monitoring records cleared."
        )

        st.rerun()


# ==================================================
# 15. HISTORICAL READINGS
# ==================================================

elif page == "Historical Readings":

    st.title("📋 Historical Water Readings")

    readings = get_all_readings()

    if readings.empty:

        st.info(
            "No historical readings available."
        )

    else:

        st.write(
            "All manual and simulated readings stored "
            "in the SQLite database."
        )

        st.dataframe(
            readings,
            use_container_width=True,
            hide_index=True
        )

        csv = readings.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download All Historical Readings",
            data=csv,
            file_name="historical_water_readings.csv",
            mime="text/csv"
        )


# ==================================================
# 16. DATASET ANALYTICS
# ==================================================

elif page == "Dataset Analytics":

    st.title("📊 Water Dataset Analytics")

    st.write(
        "Explore the cleaned dataset used for model "
        "training and simulation."
    )

    try:

        dataset = load_dataset()

    except Exception as error:

        st.error(
            f"Could not load dataset: {error}"
        )

        st.stop()

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Dataset Rows",
        len(dataset)
    )

    c2.metric(
        "Dataset Columns",
        len(dataset.columns)
    )

    if "Potability" in dataset.columns:

        c3.metric(
            "Potability Classes",
            dataset["Potability"].nunique()
        )

    st.subheader("Dataset Preview")

    st.dataframe(
        dataset.head(20),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Descriptive Statistics")

    st.dataframe(
        dataset[FEATURES].describe().round(3),
        use_container_width=True
    )

    st.subheader("Water Parameter Distributions")

    selected_feature = st.selectbox(
        "Select parameter",
        FEATURES
    )

    selected_values = dataset[
        selected_feature
    ].dropna()

    histogram = (
        pd.cut(
            selected_values,
            bins=30
        )
        .value_counts()
        .sort_index()
    )

    histogram_df = histogram.rename(
        "Frequency"
    ).reset_index()

    histogram_df["Range"] = (
        histogram_df["index"].astype(str)
        if "index" in histogram_df.columns
        else histogram_df.iloc[:, 0].astype(str)
    )

    histogram_df = histogram_df[
        ["Range", "Frequency"]
    ]

    st.bar_chart(
        histogram_df.set_index("Range")
    )

    if "Potability" in dataset.columns:

        st.subheader("Potability Distribution")

        counts = (
            dataset["Potability"]
            .value_counts()
            .sort_index()
        )

        counts.index = counts.index.map(
            {
                0: "Non-potable",
                1: "Potable"
            }
        )

        st.bar_chart(counts)


# ==================================================
# 17. FOOTER
# ==================================================

st.divider()

st.caption(
    "Smart Water Quality Monitoring and Contamination "
    "Alerts | Academic Machine Learning Prototype"
)
