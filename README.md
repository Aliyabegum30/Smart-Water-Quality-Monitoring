# 💧 AquaGuard - Smart Water Quality Monitoring and Contamination Alerts

## 1. Overview
A Streamlit application that screens water-quality readings with a trained Random Forest
classifier, flags unusual patterns with an Isolation Forest, stores every reading in SQLite and
raises model-based alerts. It is an **academic prototype**: readings are typed in or replayed from
a dataset. No physical sensors are connected, and a prediction does not certify that water is safe.

Pages: Dashboard, Manual Prediction, Live Simulation, Historical Readings, Alert Management,
Dataset Analytics.

## 2. Directory structure
```
├── app.py                  Entry point: theme, navigation, footer
├── services.py             Model loading, prediction, saving (moved unchanged from app.py)
├── database.py             SQLite operations (unchanged)
├── simulation.py           Dataset replay (unchanged)
├── styles.py               Colours and CSS
├── ui_components.py        Cards, tables, banners, sidebar
├── charts.py               Vega-Lite charts
├── views/                  One module per page
├── .streamlit/config.toml  Theme
├── models/                 water_model.pkl, anomaly_model.pkl, logistic_regression_model.pkl
├── data/                   cleaned_water_dataset.csv, model_comparison.csv,
│                           feature_importance.csv, water_quality_alerts.csv
├── requirements.txt        Unchanged
└── .gitignore              Unchanged
```

## 3. Python version
Python **3.12**.

## 4. Installation
```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```
The redesign uses current Streamlit features (`st.navigation`, `width="stretch"`, `st.html`).
It was checked against Streamlit **1.68.0**. `requirements.txt` does not pin Streamlit, so a fresh
install gets a suitable version; with an older existing install run `pip install -U streamlit`.

## 5. Run
From the project folder (the database and dataset use relative paths):
```
streamlit run app.py
```

## 6. Required files
| File | Used for |
|---|---|
| models/water_model.pkl | Potability prediction |
| models/anomaly_model.pkl | Anomaly detection |
| data/cleaned_water_dataset.csv | Form defaults, simulation, analytics |
| data/model_comparison.csv | Model performance chart |
| data/feature_importance.csv | Feature importance chart |
| data/water_quality_alerts.csv | Notebook anomaly results |

`models/logistic_regression_model.pkl` is kept but not loaded by the app.
`scikit-learn==1.6.1` must stay pinned; the models were saved with it (they fail to predict unpatched on 1.9.1).

## 7. Deploy on Streamlit Community Cloud
1. Copy these files over your repository, including `views/` and `.streamlit/`.
   (`.streamlit` is a hidden folder; check that it was uploaded.)
2. Commit and push. Using Git or GitHub Desktop is the most reliable way to keep folders.
3. The existing app redeploys with the same main file (`app.py`) and Python 3.12.
4. If the page shows an error about an unknown argument, reboot the app from "Manage app" and
   check the installed Streamlit version in the logs.

Tip: keep your current version on a branch first, so you can roll back.

## 8. Files changed
**Modified:** `app.py`.
**New:** `README.md`, `services.py`, `styles.py`, `ui_components.py`, `charts.py`, `views/*.py`,
`.streamlit/config.toml`.
**Unchanged:** `database.py`, `simulation.py`, `requirements.txt`, `.gitignore`, `models/`, `data/`.

## 9. Preserved functionality
- `load_models`, `load_dataset`, `get_cached_simulation_data`, `analyze_water` and
  `process_reading` are identical to the originals (moved to `services.py`).
- Same models, feature order, preprocessing, alert text, database schema and operations.
- Process Next Reading, Reset Simulation, Clear All Monitoring Records (with confirmation),
  both original CSV downloads, dataset preview, statistics and parameter selector.

Presentation-level behaviour changes:
- Manual inputs now reject negative values, and pH above 14; values outside the dataset range
  show a caution.
- "Normal Anomaly Status" is renamed "Normal Readings" (same calculation: no anomaly detected).
- "Critical" and "Warning" are display names for the two existing alert messages.
- Reset and Clear also empty the on-screen simulation history.
- No start/pause button: the simulation stays one reading per click.

## 10. Testing status and limitations
**Done** (without a running Streamlit server, which was not available):
- A test stand-in checked each Streamlit call against the 1.68.0 signatures and ran every page,
  with an empty and a populated database.
- Original and new app, given the same 43 manual and 60 simulated inputs, stored identical rows.
- Filters, sorting, CSV contents, reset and clear were exercised.
- The model run used scikit-learn 1.9.1 with a test-only compatibility patch, not 1.6.1 / Python
  3.12. The patch is not part of the project.
- Custom HTML cards were previewed in a plain browser page at desktop and phone widths.

**Still to check after deployment:**
- [ ] App starts and all six pages open from the sidebar
- [ ] Sidebar colours and active-page highlight
- [ ] All charts draw, including those inside the Dataset Analytics tabs
- [ ] Tables, date filter and CSV downloads in the browser
- [ ] One manual prediction and a few simulation steps
- [ ] Phone-width layout

**Things to know**
- The simulation replays the dataset, which includes training rows. Results on it do not measure
  accuracy.
- Notebook test results: Random Forest accuracy 67.1%, potable-class recall 29.7%.
- The SQLite file on Community Cloud is shared by all visitors and is not permanent.
- Timestamps use the server clock (usually UTC on the cloud).
