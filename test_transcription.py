"""Test transcription with a real audio file."""
import sys
import json
import os
from pathlib import Path

# Set minimal env vars
os.environ.setdefault('TRANSCRIPTION_ENABLED', 'true')
os.environ.setdefault('WHISPER_MODEL', 'small')
os.environ.setdefault('WHISPER_DEVICE', 'cpu')
os.environ.setdefault('DEFAULT_FIRST_SPEAKER', 'agent')
os.environ.setdefault('UPLOAD_DIR', './uploads')

# Add the app directory to the path
sys.path.insert(0, str(Path(__file__).parent))

# Import directly from the transcription service module
from app.services.transcription_service import TranscriptionService


def test_transcription(audio_path: str):
    """Test audio transcription."""
    print("=" * 80)
    print("AUDIO TRANSCRIPTION TEST")
    print("=" * 80)
    print(f"\nAudio file: {audio_path}")
    print(f"File size: {Path(audio_path).stat().st_size / 1024 / 1024:.2f} MB")

    # Create transcription service instance
    service = TranscriptionService()

    if not service.enabled:
        print("\n❌ ERROR: Transcription service is not available")
        print("whisperX may not be installed properly")
        return

    print(f"\nTranscription enabled: {service.enabled}")
    print(f"Whisper model: {service.model_name}")
    print(f"Device: {service.device}")

    # Transcribe
    print("\n" + "=" * 80)
    print("STARTING TRANSCRIPTION...")
    print("=" * 80)
    print("This may take a few minutes depending on the audio length...")
    print("Note: First run will download required models (~300MB)")
    print()

    try:
        result = service.transcribe_audio(
            audio_path=audio_path,
            language=None,  # Auto-detect
            enable_diarization=True  # Enable speaker separation
        )

        print("\n" + "=" * 80)
        print("TRANSCRIPTION COMPLETED")
        print("=" * 80)

        # Print results
        print(f"\n📝 Detected Language: {result['language']}")
        print(f"📊 Total Segments: {len(result['segments'])}")

        # Print full transcript
        print("\n" + "=" * 80)
        print("FULL TRANSCRIPT")
        print("=" * 80)
        print(result['transcript'])

        # Print segments with speakers
        print("\n" + "=" * 80)
        print("DIARIZED SEGMENTS (with timestamps and speakers)")
        print("=" * 80)

        for i, segment in enumerate(result['segments'], 1):
            speaker = segment['speaker']
            text = segment['text']
            start = segment['start']
            end = segment['end']

            print(f"\n[{i}] {speaker.upper()} [{start:.2f}s - {end:.2f}s]")
            print(f"    {text}")

        # Speaker statistics
        print("\n" + "=" * 80)
        print("SPEAKER STATISTICS")
        print("=" * 80)

        speaker_stats = {}
        for seg in result['segments']:
            speaker = seg['speaker']
            if speaker not in speaker_stats:
                speaker_stats[speaker] = {
                    'segments': 0,
                    'total_time': 0,
                    'words': 0
                }
            speaker_stats[speaker]['segments'] += 1
            speaker_stats[speaker]['total_time'] += seg['end'] - seg['start']
            speaker_stats[speaker]['words'] += len(seg['text'].split())

        for speaker, stats in speaker_stats.items():
            print(f"\n{speaker.upper()}:")
            print(f"  Segments: {stats['segments']}")
            print(f"  Speaking time: {stats['total_time']:.2f} seconds")
            print(f"  Word count: {stats['words']}")

        # Save to JSON
        output_file = Path(audio_path).parent / f"{Path(audio_path).stem}_transcript.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"\n✅ Transcript saved to: {output_file}")

    except Exception as e:
        print(f"\n❌ ERROR during transcription: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    audio_file = "/Users/sayef/Downloads/1768498195211556284.mp3"
    test_transcription(audio_file)
