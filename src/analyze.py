import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sqlalchemy import text
from database import engine
from config import REPORTS
def run_analysis():
    REPORTS.mkdir(parents=True,exist_ok=True)
    d=pd.read_sql(text("SELECT * FROM patients"),engine)
    if d.empty: raise RuntimeError("No valid records. Ingest a batch first.")
    d["bp_change"]=d.followup_systolic_bp-d.baseline_systolic_bp
    summary=d.groupby("treatment_group").bp_change.agg(["count","mean","std"]).reset_index()
    a=d.loc[d.treatment_group=="Drug A","bp_change"].dropna()
    b=d.loc[d.treatment_group=="Placebo","bp_change"].dropna()
    test=stats.ttest_ind(a,b,equal_var=False)
    adverse=d.groupby("treatment_group").adverse_event.mean().mul(100).reset_index(name="adverse_event_pct")
    ax=summary.plot(x="treatment_group",y="mean",kind="bar",legend=False,rot=0,title="Mean systolic BP change by group")
    ax.set_ylabel("Follow-up minus baseline (mmHg)"); ax.set_xlabel("Treatment group")
    plt.tight_layout(); chart=REPORTS/"bp_change_by_group.png"; plt.savefig(chart,dpi=150); plt.close()
    ax=d.boxplot(column="bp_change",by="treatment_group"); ax.set_title("Distribution of BP change"); ax.set_xlabel("Group"); ax.set_ylabel("Change (mmHg)")
    plt.suptitle(""); plt.tight_layout(); dist=REPORTS/"bp_change_distribution.png"; plt.savefig(dist,dpi=150); plt.close()
    return {"n":len(d),"drug_n":len(a),"placebo_n":len(b),"drug_mean":a.mean(),"placebo_mean":b.mean(),
      "t":test.statistic,"p":test.pvalue,"summary":summary,"adverse":adverse,"chart":chart,"dist":dist}
