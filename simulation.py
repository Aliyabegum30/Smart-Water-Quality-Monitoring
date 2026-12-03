
import pandas as pd

DATASET_PATH = "data/cleaned_water_dataset.csv"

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


def load_simulation_data():
    df = pd.read_csv(DATASET_PATH)

    missing = [col for col in FEATURES if col not in df.columns]

    if missing:
        raise ValueError(
            f"Dataset is missing columns: {missing}"
        )

    return df[FEATURES].dropna().reset_index(drop=True)


def get_reading(index):
    df = load_simulation_data()

    if len(df) == 0:
        raise ValueError("No valid readings found in dataset.")

    index = index % len(df)

    reading = df.iloc[index].to_dict()

    return reading, index
