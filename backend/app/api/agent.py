
from fastapi import APIRouter, HTTPException

from backend.app.schemas.agent import AgentRequest
from agents.buying_agent import create_buying_chat, ask_buying_agent


router = APIRouter(
    prefix="/api/agent",
    tags=["AI Buying Agent"]
)


@router.post("/chat")
def chat_with_agent(request: AgentRequest):
    try:
        # Create Gemini client and chat session
        client, chat = create_buying_chat()

        # Send customer message to AI agent
        response = ask_buying_agent(
            chat,
            request.message
        )

        return {
            "status": "success",
            "response": response
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
