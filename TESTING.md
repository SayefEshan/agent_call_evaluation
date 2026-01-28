# Testing Guide

This guide walks through testing all implemented features (Phases 1-4).

## Prerequisites

1. **Python 3.11+**
2. **PostgreSQL** installed and running
3. **Docker** (for Redis)
4. **Ollama** (optional, for future phases)

## Setup Steps

### 1. Create Virtual Environment and Install Dependencies

```bash
cd /Users/sayef/Developer/agent-evaluation
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Optional: Install whisperX for transcription (Phase 4)
# pip install git+https://github.com/m-bain/whisperx.git
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` if needed (defaults should work for local testing):
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `TRANSCRIPTION_ENABLED` - Set to `false` if not installing whisperX

### 3. Start Redis

```bash
docker-compose up -d
```

Verify Redis is running:
```bash
docker ps
```

### 4. Create Database

```bash
createdb agent_evaluation
```

Or via psql:
```bash
psql -U postgres
CREATE DATABASE agent_evaluation;
\q
```

### 5. Run Database Migrations

```bash
alembic upgrade head
```

You should see output showing the migration being applied.

### 6. Load Seed Data

```bash
python seed_data.py
```

This creates:
- 2 teams (Sales Team, Support Team)
- 3 agents
- 2 criteria templates with evaluation items
- 1 manager account (manager@example.com / password123)

### 7. Start FastAPI Server

```bash
uvicorn app.main:app --reload
```

The server will start at `http://localhost:8000`

## Testing the API

### Option 1: Postman Collection (Recommended)

Import the Postman collection and environment:

1. **Import Collection**:
   - Open Postman
   - Click "Import" button
   - Select `Agent_Evaluation_API.postman_collection.json`
   - Click "Import"

2. **Import Environment**:
   - Click "Import" again
   - Select `Agent_Evaluation.postman_environment.json`
   - Click "Import"

3. **Select Environment**:
   - In top-right corner, select "Agent Evaluation - Local" environment

4. **Run Requests**:
   - Navigate through folders: Health & Info, Teams, Agents, Criteria
   - Click any request and hit "Send"
   - Variables (team_id, agent_id, etc.) are automatically set from responses

**Pro Tips**:
- Requests with test scripts automatically save IDs to variables
- Run "List Teams" first to populate `team_id`
- Run "List Agents" to populate `agent_id`
- Run "List Templates" to populate `template_id`
- Create requests will auto-update variables with new IDs

### Option 2: Interactive API Docs

Open your browser and go to:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

You can test all endpoints interactively from the Swagger UI.

### Option 3: cURL Commands

#### Health Check
```bash
curl http://localhost:8000/health
```

#### API Root
```bash
curl http://localhost:8000/api/v1/
```

#### List Teams
```bash
curl http://localhost:8000/api/v1/teams
```

#### Get Specific Team
```bash
# Replace {team_id} with an actual UUID from the list teams response
curl http://localhost:8000/api/v1/teams/{team_id}
```

#### Create a New Team
```bash
curl -X POST http://localhost:8000/api/v1/teams \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Technical Support",
    "description": "Handles technical issues"
  }'
```

#### List Agents
```bash
curl http://localhost:8000/api/v1/agents
```

#### List Agents by Team
```bash
# Replace {team_id} with actual UUID
curl "http://localhost:8000/api/v1/agents?team_id={team_id}"
```

#### Create a New Agent
```bash
# Replace {team_id} with actual UUID
curl -X POST http://localhost:8000/api/v1/agents \
  -H "Content-Type: application/json" \
  -d '{
    "team_id": "{team_id}",
    "name": "Alice Williams",
    "employee_id": "EMP004",
    "email": "alice.williams@example.com",
    "is_active": true
  }'
```

#### List Criteria Templates
```bash
curl http://localhost:8000/api/v1/criteria/templates
```

#### Get Specific Template with Items
```bash
# Replace {template_id} with actual UUID
curl http://localhost:8000/api/v1/criteria/templates/{template_id}
```

