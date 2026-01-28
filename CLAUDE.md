# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI-powered call center agent evaluation system. Transcribes call recordings (whisperX), optionally translates non-English transcripts, evaluates agent performance via LLM (Ollama + Llama 3.1), and provides a manager dashboard. The project is in early development (Phase 1-4 complete, Phases 5-10 pending).

## Commands

### Setup
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
pip install git+https://github.com/m-bain/whisperx.git
cp .env.example .env
docker-compose up -d          # Redis
createdb agent_evaluation
alembic upgrade head
ollama pull llama3.1:8b
```

### Run
```bash
uvicorn app.main:app --reload                              # FastAPI server
celery -A app.workers.celery_app worker --loglevel=info    # Celery worker
```

### Test / Lint
```bash
pytest                    # run all tests
pytest tests/test_foo.py  # run single test file
pytest -k "test_name"     # run single test by name
python test_api.py        # run API integration test
black .                   # format code
ruff check .              # lint
```

### Database Migrations
```bash
alembic revision --autogenerate -m "description"   # create migration
alembic upgrade head                                # apply migrations
alembic downgrade -1                                # rollback one step
python seed_data.py                                 # populate with test data
```

## Architecture

```
External System → [REST API /api/v1] → [Celery + Redis Queue] → [Worker]
                                                                    │
                                                          1. Transcribe (whisperX)
                                                          2. Translate (if non-English)
                                                          3. Evaluate (Ollama LLM)
                                                          4. Calculate Scores
                                                                    │
                                                                    ▼
                    Manager Dashboard ← [Web Routes] ← [PostgreSQL]
```

### Layer Structure

- **`app/api/`** — FastAPI REST API route handlers (prefix: `/api/v1`)
- **`app/models/`** — SQLAlchemy ORM models (UUID primary keys, async sessions via asyncpg)
- **`app/schemas/`** — Pydantic request/response schemas
- **`app/services/`** — Business logic (transcription, translation, evaluation)
- **`app/workers/`** — Celery task definitions and config (broker: Redis)
- **`app/web/`** — Server-side dashboard routes (Jinja2 templates)
- **`app/templates/`** — Jinja2 HTML templates
- **`app/config.py`** — Pydantic Settings, loads from `.env`
- **`app/database.py`** — SQLAlchemy async + sync engine/session setup
- **`alembic/`** — Database migration scripts

### Key Design Decisions

- **Dual database URLs**: async (`asyncpg`) for FastAPI, sync (`psycopg2`) for Alembic/Celery
- **Transcription is optional**: system accepts either audio files or pre-transcribed text
- **Speaker identification**: mono audio uses diarization (first speaker = agent), stereo uses channel separation (configurable), pre-transcribed text comes pre-labeled
- **Multi-language**: supports English, Spanish, Bangla; non-English transcripts are translated before evaluation
- **Evaluation criteria are team-specific**: each team can have its own criteria templates with weighted scoring items
- **Config via `get_settings()`**: LRU-cached Pydantic Settings instance; access with `from app.config import get_settings`

### Database Schema

Seven tables: `teams`, `agents`, `criteria_templates`, `criteria_items`, `evaluations`, `evaluation_scores`, `managers`. See `PLAN.md` for full schema details.

## Key Services

- **`transcription_service.py`** — Handles audio transcription with whisperX; supports mono (with diarization) and stereo (channel separation); lazy-loads models; optional/modular
- **`audio_service.py`** — Audio file processing and format handling
- **`team_service.py`** — Team CRUD operations
- **`agent_service.py`** — Agent CRUD operations
- **`criteria_service.py`** — Criteria template and item management

## Important Notes

- **Dependency injection**: Use `get_db()` for FastAPI routes, access sync sessions via `sync_engine` in Celery workers
- **whisperX is optional**: System gracefully handles missing whisperX installation; check `WHISPERX_AVAILABLE` flag
- **Model lazy-loading**: Transcription service loads ML models on first use to avoid startup overhead
- **Celery task timeout**: Tasks have 10-minute time limit (`task_time_limit=600`)
- **File uploads**: Audio files stored in `uploads/` directory (configurable via `UPLOAD_DIR`)
- **API versioning**: All REST endpoints prefixed with `/api/v1`
- **Interactive docs**: Available at http://localhost:8000/docs (Swagger UI)
- **Postman collections**: `Agent_Evaluation_API.postman_collection.json` and environment file available for testing
