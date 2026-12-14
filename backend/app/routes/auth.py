"""User registration and login endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.models import User
from backend.app.schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from backend.app.security import create_access_token, hash_password, verify_password


router = APIRouter(prefix="/api/auth", tags=["authentication"])


def _token_response(user: User) -> TokenResponse:
    try:
        token, expires_in = create_access_token(user.id)
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    return TokenResponse(
        access_token=token,
        expires_in=expires_in,
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    request: RegisterRequest,
    session: Session = Depends(get_db_session),
) -> TokenResponse:
    existing_user = session.scalar(
        select(User).where(func.lower(User.email) == request.email)
    )
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )
    user = User(
        name=request.name,
        email=request.email,
        hashed_password=hash_password(request.password),
    )
    session.add(user)
    try:
        session.flush()
        response = _token_response(user)
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from error
    session.refresh(user)
    return response


@router.post("/login", response_model=TokenResponse)
def login_user(
    request: LoginRequest,
    session: Session = Depends(get_db_session),
) -> TokenResponse:
    user = session.scalar(select(User).where(func.lower(User.email) == request.email))
    if user is None or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _token_response(user)
