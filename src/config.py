from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DATA_RAW=ROOT/"data"/"raw"
REPORTS=ROOT/"reports"
LOGS=ROOT/"logs"
DB_URL=f"sqlite:///{ROOT/'clinical_trial.db'}"
