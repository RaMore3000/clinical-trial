from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
from sqlalchemy import text
from database import engine
from config import REPORTS
def create_pdf(r):
    with engine.connect() as c:
        valid=c.execute(text("SELECT COUNT(*) FROM patients")).scalar()
        rejected=c.execute(text("SELECT COUNT(*) FROM rejected_records")).scalar()
        logs=c.execute(text("SELECT source_file,rows_received,rows_inserted,rows_rejected FROM ingestion_log ORDER BY run_id")).all()
    s=getSampleStyleSheet(); story=[Paragraph("Clinical Trial Data Intelligence Pipeline",s["Title"]),
      Paragraph("Synthetic educational data only — not medical evidence.",s["Italic"]),Spacer(1,12),
      Paragraph("1. Data quality and ingestion",s["Heading2"]),
      Paragraph(f"Valid records stored: {valid:,}<br/>Rejected records retained for review: {rejected:,}",s["BodyText"])]
    rows=[["File","Received","Inserted","Rejected"]]+[[x[0],str(x[1]),str(x[2]),str(x[3])] for x in logs]
    t=Table(rows,repeatRows=1); t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.lightgrey),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),5)]))
    story += [t,Spacer(1,12),Paragraph("2. Statistical comparison",s["Heading2"]),
      Paragraph(f"Drug A: n={r['drug_n']}, mean BP change={r['drug_mean']:.2f} mmHg<br/>Placebo: n={r['placebo_n']}, mean BP change={r['placebo_mean']:.2f} mmHg<br/>Welch t statistic={r['t']:.3f}; p-value={r['p']:.5f}",s["BodyText"]),
      Paragraph("Interpretation is limited to this synthetic dataset. Statistical significance does not establish clinical benefit or safety.",s["BodyText"]),
      Spacer(1,10),Image(str(r["chart"]),width=6*inch,height=3.4*inch),PageBreak(),
      Paragraph("3. Distribution and adverse-event summary",s["Heading2"]),Image(str(r["dist"]),width=6*inch,height=3.4*inch)]
    ar=[["Group","Adverse-event flag (%)"]]+[[x.treatment_group,f"{x.adverse_event_pct:.2f}%"] for x in r["adverse"].itertuples()]
    t2=Table(ar); t2.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.lightgrey),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),5)]))
    story += [t2,Spacer(1,12),Paragraph("Limitations",s["Heading2"]),Paragraph("Records are artificially generated; the treatment-group effect is programmed into the simulation. This is not validated for regulated clinical-trial use.",s["BodyText"])]
    out=REPORTS/"clinical_trial_summary.pdf"; SimpleDocTemplate(str(out),pagesize=A4).build(story); return out
