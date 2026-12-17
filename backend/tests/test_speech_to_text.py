"""Audio validation and temporary-file handling tests for speech transcription."""

from __future__ import annotations

import io
import wave
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from faster_whisper.audio import decode_audio

from backend.app.speech.speech_to_text import (
    MAX_AUDIO_BYTES,
    validate_audio,
    transcribe_audio,
)


def _wav_audio(seconds: float = 0.5) -> bytes:
    buffer = io.BytesIO()
    sample_rate = 16000
    with wave.open(buffer, "wb") as audio_file:
        audio_file.setnchannels(1)
        audio_file.setsampwidth(2)
        audio_file.setframerate(sample_rate)
        audio_file.writeframes(b"\x00\x00" * int(sample_rate * seconds))
    return buffer.getvalue()


class SpeechToTextTests(unittest.TestCase):
    def test_validate_audio_accepts_supported_short_wav(self) -> None:
        suffix = validate_audio(_wav_audio(), "question.wav", "audio/wav")

        self.assertEqual(suffix, ".wav")

    def test_faster_whisper_decoder_accepts_supported_wav(self) -> None:
        decoded = decode_audio(io.BytesIO(_wav_audio()))

        self.assertGreater(decoded.size, 0)

    def test_validate_audio_rejects_bad_type_and_oversized_payload(self) -> None:
        with self.assertRaisesRegex(ValueError, "WAV, MP3"):
            validate_audio(b"audio", "question.txt", "text/plain")
        with self.assertRaisesRegex(ValueError, "15 MB"):
            validate_audio(
                b"x" * (MAX_AUDIO_BYTES + 1),
                "question.wav",
                "audio/wav",
            )

    def test_transcribe_audio_removes_its_temporary_file(self) -> None:
        temporary_paths: list[Path] = []

        class FakeModel:
            def transcribe(self, audio_path: str, **_kwargs):
                temporary_paths.append(Path(audio_path))
                return (
                    [SimpleNamespace(text="  Leaves need irrigation. ")],
                    SimpleNamespace(language="en", language_probability=0.98),
                )

        with patch(
            "backend.app.speech.speech_to_text._load_model",
            return_value=FakeModel(),
        ):
            result = transcribe_audio(
                _wav_audio(),
                "question.wav",
                language="en",
                content_type="audio/wav",
            )

        self.assertEqual(result["text"], "Leaves need irrigation.")
        self.assertEqual(result["language"], "en")
        self.assertFalse(temporary_paths[0].exists())


if __name__ == "__main__":
    unittest.main()
