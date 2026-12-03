
import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "water_monitoring.db"

FEATURES = [
    "ph",
    "Hardness",
    "Solids",
    "Chloramines",
    "Sulfate",
    "Conductivity",
    "Organic_carbon",
    "Trihalomethanes",
    "Turbidity"
]


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    feature_columns = ", ".join(
        [f'"{feature}" REAL' for feature in FEATURES]
    )

    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS water_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            {feature_columns},
            predicted_potability INTEGER,
            potable_probability REAL,
            anomaly_status TEXT,
            alert TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_reading(
    values,
    prediction,
    probability,
    anomaly_status,
    alert
):
    conn = get_connection()
    cursor = conn.cursor()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    columns = (
        ["timestamp"]
        + FEATURES
        + [
            "predicted_potability",
            "potable_probability",
            "anomaly_status",
            "alert"
        ]
    )

    placeholders = ", ".join(["?"] * len(columns))

    query = f"""
        INSERT INTO water_readings ({", ".join(columns)})
        VALUES ({placeholders})
    """

    data = (
        [timestamp]
        + [float(values[f]) for f in FEATURES]
        + [
            int(prediction),
            float(probability),
            anomaly_status,
            alert
        ]
    )

    cursor.execute(query, data)

    conn.commit()
    conn.close()


def get_all_readings():
    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM water_readings ORDER BY id DESC",
        conn
    )

    conn.close()
    return df


def clear_readings():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM water_readings")

    conn.commit()
    conn.close()
