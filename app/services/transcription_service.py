"""Transcription service using whisperX for audio-to-text with speaker diarization."""
import os
from typing import Dict, List, Optional, Any
from pathlib import Path
import logging

from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

# Optional whisperX import
try:
    import whisperx
    import torch
    WHISPERX_AVAILABLE = True
except ImportError:
    WHISPERX_AVAILABLE = False
    logger.warning("whisperX not available. Transcription will be disabled.")


class TranscriptionService:
    """Service for transcribing audio files with speaker diarization."""

    def __init__(self):
        self.enabled = settings.transcription_enabled and WHISPERX_AVAILABLE
        self.model_name = settings.whisper_model
        self.device = settings.whisper_device
        self.compute_type = "int8" if self.device == "cpu" else "float16"
        self._model = None
        self._align_model = None
        self._diarize_model = None

    def _load_model(self):
        """Lazy load whisper model."""
        if not self.enabled:
            raise RuntimeError("Transcription is disabled or whisperX not available")

        if self._model is None:
            logger.info(f"Loading Whisper model: {self.model_name}")
            self._model = whisperx.load_model(
                self.model_name,
                self.device,
                compute_type=self.compute_type
            )
        return self._model

    def _load_align_model(self, language: str):
        """Load alignment model for better timestamps."""
        if self._align_model is None or self._align_model[1] != language:
            logger.info(f"Loading alignment model for language: {language}")
            model, metadata = whisperx.load_align_model(
                language_code=language,
                device=self.device
            )
            self._align_model = (model, language, metadata)
        return self._align_model[0], self._align_model[2]

    def _load_diarize_model(self):
        """Load diarization model for speaker identification."""
        if self._diarize_model is None:
            logger.info("Loading diarization model")
            hf_token = settings.hf_token or os.environ.get("HF_TOKEN")
            if not hf_token:
                raise RuntimeError(
                    "HuggingFace token required for diarization. "
                    "Set HF_TOKEN environment variable or hf_token in config."
                )
            from pyannote.audio import Pipeline
            self._diarize_model = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                use_auth_token=hf_token
            ).to(torch.device(self.device))
        return self._diarize_model

    def transcribe_audio(
        self,
        audio_path: str,
        language: Optional[str] = None,
        enable_diarization: bool = True,
    ) -> Dict[str, Any]:
        """
        Transcribe audio file with optional speaker diarization.

        Args:
            audio_path: Path to audio file
            language: Language code (auto-detected if None)
            enable_diarization: Enable speaker diarization

        Returns:
            Dict containing:
                - transcript: Full transcript text
                - segments: List of diarized segments [{speaker, text, start, end}]
                - language: Detected language code
        """
        if not self.enabled:
            raise RuntimeError("Transcription is disabled")

        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        logger.info(f"Transcribing audio: {audio_path}")

        # Load audio
        audio = whisperx.load_audio(audio_path)
        model = self._load_model()

        # Transcribe
        result = model.transcribe(audio, batch_size=16, language=language)
        detected_language = result.get("language", language or "en")

        logger.info(f"Detected language: {detected_language}")

        # Align timestamps
        align_model, metadata = self._load_align_model(detected_language)
        result = whisperx.align(
            result["segments"],
            align_model,
            metadata,
            audio,
            self.device,
            return_char_alignments=False
        )

        segments = result["segments"]

        # Perform diarization if enabled
        if enable_diarization:
            try:
                import pandas as pd
                diarize_model = self._load_diarize_model()
                # Pass file path to pyannote pipeline
                diarization = diarize_model(audio_path)
                # Convert pyannote Annotation to DataFrame for whisperx
                diarize_df = pd.DataFrame(
                    diarization.itertracks(yield_label=True),
                    columns=['segment', 'label', 'speaker']
                )
                diarize_df['start'] = diarize_df['segment'].apply(lambda x: x.start)
                diarize_df['end'] = diarize_df['segment'].apply(lambda x: x.end)
                result = whisperx.assign_word_speakers(diarize_df, result)
                segments = result["segments"]

                # Label first speaker as agent by default
                segments = self._label_speakers(segments)
            except Exception as e:
                logger.warning(f"Diarization failed: {e}. Continuing without speaker labels.")

        # Build transcript and segments
        transcript = " ".join([seg["text"].strip() for seg in segments])

        formatted_segments = [
            {
                "speaker": seg.get("speaker", "unknown"),
                "text": seg["text"].strip(),
                "start": seg["start"],
                "end": seg["end"],
            }
            for seg in segments
        ]

        return {
            "transcript": transcript,
            "segments": formatted_segments,
            "language": detected_language,
        }

    def transcribe_stereo_audio(
        self,
        audio_path: str,
        agent_channel: str = "left",
        language: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Transcribe stereo audio with channel-based speaker separation.

        Args:
            audio_path: Path to stereo audio file
            agent_channel: Which channel is agent ("left" or "right")
            language: Language code (auto-detected if None)

        Returns:
            Dict containing transcript, segments, and language
        """
        if not self.enabled:
            raise RuntimeError("Transcription is disabled")

        try:
            from pydub import AudioSegment
        except ImportError:
            raise RuntimeError("pydub required for stereo processing. Install with: pip install pydub")

        logger.info(f"Processing stereo audio: {audio_path}, agent_channel={agent_channel}")

        # Load and split stereo channels
        audio = AudioSegment.from_file(audio_path)

        if audio.channels != 2:
            raise ValueError("Audio file must be stereo (2 channels)")

        channels = audio.split_to_mono()
        left_channel = channels[0]
        right_channel = channels[1]

        # Determine which channel is agent/customer
        agent_audio = left_channel if agent_channel == "left" else right_channel
        customer_audio = right_channel if agent_channel == "left" else left_channel

        # Export channels to temp files
        temp_dir = Path(settings.upload_dir) / "temp"
        temp_dir.mkdir(exist_ok=True)

        agent_path = temp_dir / f"agent_{Path(audio_path).name}"
        customer_path = temp_dir / f"customer_{Path(audio_path).name}"

        agent_audio.export(agent_path, format="wav")
        customer_audio.export(customer_path, format="wav")

        try:
            # Transcribe both channels
            agent_result = self.transcribe_audio(str(agent_path), language, enable_diarization=False)
            customer_result = self.transcribe_audio(str(customer_path), language, enable_diarization=False)

            # Merge and sort segments by time
            all_segments = []

            for seg in agent_result["segments"]:
                seg["speaker"] = "agent"
                all_segments.append(seg)

            for seg in customer_result["segments"]:
                seg["speaker"] = "customer"
                all_segments.append(seg)

            all_segments.sort(key=lambda x: x["start"])

            # Build full transcript
            transcript = " ".join([seg["text"] for seg in all_segments])

            return {
                "transcript": transcript,
                "segments": all_segments,
                "language": agent_result["language"],
            }
        finally:
            # Cleanup temp files
            agent_path.unlink(missing_ok=True)
            customer_path.unlink(missing_ok=True)

    def _label_speakers(self, segments: List[Dict]) -> List[Dict]:
        """Label speakers, marking first speaker as agent."""
        if not segments:
            return segments

        # Find first speaker
        first_speaker = None
        for seg in segments:
            if "speaker" in seg and seg["speaker"]:
                first_speaker = seg["speaker"]
                break

        if not first_speaker:
            return segments

        # Relabel speakers
        speaker_map = {first_speaker: "agent"}
        customer_id = 1

        for seg in segments:
            if "speaker" not in seg or not seg["speaker"]:
                seg["speaker"] = "unknown"
                continue

            original_speaker = seg["speaker"]

            if original_speaker not in speaker_map:
                speaker_map[original_speaker] = f"customer"
                customer_id += 1

            seg["speaker"] = speaker_map[original_speaker]

        return segments

    def detect_language(self, audio_path: str) -> str:
        """Detect language from audio file."""
        if not self.enabled:
            raise RuntimeError("Transcription is disabled")

        audio = whisperx.load_audio(audio_path)
        model = self._load_model()

        # Transcribe just first 30 seconds for language detection
        audio_segment = audio[:30 * 16000]  # 30 seconds at 16kHz
        result = model.transcribe(audio_segment, batch_size=16)

        return result.get("language", "en")


# Singleton instance
_transcription_service = None


def get_transcription_service() -> TranscriptionService:
    """Get singleton transcription service instance."""
    global _transcription_service
    if _transcription_service is None:
        _transcription_service = TranscriptionService()
    return _transcription_service
