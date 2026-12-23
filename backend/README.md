# Ghumantey Backend

FastAPI backend for Ghumantey. Full project setup is in the [root README](../README.md).

## Quick Start

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
# Fill DATABASE_URL and SECRET_KEY in .env
python -m uvicorn app.main:app --reload --port 8000
```

## Useful Commands

```bash
# Health check
curl http://127.0.0.1:8000/health

# API docs
open http://127.0.0.1:8000/docs

# Run tests (uses an isolated local SQLite database)
python -m pytest

# Apply database migrations (fresh databases / future migrations)
python -m alembic upgrade head
```

> Existing Neon database was created before Alembic. Verify its schema matches the baseline and
> mark it with `alembic stamp head` once; do not run `upgrade head` on an already-populated database.

## Environment Variables

See [.env.example](.env.example). Never commit `.env`.

## Documentation

- Product workflow and change log: `../docs/ghumantey/ghumantey-workflow.md`
- MVP baseline audit: `../docs/ghumantey/audit/MVP_BASELINE_AUDIT.md`
- Master plan: `../docs/ghumantey/Ghumantey_Master_Plan.md`
