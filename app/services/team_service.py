from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from uuid import UUID

from app.models import Team
from app.schemas import TeamCreate, TeamUpdate


async def create_team(db: AsyncSession, team_data: TeamCreate) -> Team:
    """Create a new team."""
    team = Team(**team_data.model_dump())
    db.add(team)
    await db.commit()
    await db.refresh(team)
    return team


async def get_team(db: AsyncSession, team_id: UUID) -> Optional[Team]:
    """Get a team by ID."""
    result = await db.execute(select(Team).where(Team.id == team_id))
    return result.scalar_one_or_none()


async def get_teams(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Team]:
    """Get all teams with pagination."""
    result = await db.execute(select(Team).offset(skip).limit(limit))
    return list(result.scalars().all())


async def update_team(db: AsyncSession, team_id: UUID, team_data: TeamUpdate) -> Optional[Team]:
    """Update a team."""
    team = await get_team(db, team_id)
    if not team:
        return None

    update_data = team_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(team, field, value)

    await db.commit()
    await db.refresh(team)
    return team


async def delete_team(db: AsyncSession, team_id: UUID) -> bool:
    """Delete a team."""
    team = await get_team(db, team_id)
    if not team:
        return False

    await db.delete(team)
    await db.commit()
    return True
