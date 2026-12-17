"""Authenticated agricultural chatbot history and message endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.app.database import get_db_session
from backend.app.models import ChatMessage, User
from backend.app.schemas import (
    ChatHistoryResponse,
    ChatMessageResponse,
    ChatRequest,
)
from backend.app.security import get_current_user
from backend.app.services.chat_service import (
    ChatConfigurationError,
    generate_chat_reply,
)


router = APIRouter(prefix="/api/chat", tags=["chatbot"])


@router.get("/history", response_model=ChatHistoryResponse)
def chat_history(
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> ChatHistoryResponse:
    messages = session.scalars(
        select(ChatMessage)
        .where(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.created_at.asc(), ChatMessage.id.asc())
    ).all()
    return ChatHistoryResponse(
        items=[ChatMessageResponse.model_validate(message) for message in messages]
    )


@router.post("/message", response_model=ChatMessageResponse)
def send_chat_message(
    request: ChatRequest,
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> ChatMessageResponse:
    previous_messages = session.scalars(
        select(ChatMessage)
        .where(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.created_at.asc(), ChatMessage.id.asc())
    ).all()
    history = [
        {"role": message.role, "content": message.content}
        for message in previous_messages[-20:]
    ]

    try:
        reply = generate_chat_reply(request.message, history, request.language)
    except ChatConfigurationError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error

    user_message = ChatMessage(
        user_id=current_user.id,
        role="user",
        content=request.message,
        input_type=request.input_type,
        language=request.language if request.language != "auto" else None,
    )
    assistant_message = ChatMessage(
        user_id=current_user.id,
        role="assistant",
        content=reply,
        input_type="text",
        language=request.language if request.language != "auto" else None,
    )
    session.add_all([user_message, assistant_message])
    session.commit()
    session.refresh(assistant_message)
    return ChatMessageResponse.model_validate(assistant_message)


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
def clear_chat_history(
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> None:
    session.execute(delete(ChatMessage).where(ChatMessage.user_id == current_user.id))
    session.commit()
