"""Authenticated and filterable prediction history."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.ml.preprocessing import AGRICULTURAL_CATEGORIES
from backend.app.models import Prediction, User
from backend.app.schemas import PredictionPage, PredictionResponse
from backend.app.security import get_current_user


router = APIRouter(prefix="/api", tags=["prediction history"])


@router.get("/predictions", response_model=PredictionPage)
def list_predictions(
    category: str | None = Query(default=None, max_length=64),
    search: str | None = Query(default=None, max_length=500),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> PredictionPage:
    query = select(Prediction).where(Prediction.user_id == current_user.id)
    count_query = select(func.count(Prediction.id)).where(
        Prediction.user_id == current_user.id
    )
    if category is not None:
        if category not in AGRICULTURAL_CATEGORIES:
            raise HTTPException(status_code=422, detail="Unknown agricultural category.")
        query = query.where(Prediction.predicted_category == category)
        count_query = count_query.where(Prediction.predicted_category == category)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(Prediction.input_text.ilike(pattern))
        count_query = count_query.where(Prediction.input_text.ilike(pattern))

    total = session.scalar(count_query) or 0
    records = session.scalars(
        query.order_by(Prediction.created_at.desc(), Prediction.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()
    return PredictionPage(
        items=[
            PredictionResponse(
                id=record.id,
                input_text=record.input_text,
                input_type=record.input_type,
                predicted_category=record.predicted_category,
                confidence_score=record.confidence_score,
                model_name=record.model_name,
                feature_weights=record.feature_weights,
                base_feature_weights=record.base_feature_weights,
                probability_distribution=record.probability_distribution,
                created_at=record.created_at,
            )
            for record in records
        ],
        total=total,
        limit=limit,
        offset=offset,
    )
