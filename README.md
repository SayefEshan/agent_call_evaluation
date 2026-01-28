# Agent Evaluation System

AI-powered call center agent evaluation system using FastAPI, whisperX, and Ollama.

## Features

- Audio transcription with speaker diarization (whisperX)
- Multi-language support (English, Spanish, Bangla)
- Dynamic evaluation criteria per team
- LLM-based evaluation with detailed feedback
- Async processing with Celery
- Manager dashboard

## Requirements

- Python 3.11+
- PostgreSQL
- Redis
- Ollama (with llama3.1 model)

## Setup

1. **Clone and create virtual environment**
```bash
cd agent-evaluation
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Install whisperX** (requires separate installation)
```bash
pip install git+https://github.com/m-bain/whisperx.git
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

4. **Start Redis**
```bash
docker-compose up -d
```

5. **Create database**
```bash
createdb agent_evaluation
```

6. **Run migrations**
```bash
alembic upgrade head
```

7. **Seed database (optional)**
```bash
python seed_data.py
```

8. **Start Ollama and pull model**
```bash
ollama pull llama3.1:8b
```

9. **Run the application**
```bash
# Terminal 1: FastAPI server
uvicorn app.main:app --reload

# Terminal 2: Celery worker
celery -A app.workers.celery_app worker --loglevel=info
```

## Quick Start

For automated setup:
```bash
./quick_setup.sh
```

Then start the server:
```bash
uvicorn app.main:app --reload
```

Test the API:
```bash
# Option 1: Python test script
python test_api.py

# Option 2: Import Postman collection
# Import Agent_Evaluation_API.postman_collection.json and
# Agent_Evaluation.postman_environment.json into Postman

# Option 3: Interactive docs
# Open http://localhost:8000/docs
```

## API Endpoints

### Core
- `GET /health` - Health check
- `GET /api/v1/` - API info

### Teams
- `POST /api/v1/teams` - Create team
- `GET /api/v1/teams` - List teams
- `GET /api/v1/teams/{id}` - Get team
- `PUT /api/v1/teams/{id}` - Update team
- `DELETE /api/v1/teams/{id}` - Delete team

### Agents
- `POST /api/v1/agents` - Create agent
- `GET /api/v1/agents` - List agents (filterable by team)
- `GET /api/v1/agents/{id}` - Get agent
- `PUT /api/v1/agents/{id}` - Update agent
- `DELETE /api/v1/agents/{id}` - Delete agent

### Criteria
- `POST /api/v1/criteria/templates` - Create template
- `GET /api/v1/criteria/templates` - List templates
- `GET /api/v1/criteria/templates/{id}` - Get template
- `PUT /api/v1/criteria/templates/{id}` - Update template
- `DELETE /api/v1/criteria/templates/{id}` - Delete template
- `POST /api/v1/criteria/templates/{id}/items` - Create item
- `GET /api/v1/criteria/templates/{id}/items` - List items
- `GET /api/v1/criteria/items/{id}` - Get item
- `PUT /api/v1/criteria/items/{id}` - Update item
- `DELETE /api/v1/criteria/items/{id}` - Delete item

Interactive API documentation: http://localhost:8000/docs

See [TESTING.md](TESTING.md) for detailed testing guide.

## Project Structure

```
agent-evaluation/
├── app/
│   ├── api/          # REST API routes
│   ├── models/       # SQLAlchemy models
│   ├── schemas/      # Pydantic schemas
│   ├── services/     # Business logic
│   ├── web/          # Dashboard routes
│   ├── workers/      # Celery tasks
│   └── templates/    # Jinja2 templates
├── alembic/          # Database migrations
├── static/           # CSS, JS
├── uploads/          # Audio files
└── tests/            # Test files
```
