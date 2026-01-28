from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from app.database import get_db
from app.schemas import TeamCreate, TeamUpdate, TeamResponse
from app.services import team_service

router = APIRouter()


@router.post("/", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
async def create_team(team_data: TeamCreate, db: AsyncSession = Depends(get_db)):
    """Create a new team."""
    return await team_service.create_team(db, team_data)


@router.get("/", response_model=List[TeamResponse])
async def list_teams(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    """List all teams."""
    return await team_service.get_teams(db, skip, limit)


@router.get("/{team_id}", response_model=TeamResponse)
async def get_team(team_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get a team by ID."""
    team = await team_service.get_team(db, team_id)
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    return team


@router.put("/{team_id}", response_model=TeamResponse)
async def update_team(team_id: UUID, team_data: TeamUpdate, db: AsyncSession = Depends(get_db)):
    """Update a team."""
    team = await team_service.update_team(db, team_id, team_data)
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    return team


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_team(team_id: UUID, db: AsyncSession = Depends(get_db)):
    """Delete a team."""
    success = await team_service.delete_team(db, team_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
