import os
from typing import Optional

def transcribe_audio(path: str) -> Optional[str]:
    """
    Best-effort transcription:
    - Try faster-whisper (GPU/CPU)
    - Fall back to openai-whisper
    - As a last resort, return None
    """
    # Attempt faster-whisper
    try:
        from faster_whisper import WhisperModel  # type: ignore
        model_size = os.getenv("WHISPER_MODEL", "small")
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        segments, info = model.transcribe(path)
        text = " ".join(seg.text.strip() for seg in segments if seg.text)
        return text.strip() or None
    except Exception:
        pass

    # Attempt openai-whisper
    try:
        import whisper  # type: ignore
        model = whisper.load_model(os.getenv("WHISPER_MODEL", "small"))
        result = model.transcribe(path)
        return (result.get("text") or "").strip() or None
    except Exception:
        pass

    # Attempt Vosk (optional)
    try:
        import json, subprocess, tempfile  # type: ignore
        # Placeholder: instruct users to add Vosk if needed
        return None
    except Exception:
        return None
