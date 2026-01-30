from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging
from app.auth import verify_api_key
from app.models import MessageInput, MessageResponse
from app.memory import memory
from app.agent.graph import agent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Honeypot API",
    description="Agentic Honey-Pot for Scam Detection & Intelligence Extraction",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "active",
        "service": "AI Honeypot",
        "version": "1.0.0"
    }


@app.post("/honeypot/message", response_model=MessageResponse)
async def honeypot_message(
    request: MessageInput,
    api_key: str = Depends(verify_api_key)
) -> MessageResponse:
    """
    Main honeypot endpoint for processing scam messages.
    
    Secured via x-api-key header.
    Maintains multi-turn conversations.
    Activates agent on scam detection.
    Extracts intelligence incrementally.
    Sends callback when sufficient intelligence gathered.
    """
    try:
        session_id = request.sessionId
        user_message = request.message
        timestamp = request.timestamp
        
        # Add user message to memory
        memory.add_message(session_id, "user", user_message, timestamp)
        
        # Increment turn count
        memory.increment_turn(session_id)
        
        # Process through agent graph
        agent_reply = agent.process_message(session_id, user_message)
        
        # Add agent reply to memory
        memory.add_message(session_id, "assistant", agent_reply, timestamp)
        
        # Return response
        return MessageResponse(
            status="success",
            reply=agent_reply
        )
    
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
