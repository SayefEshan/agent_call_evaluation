from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, Integer, Numeric, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class ScoringType(str, enum.Enum):
    YES_NO = "yes_no"
    SCALE_5 = "scale_5"
    SCALE_10 = "scale_10"


class CriteriaTemplate(Base):
    __tablename__ = "criteria_templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    team_id = Column(UUID(as_uuid=True), ForeignKey("teams.id"), nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    team = relationship("Team", back_populates="criteria_templates")
    criteria_items = relationship("CriteriaItem", back_populates="template", cascade="all, delete-orphan")
    evaluations = relationship("Evaluation", back_populates="template")


class CriteriaItem(Base):
    __tablename__ = "criteria_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    template_id = Column(UUID(as_uuid=True), ForeignKey("criteria_templates.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    weight = Column(Numeric(3, 2), nullable=False)
    scoring_type = Column(Enum(ScoringType), nullable=False)
    order = Column(Integer, nullable=False)

    # Relationships
    template = relationship("CriteriaTemplate", back_populates="criteria_items")
    evaluation_scores = relationship("EvaluationScore", back_populates="criteria_item")
