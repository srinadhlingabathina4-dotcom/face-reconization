"""Authenticated agricultural classification endpoint."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.models import Prediction, User
from backend.app.schemas import PredictionRequest, PredictionResponse
from backend.app.security import get_current_user
from backend.app.services.prediction_service import classify_text


router = APIRouter(prefix="/api", tags=["prediction"])


def _create_prediction(
    request: PredictionRequest,
    input_type: str,
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> PredictionResponse:
    try:
        result = classify_text(request.text)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error

    prediction = Prediction(
        user_id=current_user.id,
        input_text=request.text,
        input_type=input_type,
        predicted_category=result["predicted_category"],
        confidence_score=result["confidence_score"],
        model_name=result["model_name"],
        feature_weights=result["feature_weights"],
        base_feature_weights=result["base_feature_weights"],
        probability_distribution=result["probability_distribution"],
    )
    session.add(prediction)
    session.commit()
    session.refresh(prediction)
    return PredictionResponse(
        id=prediction.id,
        input_text=prediction.input_text,
        input_type=prediction.input_type,
        predicted_category=prediction.predicted_category,
        confidence_score=prediction.confidence_score,
        model_name=result["model_name"],
        feature_weights=result["feature_weights"],
        base_feature_weights=result["base_feature_weights"],
        probability_distribution=result["probability_distribution"],
        created_at=prediction.created_at,
    )


@router.post(
    "/predict",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
@router.post(
    "/predict/text",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_text_prediction(
    request: PredictionRequest,
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> PredictionResponse:
    return _create_prediction(request, "text", session, current_user)


@router.post(
    "/predict/voice",
    response_model=PredictionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_voice_prediction(
    request: PredictionRequest,
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> PredictionResponse:
    return _create_prediction(request, "voice", session, current_user)
