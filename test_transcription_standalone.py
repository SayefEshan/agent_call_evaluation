"""Standalone transcription test - with speaker diarization support."""
import json
import os
from pathlib import Path
from typing import Dict, Any, List

try:
    import whisperx
    import torch
    WHISPERX_AVAILABLE = True
    print("✅ whisperX is available")
except ImportError:
    WHISPERX_AVAILABLE = False
    print("❌ whisperX is not available")

# Check for Hugging Face token
HF_TOKEN = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")


def load_diarization_pipeline(device: str = "cpu"):
    """Load pyannote diarization pipeline."""
    from pyannote.audio import Pipeline

    if not HF_TOKEN:
        raise RuntimeError(
            "Hugging Face token required for speaker diarization.\n"
            "1. Create token at: https://hf.co/settings/tokens\n"
            "2. Accept conditions at: https://hf.co/pyannote/speaker-diarization-3.1\n"
            "3. Set token: export HF_TOKEN=your_token_here"
        )

    pipeline = Pipeline.from_pretrained(
        "pyannote/speaker-diarization-3.1",
        use_auth_token=HF_TOKEN
    )
    pipeline.to(torch.device(device))
    return pipeline


def assign_speakers_to_segments(segments: List[Dict], diarization) -> List[Dict]:
    """Assign speaker labels from diarization to transcription segments."""
    # Build a list of (start, end, speaker) from diarization
    speaker_turns = []
    for turn, _, speaker in diarization.itertracks(yield_label=True):
        speaker_turns.append({
            "start": turn.start,
            "end": turn.end,
            "speaker": speaker
        })

    # For each segment, find the speaker with most overlap
    for seg in segments:
        seg_start = seg["start"]
        seg_end = seg["end"]
        seg_mid = (seg_start + seg_end) / 2

        best_speaker = None
        best_overlap = 0

        for turn in speaker_turns:
            # Calculate overlap
            overlap_start = max(seg_start, turn["start"])
            overlap_end = min(seg_end, turn["end"])
            overlap = max(0, overlap_end - overlap_start)

            if overlap > best_overlap:
                best_overlap = overlap
                best_speaker = turn["speaker"]

        # If no overlap found, check which speaker's turn contains the midpoint
        if best_speaker is None:
            for turn in speaker_turns:
                if turn["start"] <= seg_mid <= turn["end"]:
                    best_speaker = turn["speaker"]
                    break

        seg["speaker"] = best_speaker if best_speaker else "unknown"

    return segments


def transcribe_audio(
    audio_path: str,
    model_name: str = "small",
    device: str = "cpu",
    enable_diarization: bool = True,
) -> Dict[str, Any]:
    """
    Transcribe audio file with speaker diarization.
    """
    if not WHISPERX_AVAILABLE:
        raise RuntimeError("whisperX not available")

    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    compute_type = "int8" if device == "cpu" else "float16"

    print(f"\n📥 Loading audio: {audio_path}")
    audio = whisperx.load_audio(audio_path)

    print(f"🤖 Loading Whisper model: {model_name}")
    model = whisperx.load_model(model_name, device, compute_type=compute_type)

    print("🎙️  Transcribing audio...")
    result = model.transcribe(audio, batch_size=16)
    detected_language = result.get("language", "en")
    print(f"🌍 Detected language: {detected_language}")

    # Align timestamps
    print("⏱️  Aligning timestamps...")
    align_model, metadata = whisperx.load_align_model(
        language_code=detected_language,
        device=device
    )
    result = whisperx.align(
        result["segments"],
        align_model,
        metadata,
        audio,
        device,
        return_char_alignments=False
    )

    segments = result["segments"]

    # Perform diarization if enabled
    if enable_diarization:
        try:
            print("👥 Performing speaker diarization...")
            diarize_pipeline = load_diarization_pipeline(device)

            # Run diarization on the audio file
            diarization = diarize_pipeline(audio_path)

            # Assign speakers to segments
            segments = assign_speakers_to_segments(segments, diarization)

            # Label first speaker as agent
            segments = label_speakers(segments)
            print("✅ Speaker diarization completed")
        except Exception as e:
            print(f"⚠️  Diarization failed: {e}")
            import traceback
            traceback.print_exc()
            print("   Continuing without speaker labels.")

    # Build transcript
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


def label_speakers(segments: List[Dict]) -> List[Dict]:
    """Label speakers, marking first speaker as agent."""
    if not segments:
        return segments

    # Find first speaker
    first_speaker = None
    for seg in segments:
        if "speaker" in seg and seg["speaker"] and seg["speaker"] != "unknown":
            first_speaker = seg["speaker"]
            break

    if not first_speaker:
        return segments

    # Relabel speakers
    speaker_map = {first_speaker: "agent"}

    for seg in segments:
        if "speaker" not in seg or not seg["speaker"] or seg["speaker"] == "unknown":
            seg["speaker"] = "unknown"
            continue

        original_speaker = seg["speaker"]

        if original_speaker not in speaker_map:
            speaker_map[original_speaker] = "customer"

        seg["speaker"] = speaker_map[original_speaker]

    return segments


def print_results(result: Dict[str, Any], audio_path: str):
    """Pretty print transcription results."""
    print("\n" + "=" * 80)
    print("TRANSCRIPTION COMPLETED ✅")
    print("=" * 80)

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

        # Color coding for speakers
        speaker_prefix = "🟢" if speaker == "agent" else "🔵" if speaker == "customer" else "⚪"
        print(f"\n[{i}] {speaker_prefix} {speaker.upper()} [{start:.2f}s - {end:.2f}s]")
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
        icon = "🟢" if speaker == "agent" else "🔵" if speaker == "customer" else "⚪"
        print(f"\n{icon} {speaker.upper()}:")
        print(f"  Segments: {stats['segments']}")
        print(f"  Speaking time: {stats['total_time']:.2f} seconds")
        print(f"  Word count: {stats['words']}")

    # Save to JSON
    output_file = Path(audio_path).parent / f"{Path(audio_path).stem}_transcript.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"\n💾 Transcript saved to: {output_file}")


if __name__ == "__main__":
    audio_file = "/Users/sayef/Downloads/1768498195211556284.mp3"

    print("=" * 80)
    print("AUDIO TRANSCRIPTION TEST")
    print("=" * 80)
    print(f"\nAudio file: {audio_file}")
    print(f"File size: {Path(audio_file).stat().st_size / 1024 / 1024:.2f} MB")

    if HF_TOKEN:
        print(f"✅ HF_TOKEN found: {HF_TOKEN[:8]}...{HF_TOKEN[-4:]}")
    else:
        print("⚠️  HF_TOKEN not set - diarization will be skipped")
        print("   To enable speaker diarization:")
        print("   1. Create token at: https://hf.co/settings/tokens")
        print("   2. Accept conditions at: https://hf.co/pyannote/speaker-diarization-3.1")
        print("   3. Run: export HF_TOKEN=your_token_here")

    print("\n" + "=" * 80)
    print("STARTING TRANSCRIPTION...")
    print("=" * 80)
    print("⚠️  This may take several minutes depending on audio length")
    print()

    try:
        result = transcribe_audio(
            audio_path=audio_file,
            model_name="small",
            device="cpu",
            enable_diarization=bool(HF_TOKEN)
        )

        print_results(result, audio_file)

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
