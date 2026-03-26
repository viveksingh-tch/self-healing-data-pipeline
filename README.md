# Self-Healing Data Pipeline with LLM-Assisted Schema Drift Detection

A local medallion architecture data pipeline that automatically detects schema drift, generates a SQL fix using a local LLM, and routes it to Slack for human approval before applying any changes.

## Problem Statement
Data pipelines break silently when upstream schemas change. By the time anyone notices, days of bad data have accumulated downstream. This pipeline detects drift immediately, drafts a fix, and gets human sign-off before anything is applied.

## Architecture
```
CSV/API → Python Ingestor → Postgres Bronze → Great Expectations
                                                      ↓
                                          Schema drift detected?
                                         ↙                    ↘
                                Postgres Silver          Airflow DAG
                            (clean data promoted)              ↓
                                                         Ollama LLM
                                                    (drafts SQL fix)
                                                              ↓
                                                       Slack Alert
                                                   (human reviews fix)
                                                              ↓
                                                    Flask Webhook Bot
                                                   (approve / reject)
```

## Stack
- **Postgres** — Bronze and Silver schemas (medallion architecture)
- **Python + pandas** — lightweight CSV/API ingestion
- **Great Expectations** — data quality validation and drift detection
- **Apache Airflow** — pipeline orchestration
- **Ollama + TinyLlama** — local LLM inference, no cloud dependency
- **Slack + Flask** — human-in-the-loop approval workflow
- **Docker** — all services containerized

## Project Structure
```
├── airflow/
│   ├── Dockerfile
│   └── dags/
│       ├── btrack_pipeline.py   # main DAG
│       ├── ingest.py            # ingestion script
│       └── validate.py          # GE validation script
├── ingestion/
│   ├── ingest.py
│   └── leads.csv
├── great_expectations/
│   └── validate.py
├── slack_bot/
│   ├── app.py                   # Flask webhook bot
│   └── Dockerfile
├── docker-compose.yml
├── init.sql
└── .env.example
```

## Setup

### Prerequisites
- Docker Desktop
- Python 3.11
- Ollama
- ngrok (for Slack webhooks)

### Environment Variables
Copy `.env.example` to `.env` and fill in your values:
```
POSTGRES_USER=btrack
POSTGRES_PASSWORD=btrack123
POSTGRES_DB=btrack_db
BRONZE_SCHEMA=bronze
SILVER_SCHEMA=silver
SLACK_TOKEN=your_slack_bot_token
SLACK_CHANNEL=your_channel_id
```

### Run
```bash
docker compose up -d
ollama pull tinyllama
ngrok http 5000
```

Then trigger the DAG from Airflow at `http://localhost:8080`.

## How It Works
1. Airflow runs the ingestion daily, loading raw data into Bronze
2. Great Expectations validates the data against defined expectations
3. If drift is detected, Airflow triggers Ollama to draft a SQL fix
4. The fix is posted to Slack for human review
5. On approval, the Flask bot executes the fix against Postgres
6. On rejection, the issue is flagged for manual investigation