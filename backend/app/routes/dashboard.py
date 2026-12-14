"""Authenticated dashboard statistics backed by saved prediction records."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.ml.preprocessing import AGRICULTURAL_CATEGORIES
from backend.app.models import Prediction, User
from backend.app.schemas import DashboardStats, PredictionResponse
from backend.app.security import get_current_user


router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> DashboardStats:
    total_predictions = session.scalar(
        select(func.count(Prediction.id)).where(Prediction.user_id == current_user.id)
    ) or 0
    grouped_counts = session.execute(
        select(Prediction.predicted_category, func.count(Prediction.id))
        .where(Prediction.user_id == current_user.id)
        .group_by(Prediction.predicted_category)
    ).all()
    category_counts = {category: 0 for category in AGRICULTURAL_CATEGORIES}
    category_counts.update({category: count for category, count in grouped_counts})
    recent_records = session.scalars(
        select(Prediction)
        .where(Prediction.user_id == current_user.id)
        .order_by(Prediction.created_at.desc(), Prediction.id.desc())
        .limit(10)
    ).all()
    return DashboardStats(
        total_predictions=total_predictions,
        category_counts=category_counts,
        recent_predictions=[
            PredictionResponse(
                id=record.id,
                input_text=record.input_text,
                predicted_category=record.predicted_category,
                confidence_score=record.confidence_score,
                model_name=record.model_name,
                feature_weights=record.feature_weights,
                base_feature_weights=record.base_feature_weights,
                created_at=record.created_at,
            )
            for record in recent_records
        ],
    )
