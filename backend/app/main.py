"""FastAPI entry point for the agricultural classification API."""

from __future__ import annotations

import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.ml.paths import MODEL_PATH
from backend.app.routes import auth, chat, dashboard, history, prediction, voice
from backend.app.schemas import HealthResponse


def _frontend_origins() -> list[str]:
    configured = os.environ.get(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    return [origin.strip() for origin in configured.split(",") if origin.strip()]


app = FastAPI(
    title="Agricultural Text Classification API",
    description="Authentication, predictions, prediction history, and dashboard data.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_frontend_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(auth.router)
app.include_router(prediction.router)
app.include_router(voice.router)
app.include_router(history.router)
app.include_router(dashboard.router)
app.include_router(chat.router)


@app.get("/", tags=["health"])
def root() -> dict[str, str]:
    return {
        "service": "Agricultural Text Classification API",
        "docs": "/docs",
        "health": "/api/health",
    }


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def health_check(session: Session = Depends(get_db_session)) -> HealthResponse:
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable.",
        ) from error
    return HealthResponse(
        status="ok",
        database="ok",
        model_loaded=MODEL_PATH.is_file(),
    )
