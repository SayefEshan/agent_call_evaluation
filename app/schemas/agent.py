from pydantic import BaseModel, EmailStr, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional


class AgentBase(BaseModel):
    name: str
    employee_id: str
    email: EmailStr
    is_active: bool = True


class AgentCreate(AgentBase):
    team_id: UUID


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    team_id: Optional[UUID] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None


class AgentResponse(AgentBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    team_id: UUID
    created_at: datetime
