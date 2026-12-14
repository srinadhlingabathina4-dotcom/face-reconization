"""Validate short audio clips and transcribe them with multilingual faster-whisper."""

from __future__ import annotations

import io
import os
import tempfile
from functools import lru_cache
from pathlib import Path

import av
from faster_whisper import WhisperModel


MAX_AUDIO_BYTES = 15 * 1024 * 1024
MAX_AUDIO_SECONDS = 120
SUPPORTED_AUDIO_TYPES = {
    ".flac",
    ".m4a",
    ".mp3",
    ".ogg",
    ".wav",
    ".webm",
}
SUPPORTED_LANGUAGES = {"en", "hi", "te"}


def _audio_duration_seconds(payload: bytes) -> float:
    try:
        with av.open(io.BytesIO(payload)) as container:
            if container.duration is not None:
                return container.duration / av.time_base
            audio_streams = [stream for stream in container.streams if stream.type == "audio"]
            if audio_streams and audio_streams[0].duration is not None:
                return float(audio_streams[0].duration * audio_streams[0].time_base)
    except (av.error.FFmpegError, OSError, ValueError) as error:
        raise ValueError("The uploaded file is not a readable audio recording.") from error
    raise ValueError("The audio duration could not be determined.")


def validate_audio(
    payload: bytes,
    filename: str,
    content_type: str | None,
) -> str:
    """Validate file type, payload size, decodability, and clip duration."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_AUDIO_TYPES:
        raise ValueError("Upload an audio file in WAV, MP3, M4A, OGG, FLAC, or WebM format.")
    if not payload:
        raise ValueError("The uploaded audio file is empty.")
    if len(payload) > MAX_AUDIO_BYTES:
        raise ValueError("Audio files must be 15 MB or smaller.")
    if content_type and not (
        content_type.startswith("audio/")
        or content_type == "application/octet-stream"
    ):
        raise ValueError("The uploaded file must have an audio content type.")
    duration = _audio_duration_seconds(payload)
    if duration <= 0 or duration > MAX_AUDIO_SECONDS:
        raise ValueError("Audio duration must be greater than zero and no longer than 120 seconds.")
    return suffix


@lru_cache(maxsize=1)
def _load_model() -> WhisperModel:
    model_size = os.environ.get("WHISPER_MODEL_SIZE", "base").strip() or "base"
    model_directory = os.environ.get("WHISPER_MODEL_DIR", "").strip() or None
    return WhisperModel(
        model_size,
        device=os.environ.get("WHISPER_DEVICE", "cpu"),
        compute_type=os.environ.get("WHISPER_COMPUTE_TYPE", "int8"),
        download_root=model_directory,
    )


def transcribe_audio(
    payload: bytes,
    filename: str,
    language: str | None = None,
    content_type: str | None = None,
) -> dict[str, str | float]:
    """Transcribe an audio payload and return text and detected language metadata."""
    suffix = validate_audio(payload, filename, content_type)
    if language is not None and language not in SUPPORTED_LANGUAGES:
        raise ValueError("Language must be automatic, English, Hindi, or Telugu.")

    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as audio_file:
            audio_file.write(payload)
            temporary_path = Path(audio_file.name)

        model = _load_model()
        segments, info = model.transcribe(
            str(temporary_path),
            language=language,
            beam_size=5,
            vad_filter=True,
            condition_on_previous_text=False,
        )
        text = " ".join(segment.text.strip() for segment in segments).strip()
        if not text:
            raise ValueError("No speech was recognized. Try a clearer, longer recording.")
        if len(text) > 5000:
            raise ValueError("The transcript is longer than the 5,000-character limit.")
        return {
            "text": text,
            "language": info.language,
            "language_probability": float(info.language_probability),
        }
    except (OSError, RuntimeError) as error:
        raise RuntimeError(
            "Audio transcription failed. Check that the Whisper model is available and try again."
        ) from error
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
