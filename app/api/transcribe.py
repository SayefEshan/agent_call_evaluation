import os
import tempfile
import logging
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, status

from app.schemas.transcribe import TranscribeResponse
from app.services.transcription_service import get_transcription_service, WHISPERX_AVAILABLE

logger = logging.getLogger(__name__)
router = APIRouter()

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".wma", ".aac"}


@router.post("/", response_model=TranscribeResponse)
async def transcribe_audio(audio: UploadFile = File(...)):
    """
    Transcribe an audio file with speaker diarization.

    Accepts audio files (mp3, wav, m4a, flac, ogg, wma, aac) and returns
    the transcript with speaker-labeled segments.
    """
    if not WHISPERX_AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Transcription service unavailable: whisperX not installed"
        )

    # Validate file extension
    file_ext = Path(audio.filename).suffix.lower() if audio.filename else ""
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Save uploaded file to temp location
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as temp_file:
            content = await audio.read()
            temp_file.write(content)
            temp_path = temp_file.name

        # Get transcription service and process
        service = get_transcription_service()

        if not service.enabled:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Transcription service is disabled"
            )

        logger.info(f"Processing audio file: {audio.filename}")
        result = service.transcribe_audio(temp_path, enable_diarization=True)

        # Calculate duration from segments
        duration = None
        if result["segments"]:
            duration = max(seg["end"] for seg in result["segments"])

        return TranscribeResponse(
            transcript=result["transcript"],
            segments=result["segments"],
            language=result["language"],
            duration_seconds=duration
        )

    except RuntimeError as e:
        logger.error(f"Transcription error: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error during transcription: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during transcription"
        )
    finally:
        # Cleanup temp file
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
