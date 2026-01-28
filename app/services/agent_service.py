from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from uuid import UUID

from app.models import Agent
from app.schemas import AgentCreate, AgentUpdate


async def create_agent(db: AsyncSession, agent_data: AgentCreate) -> Agent:
    """Create a new agent."""
    agent = Agent(**agent_data.model_dump())
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    return agent


async def get_agent(db: AsyncSession, agent_id: UUID) -> Optional[Agent]:
    """Get an agent by ID."""
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    return result.scalar_one_or_none()


async def get_agents(db: AsyncSession, team_id: Optional[UUID] = None, skip: int = 0, limit: int = 100) -> List[Agent]:
    """Get all agents with optional team filter and pagination."""
    query = select(Agent)
    if team_id:
        query = query.where(Agent.team_id == team_id)
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    return list(result.scalars().all())


async def update_agent(db: AsyncSession, agent_id: UUID, agent_data: AgentUpdate) -> Optional[Agent]:
    """Update an agent."""
    agent = await get_agent(db, agent_id)
    if not agent:
        return None

    update_data = agent_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)

    await db.commit()
    await db.refresh(agent)
    return agent


async def delete_agent(db: AsyncSession, agent_id: UUID) -> bool:
    """Delete an agent."""
    agent = await get_agent(db, agent_id)
    if not agent:
        return False

    await db.delete(agent)
    await db.commit()
    return True
