# Clinical Trial Data Intelligence Pipeline

Educational end-to-end Python + SQL workflow using synthetic clinical-trial-like data. Demonstrates batch ingestion, validation, duplicate handling, SQLite storage, statistical analysis, visualisations, PDF reporting and execution logs.

**Important:** All records are synthetic. The generator intentionally creates a simulated treatment-group difference. Outputs are not medical evidence and this project is not validated for regulated clinical-trial use.

## Setup (macOS)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Generate data
Default: 20,000 rows in batch 1 and 10,000 in batch 2.
```bash
python src/generate_data.py
```
To generate 100,000 + 50,000:
```bash
python src/generate_data.py --batch all --batch1-size 100000 --batch2-size 50000
```

## Run
```bash
python src/run_pipeline.py --batch all
```

## Demonstrate incremental loading
For a clean first run, remove `clinical_trial.db` if it already exists, then:
```bash
python src/generate_data.py
python src/run_pipeline.py --batch 1
python src/run_pipeline.py --batch 2
```
Run batch 2 again to demonstrate duplicate prevention. Duplicate IDs are rejected and logged rather than inserted twice.

## Outputs
- `clinical_trial.db`: SQLite database
- `reports/clinical_trial_summary.pdf`: report
- `reports/bp_change_by_group.png`: chart
- `reports/bp_change_distribution.png`: chart
- `logs/pipeline.log`: execution log

## Method
Calculates follow-up minus baseline systolic blood pressure and compares independent groups using Welch's two-sample t-test. Adverse-event flags are summarised descriptively.

## Production limitations
A real clinical-trial platform would additionally require approved analysis specifications, audit trails, access control, encryption, monitoring, validation, testing, controlled releases and relevant regulatory/privacy compliance.
