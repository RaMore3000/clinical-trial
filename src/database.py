from sqlalchemy import create_engine,text
from config import DB_URL
engine=create_engine(DB_URL,future=True)
def initialize_database():
    statements=[
    "CREATE TABLE IF NOT EXISTS patients (patient_id TEXT PRIMARY KEY, age REAL, gender TEXT, treatment_group TEXT, baseline_systolic_bp REAL, followup_systolic_bp REAL, heart_rate REAL, adverse_event INTEGER, visit_date TEXT, batch_id TEXT, ingested_at TEXT DEFAULT CURRENT_TIMESTAMP)",
    "CREATE TABLE IF NOT EXISTS rejected_records (rejection_id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id TEXT, source_batch TEXT, reason TEXT, record_json TEXT, rejected_at TEXT DEFAULT CURRENT_TIMESTAMP)",
    "CREATE TABLE IF NOT EXISTS ingestion_log (run_id INTEGER PRIMARY KEY AUTOINCREMENT, source_file TEXT, rows_received INTEGER, rows_inserted INTEGER, rows_rejected INTEGER, run_at TEXT DEFAULT CURRENT_TIMESTAMP)"]
    with engine.begin() as c:
        for s in statements: c.execute(text(s))