#### Create a Criteria Template with Items
```bash
# Replace {team_id} with actual UUID or use null for global template
curl -X POST http://localhost:8000/api/v1/criteria/templates \
  -H "Content-Type: application/json" \
  -d '{
    "team_id": "{team_id}",
    "name": "Custom Evaluation",
    "description": "Custom criteria template",
    "is_default": false,
    "criteria_items": [
      {
        "name": "Communication Skills",
        "description": "Clarity and professionalism in communication",
        "weight": 0.30,
        "scoring_type": "scale_5",
        "order": 1
      },
      {
        "name": "Problem Solving",
        "description": "Ability to solve customer problems",
        "weight": 0.40,
        "scoring_type": "scale_5",
        "order": 2
      },
      {
        "name": "Customer Satisfaction",
        "description": "Customer happiness at end of call",
        "weight": 0.30,
        "scoring_type": "scale_5",
        "order": 3
      }
    ]
  }'
```

### Option 4: Python Script

Save this as `test_api.py`:

```python
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    response = requests.get(f"{BASE_URL}/health")
    print("Health Check:", response.json())

def test_teams():
    # List teams
    response = requests.get(f"{BASE_URL}/api/v1/teams")
    teams = response.json()
    print(f"\nFound {len(teams)} teams")

    if teams:
        team = teams[0]
        print(f"First team: {team['name']} (ID: {team['id']})")
        return team['id']
    return None

def test_agents(team_id=None):
    # List agents
    url = f"{BASE_URL}/api/v1/agents"
    if team_id:
        url += f"?team_id={team_id}"

    response = requests.get(url)
    agents = response.json()
    print(f"\nFound {len(agents)} agents")

    for agent in agents:
        print(f"  - {agent['name']} ({agent['employee_id']})")

def test_criteria():
    # List criteria templates
    response = requests.get(f"{BASE_URL}/api/v1/criteria/templates")
    templates = response.json()
    print(f"\nFound {len(templates)} criteria templates")

    if templates:
        template = templates[0]
        print(f"First template: {template['name']}")
        print(f"  Items: {len(template['criteria_items'])}")

        for item in template['criteria_items']:
            print(f"    - {item['name']} (weight: {item['weight']})")

if __name__ == "__main__":
    test_health()
    team_id = test_teams()
    test_agents(team_id)
    test_criteria()
```

Run it:
```bash
python test_api.py
```

## Verify Database

You can also check the database directly:

```bash
psql -U postgres agent_evaluation

# List tables
\dt

# Check teams
SELECT id, name FROM teams;

# Check agents with team names
SELECT a.name, a.employee_id, t.name as team_name
FROM agents a
JOIN teams t ON a.team_id = t.id;

# Check criteria templates
SELECT ct.name, COUNT(ci.id) as item_count
FROM criteria_templates ct
LEFT JOIN criteria_items ci ON ct.id = ci.template_id
GROUP BY ct.id, ct.name;

# Exit
\q
```

## Testing Transcription Service (Phase 4)

If you installed whisperX:

```python
# test_transcription.py
from app.services.transcription_service import get_transcription_service

service = get_transcription_service()

if service.enabled:
    # Test with your audio file
    result = service.transcribe_audio(
        audio_path="path/to/your/audio.wav",
        enable_diarization=True
    )

    print(f"Language: {result['language']}")
    print(f"Transcript: {result['transcript']}")
    print(f"\nSegments ({len(result['segments'])}):")

    for seg in result['segments'][:5]:  # First 5 segments
        print(f"  [{seg['speaker']}] {seg['text']}")
else:
    print("Transcription service is disabled")
```

## Common Issues

### Database Connection Error
- Ensure PostgreSQL is running: `brew services list` (macOS) or `systemctl status postgresql` (Linux)
- Check credentials in `.env`

### Redis Connection Error
- Ensure Docker is running: `docker ps`
- Restart Redis: `docker-compose restart`

### Import Errors
- Ensure virtual environment is activated: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### Port Already in Use
- Change port: `uvicorn app.main:app --reload --port 8001`

## Next Steps

Once basic testing works, you can:
1. Test CRUD operations (Create, Update, Delete)
2. Test validation (try invalid data)
3. Test edge cases (non-existent IDs, etc.)
4. Move to Phase 5 (Translation Service)
