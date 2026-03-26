import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime
import os

DB_USER = "btrack"
DB_PASS = "btrack123"
DB_NAME = "btrack_db"
DB_HOST = "localhost"
DB_PORT = "5432"
SCHEMA  = "bronze"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

def ingest_csv(filepath: str, table_name: str):
    print(f"[{datetime.now()}] Reading {filepath}...")
    df = pd.read_csv(filepath)

    df["_ingested_at"] = datetime.now()
    df["_source_file"] = os.path.basename(filepath)

    print(f"[{datetime.now()}] Loaded {len(df)} rows. Preview:")
    print(df.head())

    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}"))

    df.to_sql(
        name=table_name,
        con=engine,
        schema=SCHEMA,
        if_exists="replace",
        index=False
    )
    print(f"[{datetime.now()}] Successfully written to {SCHEMA}.{table_name}")

if __name__ == "__main__":
    ingest_csv(
        filepath=r"D:\btrack-pipeline\ingestion\leads.csv",
        table_name="leads"
    )