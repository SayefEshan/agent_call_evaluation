"""Audio file handling service."""
import os
import uuid
from pathlib import Path
from typing import Optional
import mimetypes
import logging

from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

# Supported audio formats
SUPPORTED_FORMATS = {
    "audio/mpeg",  # mp3
    "audio/wav",
    "audio/wave",
    "audio/x-wav",
    "audio/flac",
    "audio/x-flac",
    "audio/ogg",
    "audio/opus",
    "audio/webm",
    "audio/mp4",
    "audio/x-m4a",
}

SUPPORTED_EXTENSIONS = {".mp3", ".wav", ".flac", ".ogg", ".opus", ".webm", ".m4a", ".mp4"}


class AudioService:
    """Service for handling audio file uploads and validation."""

    def __init__(self):
        self.upload_dir = Path(settings.upload_dir)
        self.max_file_size = settings.max_file_size_mb * 1024 * 1024  # Convert to bytes

    def validate_audio_file(self, filename: str, file_size: int) -> None:
        """
        Validate audio file.

        Args:
            filename: Original filename
            file_size: File size in bytes

        Raises:
            ValueError: If file is invalid
        """
        # Check file size
        if file_size > self.max_file_size:
            raise ValueError(
                f"File too large: {file_size / 1024 / 1024:.2f}MB. "
                f"Maximum allowed: {settings.max_file_size_mb}MB"
            )

        # Check extension
        ext = Path(filename).suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format: {ext}. "
                f"Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}"
            )

        # Check MIME type
        mime_type, _ = mimetypes.guess_type(filename)
        if mime_type and mime_type not in SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported MIME type: {mime_type}")

    async def save_audio_file(self, file_content: bytes, filename: str) -> str:
        """
        Save audio file to upload directory.

        Args:
            file_content: File content as bytes
            filename: Original filename

        Returns:
            Saved file path relative to upload directory
        """
        # Validate file
        self.validate_audio_file(filename, len(file_content))

        # Generate unique filename
        ext = Path(filename).suffix.lower()
        unique_filename = f"{uuid.uuid4()}{ext}"

        # Ensure upload directory exists
        self.upload_dir.mkdir(parents=True, exist_ok=True)

        # Save file
        file_path = self.upload_dir / unique_filename

        with open(file_path, "wb") as f:
            f.write(file_content)

        logger.info(f"Saved audio file: {file_path}")

        # Return relative path
        return str(unique_filename)

    def get_file_path(self, relative_path: str) -> Path:
        """Get absolute path from relative path."""
        return self.upload_dir / relative_path

    def delete_audio_file(self, relative_path: str) -> bool:
        """
        Delete audio file.

        Args:
            relative_path: Relative path to file

        Returns:
            True if deleted, False if not found
        """
        file_path = self.get_file_path(relative_path)

        if not file_path.exists():
            return False

        file_path.unlink()
        logger.info(f"Deleted audio file: {file_path}")
        return True

    def is_stereo(self, audio_path: str) -> bool:
        """
        Check if audio file is stereo.

        Args:
            audio_path: Path to audio file

        Returns:
            True if stereo, False if mono or unknown
        """
        try:
            from pydub import AudioSegment

            audio = AudioSegment.from_file(audio_path)
            return audio.channels == 2
        except ImportError:
            logger.warning("pydub not installed, cannot detect stereo")
            return False
        except Exception as e:
            logger.error(f"Error detecting audio channels: {e}")
            return False


# Singleton instance
_audio_service = None


def get_audio_service() -> AudioService:
    """Get singleton audio service instance."""
    global _audio_service
    if _audio_service is None:
        _audio_service = AudioService()
    return _audio_service
