import argparse,logging
from config import DATA_RAW,LOGS
from database import initialize_database
from ingest import ingest_file
from analyze import run_analysis
from report import create_pdf
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--batch",choices=["all","1","2"],default="all")
    a=p.parse_args(); LOGS.mkdir(parents=True,exist_ok=True)
    logging.basicConfig(filename=LOGS/"pipeline.log",level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s")
    initialize_database()
    paths=[]
    if a.batch in ("all","1"): paths.append(DATA_RAW/"patients_batch_1.csv")
    if a.batch in ("all","2"): paths.append(DATA_RAW/"patients_batch_2.csv")
    for f in paths:
        if not f.exists(): raise FileNotFoundError(f"Missing {f}. Run python src/generate_data.py first.")
        result=ingest_file(f); logging.info("%s %s",f.name,result); print(f"{f.name}: {result}")
    r=run_analysis(); pdf=create_pdf(r); logging.info("Report created: %s",pdf)
    print(f"Valid records analysed: {r['n']:,}; Welch test p-value: {r['p']:.5f}")
    print(f"PDF report: {pdf}")
if __name__=="__main__": main()
