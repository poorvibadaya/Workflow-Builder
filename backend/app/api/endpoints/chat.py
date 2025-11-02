from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.api.schemas import ChatSessionResponse, ChatMessageResponse
from app.services.workflow_service import WorkflowService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/sessions", response_model=ChatSessionResponse)
async def create_chat_session(
    workflow_id: int = Query(...),
    session_name: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Create a new chat session."""
    
    service = WorkflowService(db)
    
    # Verify workflow exists
    workflow = service.get_workflow(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    session = service.create_chat_session(workflow_id, session_name)
    return session


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_chat_messages(session_id: int, db: Session = Depends(get_db)):
    """Get all messages for a chat session."""
    service = WorkflowService(db)
    messages = service.get_chat_messages(session_id)
    return messages


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(session_id: int, db: Session = Depends(get_db)):
    """Get a chat session by ID."""
    from app.models.workflow import ChatSession
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    return session

