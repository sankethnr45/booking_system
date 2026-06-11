"""
AI HTTP routes: /ai/chat

This route exposes a simple endpoint that accepts a user message and
returns the agent's response. The agent is responsible for deciding
whether to call tools (for example, search_flights_tool) to answer the
user. The agent never accesses the DB directly; tools are the only
mechanism that touch the service layer or database.

The implementation is intentionally small and extensible so additional
tools (booking lookup, refunds, cancellations) can be registered easily.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.ai.agent import run_agent

router = APIRouter(prefix="/ai")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Handle a chat request by forwarding the user's message to the agent

    The agent may call registered tools (search_flights_tool) and will
    return a textual answer that incorporates any tool results.
    """
    try:
        result = run_agent(req.message)
        return ChatResponse(response=result)
    except Exception as e:
        # Surface a 500 with the error message for debugging; in production
        # consider logging and returning a generic error message instead.
        raise HTTPException(status_code=500, detail=str(e))
