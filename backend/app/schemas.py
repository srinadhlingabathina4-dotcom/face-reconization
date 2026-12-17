"""Validated API request and response models."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = " ".join(value.split())
        if not normalized:
            raise ValueError("Name must not be blank.")
        return normalized

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @model_validator(mode="after")
    def passwords_match(self) -> RegisterRequest:
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=5000)

    @field_validator("text")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Text must not be blank.")
        return normalized


class PredictionResponse(BaseModel):
    id: int
    input_text: str
    input_type: Literal["text", "voice"] = "text"
    predicted_category: str
    confidence_score: float = Field(ge=0, le=1)
    model_name: str = "unknown"
    feature_weights: dict[str, float] = Field(default_factory=dict)
    base_feature_weights: dict[str, float] = Field(default_factory=dict)
    probability_distribution: dict[str, float] = Field(default_factory=dict)
    created_at: datetime


class PredictionPage(BaseModel):
    items: list[PredictionResponse]
    total: int
    limit: int
    offset: int


class DashboardStats(BaseModel):
    total_predictions: int
    text_predictions: int
    voice_predictions: int
    category_counts: dict[str, int]
    recent_predictions: list[PredictionResponse]


class ModelPerformanceEntry(BaseModel):
    model: str
    accuracy: float
    precision_macro: float
    recall_macro: float
    f1_macro: float
    training_time_seconds: float
    validation_f1_macro: float


class TranscriptionResponse(BaseModel):
    text: str
    language: str
    language_probability: float = Field(ge=0, le=1)


class HealthResponse(BaseModel):
    status: str
    database: str
    model_loaded: bool


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=4000)
    input_type: Literal["text", "voice"] = "text"
    language: Literal["auto", "en", "hi", "te"] = "auto"

    @field_validator("message")
    @classmethod
    def normalize_message(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Message must not be blank.")
        return normalized


class ChatMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: Literal["user", "assistant"]
    content: str
    input_type: Literal["text", "voice"] = "text"
    language: str | None = None
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    items: list[ChatMessageResponse]
