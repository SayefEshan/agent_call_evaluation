from pydantic import BaseModel, ConfigDict, field_validator
from uuid import UUID
from datetime import datetime
from typing import Optional, List
from decimal import Decimal

from app.models.criteria import ScoringType


class CriteriaItemBase(BaseModel):
    name: str
    description: str
    weight: Decimal
    scoring_type: ScoringType
    order: int

    @field_validator("weight")
    @classmethod
    def validate_weight(cls, v: Decimal) -> Decimal:
        if v < 0 or v > 1:
            raise ValueError("Weight must be between 0.0 and 1.0")
        return v


class CriteriaItemCreate(CriteriaItemBase):
    pass


class CriteriaItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    weight: Optional[Decimal] = None
    scoring_type: Optional[ScoringType] = None
    order: Optional[int] = None

    @field_validator("weight")
    @classmethod
    def validate_weight(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        if v is not None and (v < 0 or v > 1):
            raise ValueError("Weight must be between 0.0 and 1.0")
        return v


class CriteriaItemResponse(CriteriaItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    template_id: UUID


class CriteriaTemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    is_default: bool = False


class CriteriaTemplateCreate(CriteriaTemplateBase):
    team_id: Optional[UUID] = None
    criteria_items: List[CriteriaItemCreate] = []


class CriteriaTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_default: Optional[bool] = None


class CriteriaTemplateResponse(CriteriaTemplateBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    team_id: Optional[UUID] = None
    created_at: datetime
    criteria_items: List[CriteriaItemResponse] = []
