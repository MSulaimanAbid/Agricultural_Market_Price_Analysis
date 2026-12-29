# CODE:33  Steps 3.4 and 3.7 - load the tables into BigQuery and read them back in three ways
"""Before running: sign in, then set GOOGLE_CLOUD_PROJECT (and GOOGLE_APPLICATION_CREDENTIALS if you use a key kept OUTSIDE this folder).
Every load REPLACES the table, so running this twice adds no duplicates. Usage: python load_bigquery.py <project folder>"""
import os
import sys
from pathlib import Path

import pandas as pd
import pandas_gbq
from google.cloud import bigquery

SCOPES = ["https://www.googleapis.com/auth/bigquery"]
project, folder = os.environ["GOOGLE_CLOUD_PROJECT"], Path(sys.argv[1]) / "data/processed/bigquery"
key = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
if key and not Path(key).is_file():
    print("No key file found, so the browser sign-in is used instead.")
    del os.environ["GOOGLE_APPLICATION_CREDENTIALS"]
    key = None
if key:
    from google.oauth2 import service_account
    cred = service_account.Credentials.from_service_account_file(key, scopes=SCOPES)
else:
    import pydata_google_auth                          # opens the browser to sign in with your own account
    cred = pydata_google_auth.get_user_credentials(SCOPES)
client = bigquery.Client(project=project, credentials=cred, location="US")
for ds in ("sales_dw", "survey"):
    client.create_dataset(bigquery.Dataset(f"{project}.{ds}"), exists_ok=True)

for name in ("transactions", "markets", "crops"):
    df = pd.read_csv(folder / f"{name}.csv", parse_dates=["load_data"] + (["date"] if name == "transactions" else []))
    pandas_gbq.to_gbq(df, f"sales_dw.{name}", project_id=project, credentials=cred, if_exists="replace", location="US")
    print("to_gbq:", name, len(df))

survey = pd.read_csv(folder / "survey_exploded.csv", parse_dates=["date", "load_data"])
pandas_gbq.to_gbq(survey, "survey.crops_by_day_gbq", project_id=project, credentials=cred, if_exists="replace", location="US")
job = client.load_table_from_dataframe(survey, f"{project}.survey.crops_by_day_client", job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE"))
job.result(); print("Official client: rows", job.output_rows, "| job ID", job.job_id)

table = f"{project}.sales_dw.transactions"
q = client.query(f"SELECT COUNT(*) AS n FROM `{table}`"); print("1. client.query:", list(q.result())[0].n, "| job ID", q.job_id)
print("2. client.list_rows:", client.list_rows(table).to_dataframe().shape)
print("3. pandas_gbq.read_gbq:", pandas_gbq.read_gbq(f"SELECT * FROM `{table}`", project_id=project, credentials=cred, location="US").shape)
print("Latest jobs:"); [print("  ", j.created.strftime("%Y-%m-%d %H:%M"), j.job_type, j.state, j.job_id) for j in client.list_jobs(max_results=8)]
