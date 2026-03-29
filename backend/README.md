# Backend Runbook

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
```

## Run

```bash
uvicorn app.main:app --reload
```

Use `DATABASE_MODE=mongo` to run against MongoDB via `MONGO_URI` and `MONGO_DB_NAME`.

## Quality

```bash
black .
ruff check .
pytest
```
