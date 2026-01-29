from fastapi import APIRouter

from app.api import teams, agents, criteria, transcribe

api_router = APIRouter()


@api_router.get("/")
async def api_root():
    """API root endpoint."""
    return {
        "message": "Agent Evaluation API",
        "version": "v1",
        "endpoints": {
            "teams": "/api/v1/teams",
            "agents": "/api/v1/agents",
            "criteria_templates": "/api/v1/criteria/templates",
            "criteria_items": "/api/v1/criteria/items",
            "evaluations": "/api/v1/evaluations",
            "transcribe": "/api/v1/transcribe",
        }
    }


# Include routers
api_router.include_router(teams.router, prefix="/teams", tags=["teams"])
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])
api_router.include_router(criteria.router, prefix="/criteria", tags=["criteria"])
api_router.include_router(transcribe.router, prefix="/transcribe", tags=["transcription"])
