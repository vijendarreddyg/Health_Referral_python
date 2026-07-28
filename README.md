# Health Referral Python

Python backend port of the Digital Hospital Referral System.

## Run Locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API exposes `/health`, `/api/v1/*`, and `/fhir/R4/*` routes.

