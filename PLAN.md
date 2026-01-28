# AI-Powered Call Center Evaluation System

## Project Overview

An automated system that evaluates call center agent performance using AI. It transcribes call recordings and evaluates them against dynamic, team-specific criteria to generate scores and feedback.

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Web Framework | FastAPI | REST API + Web routes |
| Database | PostgreSQL | Primary data store |
| ORM | SQLAlchemy + Alembic | Database operations + migrations |
| Queue | Celery + Redis | Async job processing |
| Transcription | whisperX | Speech-to-text + speaker diarization |
| LLM | Ollama + Llama 3.1 | AI evaluation engine |
| Frontend | Jinja2 + Tailwind CSS | Server-side rendered dashboard |
| Authentication | FastAPI-Users or custom JWT | Manager login |
| File Storage | Local filesystem | Audio file storage |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CALL EVALUATION SYSTEM                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  External System ──▶ [REST API] ──▶ [Celery Queue] ──▶ [Worker]            │
│                                                              │              │
│                                                              ▼              │
│                                                    ┌─────────────────┐      │
│                                                    │ 1. Transcribe   │      │
│                                                    │    (whisperX)   │      │
│                                                    └────────┬────────┘      │
│                                                              │              │
│                                                              ▼              │
│                                                    ┌─────────────────┐      │
│                                                    │ 2. Translate    │      │
│                                                    │ (if non-English)│      │
│                                                    └────────┬────────┘      │
│                                                              │              │
│                                                              ▼              │
│                                                    ┌─────────────────┐      │
│                                                    │ 3. Evaluate     │      │
│                                                    │    (LLM)        │      │
│                                                    └────────┬────────┘      │
│                                                              │              │
│                                                              ▼              │
│  Manager Dashboard ◀── [Web Routes] ◀── [Database] ◀────────┘              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Transcription Service Design

The transcription module is **optional and modular**. Your system can:

### Option A: Use Built-in Transcription
```
External System ──▶ [Upload Audio] ──▶ Our System ──▶ Transcribe ──▶ Evaluate
```

### Option B: Bypass Transcription (External handles it)
```
External System ──▶ [Send Transcript directly] ──▶ Our System ──▶ Evaluate
```

### Speaker Identification
- **Mono audio**: whisperX diarization → First speaker labeled as "agent"
- **Stereo audio**: Channel separation → Configurable which channel is agent
- **Pre-transcribed**: Already labeled by external system

---

## Database Schema

### Tables

#### 1. teams
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| name | VARCHAR(255) | Team name (Sales, Support, Tech) |
| description | TEXT | Optional description |
| created_at | TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | Last update |

#### 2. agents
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| team_id | UUID | Foreign key to teams |
| name | VARCHAR(255) | Agent full name |
| employee_id | VARCHAR(100) | External employee ID |
| email | VARCHAR(255) | Agent email |
| is_active | BOOLEAN | Active status |
| created_at | TIMESTAMP | Creation time |

#### 3. criteria_templates
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| team_id | UUID | FK to teams (nullable for global) |
| name | VARCHAR(255) | Template name |
| description | TEXT | Template description |
| is_default | BOOLEAN | Default for team |
| created_at | TIMESTAMP | Creation time |

#### 4. criteria_items
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| template_id | UUID | FK to criteria_templates |
| name | VARCHAR(255) | Criteria name |
| description | TEXT | What to evaluate |
| weight | DECIMAL | Score weight (0.0-1.0) |
| scoring_type | ENUM | 'yes_no', 'scale_5', 'scale_10' |
| order | INTEGER | Display order |

#### 5. evaluations
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| agent_id | UUID | FK to agents |
| template_id | UUID | FK to criteria_templates |
| audio_path | VARCHAR(500) | Path to audio file |
| transcript | TEXT | Full transcript (plain text) |
| transcript_segments | JSON | Diarized segments [{speaker, text, start, end}] |
| transcript_language | VARCHAR(10) | Detected language |
| translated_transcript | TEXT | English translation (if needed) |
| overall_score | DECIMAL | Calculated overall score |
| category | VARCHAR(100) | Detected category |
| summary | TEXT | AI-generated summary |
| status | ENUM | 'pending', 'processing', 'completed', 'failed' |
| error_message | TEXT | Error details if failed |
| metadata | JSON | Additional data |
| created_at | TIMESTAMP | Creation time |
| evaluated_at | TIMESTAMP | Completion time |

#### 6. evaluation_scores
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| evaluation_id | UUID | FK to evaluations |
| criteria_item_id | UUID | FK to criteria_items |
| score | DECIMAL | Actual score |
| max_score | DECIMAL | Maximum possible |
| feedback | TEXT | AI feedback for this criteria |
| evidence | TEXT | Quote from transcript |

#### 7. managers
| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| email | VARCHAR(255) | Login email |
| password_hash | VARCHAR(255) | Hashed password |
| name | VARCHAR(255) | Manager name |
| is_active | BOOLEAN | Account active |
| created_at | TIMESTAMP | Creation time |

---

## Implementation Phases

### Phase 1: Project Foundation ✅
- [x] Initialize Python project with FastAPI
- [x] Set up project structure
- [x] Configure PostgreSQL + SQLAlchemy
- [x] Set up Redis + Celery
- [x] Basic configuration management
- [x] Docker Compose for Redis

### Phase 2: Database & Models ✅
- [x] Create all SQLAlchemy models
- [x] Define Pydantic schemas
- [x] Set up Alembic and run migrations
- [x] Create seed data for testing

### Phase 3: Criteria Management ✅
- [x] CRUD API for teams
- [x] CRUD API for agents
- [x] CRUD API for criteria templates
- [x] CRUD API for criteria items

### Phase 4: Transcription Service ✅
- [x] whisperX integration
- [x] Audio file handling
- [x] Speaker diarization
- [x] Language detection
- [x] Make service optional

### Phase 5: Translation Service
- [ ] Detect non-English transcripts
- [ ] Translate to English

### Phase 6: LLM Evaluation Engine
- [ ] Ollama integration
- [ ] Evaluation prompts
- [ ] Score calculation
- [ ] Category detection

### Phase 7: Async Processing
- [ ] Celery tasks
- [ ] Status tracking
- [ ] Error handling

### Phase 8: API Endpoints
- [ ] Submit evaluation
- [ ] Get results
- [ ] List evaluations

### Phase 9: Manager Dashboard
- [ ] Authentication
- [ ] Dashboard UI
- [ ] Evaluation views

### Phase 10: Reports
- [ ] Agent reports
- [ ] Export functionality
