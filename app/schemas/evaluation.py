from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional, List, Dict, Any
from decimal import Decimal

from app.models.evaluation import EvaluationStatus


class EvaluationCreate(BaseModel):
    agent_id: UUID
    template_id: UUID
    audio_path: Optional[str] = None
    transcript: Optional[str] = None
    transcript_segments: Optional[List[Dict[str, Any]]] = None
    eval_metadata: Optional[Dict[str, Any]] = None


class EvaluationScoreResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    criteria_item_id: UUID
    score: Decimal
    max_score: Decimal
    feedback: Optional[str] = None
    evidence: Optional[str] = None


class EvaluationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    agent_id: UUID
    template_id: UUID
    audio_path: Optional[str] = None
    transcript: Optional[str] = None
    transcript_segments: Optional[List[Dict[str, Any]]] = None
    transcript_language: Optional[str] = None
    translated_transcript: Optional[str] = None
    overall_score: Optional[Decimal] = None
    category: Optional[str] = None
    summary: Optional[str] = None
    status: EvaluationStatus
    error_message: Optional[str] = None
    eval_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    evaluated_at: Optional[datetime] = None
    scores: List[EvaluationScoreResponse] = []
