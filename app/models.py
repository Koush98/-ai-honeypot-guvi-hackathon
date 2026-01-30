from pydantic import BaseModel, Field
from typing import List, Optional


class MessageInput(BaseModel):
    """Input model for honeypot message endpoint."""
    message: str = Field(..., description="User message content")
    sessionId: str = Field(..., description="Unique session identifier")
    timestamp: str = Field(..., description="ISO 8601 timestamp")


class MessageResponse(BaseModel):
    """Response model for honeypot message endpoint."""
    status: str = Field(default="success")
    reply: str = Field(..., description="Agent reply message")


class IntelligenceData(BaseModel):
    """Extracted intelligence information."""
    bankAccounts: List[str] = Field(default_factory=list)
    upiIds: List[str] = Field(default_factory=list)
    phishingLinks: List[str] = Field(default_factory=list)
    phoneNumbers: List[str] = Field(default_factory=list)
    suspiciousKeywords: List[str] = Field(default_factory=list)


class ConversationMessage(BaseModel):
    """Single conversation message."""
    role: str
    content: str
    timestamp: str


class SessionState(BaseModel):
    """Complete session state."""
    sessionId: str
    conversationHistory: List[ConversationMessage] = Field(default_factory=list)
    intelligence: IntelligenceData = Field(default_factory=IntelligenceData)
    scamDetected: bool = False
    scamScore: float = 0.0
    turnCount: int = 0
    agentActivated: bool = False
    callbackSent: bool = False


class GuviCallbackPayload(BaseModel):
    """GUVI API callback payload structure."""
    sessionId: str
    scamDetected: bool
    totalMessagesExchanged: int
    extractedIntelligence: IntelligenceData
    conversationHistory: List[ConversationMessage]
    agentNotes: str
