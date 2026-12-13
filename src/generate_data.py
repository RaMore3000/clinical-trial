import argparse
import numpy as np
import pandas as pd
from config import DATA_RAW

def make_batch(n, start, batch, rng):
    ids=np.arange(start,start+n)
    group=rng.choice(["Drug A","Placebo"],n)
    baseline=rng.normal(140,15,n).round(1)
    change=np.where(group=="Drug A",rng.normal(-9,12,n),rng.normal(-3,12,n))
    df=pd.DataFrame({
      "patient_id":[f"P{x:07d}" for x in ids],
      "age":np.clip(rng.normal(50,13,n).round(),18,85),
      "gender":rng.choice(["Female","Male","Other"],n,p=[.49,.49,.02]),
      "treatment_group":group,
      "baseline_systolic_bp":baseline,
      "followup_systolic_bp":np.maximum(70,baseline+change).round(1),
      "heart_rate":rng.normal(76,10,n).round(1),
      "adverse_event":rng.choice([0,1],n,p=[.88,.12]),
      "visit_date":(pd.Timestamp("2026-01-01")+pd.to_timedelta(rng.integers(0,180,n),unit="D")).strftime("%Y-%m-%d"),
      "batch_id":batch})
    return df

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--batch",choices=["all","1","2"],default="all")
    p.add_argument("--batch1-size",type=int,default=20000)
    p.add_argument("--batch2-size",type=int,default=10000)
    a=p.parse_args()
    DATA_RAW.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(42)
    if a.batch in ("all","1"):
        d=make_batch(a.batch1_size,1,"batch_1",rng)
        if len(d)>5:
            d.loc[0,"age"]=np.nan
            d.loc[1,"baseline_systolic_bp"]=500
            d.loc[2,"patient_id"]=d.loc[3,"patient_id"]
            d.loc[4,"treatment_group"]="Drug C"
        d.to_csv(DATA_RAW/"patients_batch_1.csv",index=False)
        print(f"Batch 1 created: {len(d):,} rows")
    if a.batch in ("all","2"):
        d=make_batch(a.batch2_size,a.batch1_size+1,"batch_2",rng)
        if len(d)>2:
            d.loc[0,"heart_rate"]=np.nan
            d.loc[1,"followup_systolic_bp"]=-10
        d.to_csv(DATA_RAW/"patients_batch_2.csv",index=False)
        print(f"Batch 2 created: {len(d):,} rows")
if __name__=="__main__": main()
