import json
import pandas as pd
from sqlalchemy import text
from database import engine,initialize_database
COLS=["patient_id","age","gender","treatment_group","baseline_systolic_bp","followup_systolic_bp","heart_rate","adverse_event","visit_date","batch_id"]
def check(r):
    e=[]
    if pd.isna(r["patient_id"]) or not str(r["patient_id"]).strip(): e.append("missing patient_id")
    if pd.isna(r["age"]) or not 18<=float(r["age"])<=100: e.append("age missing/outside 18-100")
    if r["gender"] not in ["Female","Male","Other"]: e.append("invalid gender")
    if r["treatment_group"] not in ["Drug A","Placebo"]: e.append("invalid treatment_group")
    for k in ["baseline_systolic_bp","followup_systolic_bp"]:
        if pd.isna(r[k]) or not 60<=float(r[k])<=250: e.append(f"{k} missing/outside 60-250")
    if pd.isna(r["heart_rate"]) or not 30<=float(r["heart_rate"])<=220: e.append("invalid heart_rate")
    if r["adverse_event"] not in [0,1]: e.append("adverse_event must be 0/1")
    if pd.isna(r["visit_date"]): e.append("missing visit_date")
    return e
def ingest_file(path):
    initialize_database()
    d=pd.read_csv(path)
    missing=set(COLS)-set(d.columns)
    if missing: raise ValueError(f"Missing columns: {sorted(missing)}")
    for k in ["age","baseline_systolic_bp","followup_systolic_bp","heart_rate","adverse_event"]:
        d[k]=pd.to_numeric(d[k],errors="coerce")
    inserted=rejected=0
    seen=set()
    with engine.begin() as c:
        for _,s in d.iterrows():
            r=s.to_dict(); pid=None if pd.isna(r["patient_id"]) else str(r["patient_id"])
            errors=check(r)
            if pid in seen: errors.append("duplicate ID within file")
            if pid: seen.add(pid)
            exists=bool(pid and c.execute(text("SELECT 1 FROM patients WHERE patient_id=:p"),{"p":pid}).first())
            if exists: errors.append("patient ID already in database")
            if errors:
                c.execute(text("INSERT INTO rejected_records(patient_id,source_batch,reason,record_json) VALUES(:p,:b,:e,:j)"),
                  {"p":pid,"b":str(r["batch_id"]),"e":"; ".join(errors),"j":json.dumps(r,default=str)})
                rejected+=1
            else:
                vals={k:(None if pd.isna(v) else v) for k,v in r.items()}
                c.execute(text("INSERT INTO patients(patient_id,age,gender,treatment_group,baseline_systolic_bp,followup_systolic_bp,heart_rate,adverse_event,visit_date,batch_id) VALUES(:patient_id,:age,:gender,:treatment_group,:baseline_systolic_bp,:followup_systolic_bp,:heart_rate,:adverse_event,:visit_date,:batch_id)"),vals)
                inserted+=1
        c.execute(text("INSERT INTO ingestion_log(source_file,rows_received,rows_inserted,rows_rejected) VALUES(:f,:n,:i,:r)"),
          {"f":path.name,"n":len(d),"i":inserted,"r":rejected})
    return {"received":len(d),"inserted":inserted,"rejected":rejected}
