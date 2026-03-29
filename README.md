# Employee Team Management App

Centralized team management system with FastAPI + Mongo-compatible backend and React + Material UI frontend.

## Repository Structure

- `backend/` FastAPI REST API, service layer, schemas, tests
- `frontend/` React TypeScript app with role-aware pages and dashboard
- `infra/` Terraform phase-2 scaffold
- `scripts/` Deployment helper scripts

## Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Quality commands:

```bash
black .
ruff check .
pytest
```

## Frontend

```bash
cd frontend
npm install
npm start
```

Lint command:

```bash
npm run lint
```
