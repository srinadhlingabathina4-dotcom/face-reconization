"""Authenticated voice audio transcription endpoint."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from starlette.concurrency import run_in_threadpool

from backend.app.models import User
from backend.app.schemas import TranscriptionResponse
from backend.app.security import get_current_user
from backend.app.speech.speech_to_text import MAX_AUDIO_BYTES, transcribe_audio


router = APIRouter(prefix="/api/voice", tags=["voice"])


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_voice(
    audio: UploadFile = File(...),
    language: str | None = Form(default=None),
    current_user: User = Depends(get_current_user),
) -> TranscriptionResponse:
    del current_user
    if not audio.filename:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Choose an audio file to transcribe.",
        )
    payload = await audio.read(MAX_AUDIO_BYTES + 1)
    if len(payload) > MAX_AUDIO_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Audio files must be 15 MB or smaller.",
        )
    try:
        result = await run_in_threadpool(
            transcribe_audio,
            payload,
            audio.filename,
            language or None,
            audio.content_type,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(error),
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    finally:
        await audio.close()
    return TranscriptionResponse(**result)
