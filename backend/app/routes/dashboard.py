"""Authenticated dashboard statistics and measured model evaluation."""

from fastapi import APIRouter, Depends, HTTPException, status
import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.ml.paths import RESULTS_DIR
from backend.app.ml.preprocessing import AGRICULTURAL_CATEGORIES
from backend.app.models import Prediction, User
from backend.app.schemas import (
    DashboardStats,
    ModelPerformanceEntry,
    PredictionResponse,
)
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
    type_counts = session.execute(
        select(Prediction.input_type, func.count(Prediction.id))
        .where(Prediction.user_id == current_user.id)
        .group_by(Prediction.input_type)
    ).all()
    input_type_counts = dict(type_counts)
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
        text_predictions=input_type_counts.get("text", 0),
        voice_predictions=input_type_counts.get("voice", 0),
        category_counts=category_counts,
        recent_predictions=[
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
            for record in recent_records
        ],
    )


@router.get("/performance", response_model=list[ModelPerformanceEntry])
def get_model_performance(
    _current_user: User = Depends(get_current_user),
) -> list[ModelPerformanceEntry]:
    report_path = RESULTS_DIR / "performance_report.csv"
    if not report_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model evaluation report is missing. Run python run_project.py first.",
        )
    try:
        report = pd.read_csv(report_path)
    except (OSError, pd.errors.ParserError) as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model evaluation report could not be read.",
        ) from error
    required_columns = {
        "model",
        "accuracy",
        "precision_macro",
        "recall_macro",
        "f1_macro",
        "training_time_seconds",
        "validation_f1_macro",
    }
    if not required_columns.issubset(report.columns):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model evaluation report has an unexpected format.",
        )
    records = report.loc[:, sorted(required_columns)].to_dict(orient="records")
    return [ModelPerformanceEntry(**record) for record in records]
