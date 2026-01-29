from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Numeric, Enum
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class EvaluationStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    template_id = Column(UUID(as_uuid=True), ForeignKey("criteria_templates.id"), nullable=False)
    audio_path = Column(String(500), nullable=True)
    transcript = Column(Text, nullable=True)
    transcript_segments = Column(JSON, nullable=True)
    transcript_language = Column(String(10), nullable=True)
    translated_transcript = Column(Text, nullable=True)
    overall_score = Column(Numeric(5, 2), nullable=True)
    category = Column(String(100), nullable=True)
    summary = Column(Text, nullable=True)
    status = Column(Enum(EvaluationStatus), default=EvaluationStatus.PENDING)
    error_message = Column(Text, nullable=True)
    eval_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    evaluated_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    agent = relationship("Agent", back_populates="evaluations")
    template = relationship("CriteriaTemplate", back_populates="evaluations")
    scores = relationship("EvaluationScore", back_populates="evaluation", cascade="all, delete-orphan")


class EvaluationScore(Base):
    __tablename__ = "evaluation_scores"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    evaluation_id = Column(UUID(as_uuid=True), ForeignKey("evaluations.id"), nullable=False)
    criteria_item_id = Column(UUID(as_uuid=True), ForeignKey("criteria_items.id"), nullable=False)
    score = Column(Numeric(5, 2), nullable=False)
    max_score = Column(Numeric(5, 2), nullable=False)
    feedback = Column(Text, nullable=True)
    evidence = Column(Text, nullable=True)

    # Relationships
    evaluation = relationship("Evaluation", back_populates="scores")
    criteria_item = relationship("CriteriaItem", back_populates="evaluation_scores")
