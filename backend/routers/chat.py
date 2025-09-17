from fastapi import APIRouter, HTTPException
import sys
from pathlib import Path

# Ensure repo root is on sys.path so `backend.config` resolves whether run from root or backend/
THIS_FILE = Path(__file__).resolve()
BACKEND_DIR = THIS_FILE.parents[1]
REPO_ROOT = BACKEND_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
    
from backend.schemas.chat import ChatRequest, ChatResponse
from datetime import datetime, timezone

# Import chat function from backend services
from backend.services.chatbot import chat_with_rag

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    try:
        response_text = chat_with_rag(payload.message, [])
        return ChatResponse(
            response=response_text,
            conversation_id=payload.conversation_id or "default",
            timestamp=datetime.now(timezone.utc),
            sources=None,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


