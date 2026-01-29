from pydantic import BaseModel
from typing import List, Optional


class TranscriptSegment(BaseModel):
    speaker: str
    text: str
    start: float
    end: float


class TranscribeResponse(BaseModel):
    transcript: str
    segments: List[TranscriptSegment]
    language: str
    duration_seconds: Optional[float] = None
