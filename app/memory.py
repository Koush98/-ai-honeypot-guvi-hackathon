from typing import Dict
from app.models import SessionState, ConversationMessage, IntelligenceData


class MemoryStore:
    """In-memory session storage."""
    
    def __init__(self):
        self._sessions: Dict[str, SessionState] = {}
    
    def get_session(self, session_id: str) -> SessionState:
        """Get or create session state."""
        if session_id not in self._sessions:
            self._sessions[session_id] = SessionState(sessionId=session_id)
        return self._sessions[session_id]
    
    def update_session(self, session: SessionState) -> None:
        """Update session state."""
        self._sessions[session.sessionId] = session
    
    def add_message(self, session_id: str, role: str, content: str, timestamp: str) -> None:
        """Add message to conversation history."""
        session = self.get_session(session_id)
        message = ConversationMessage(role=role, content=content, timestamp=timestamp)
        session.conversationHistory.append(message)
        self.update_session(session)
    
    def mark_scam_detected(self, session_id: str, score: float) -> None:
        """Mark session as scam detected."""
        session = self.get_session(session_id)
        session.scamDetected = True
        session.scamScore = score
        session.agentActivated = True
        self.update_session(session)
    
    def increment_turn(self, session_id: str) -> int:
        """Increment turn count and return new count."""
        session = self.get_session(session_id)
        session.turnCount += 1
        self.update_session(session)
        return session.turnCount
    
    def add_intelligence(
        self, 
        session_id: str, 
        intelligence: IntelligenceData
    ) -> None:
        """Merge new intelligence into session."""
        session = self.get_session(session_id)
        
        # Deduplicate and merge
        session.intelligence.bankAccounts = list(set(
            session.intelligence.bankAccounts + intelligence.bankAccounts
        ))
        session.intelligence.upiIds = list(set(
            session.intelligence.upiIds + intelligence.upiIds
        ))
        session.intelligence.phishingLinks = list(set(
            session.intelligence.phishingLinks + intelligence.phishingLinks
        ))
        session.intelligence.phoneNumbers = list(set(
            session.intelligence.phoneNumbers + intelligence.phoneNumbers
        ))
        session.intelligence.suspiciousKeywords = list(set(
            session.intelligence.suspiciousKeywords + intelligence.suspiciousKeywords
        ))
        
        self.update_session(session)
    
    def mark_callback_sent(self, session_id: str) -> None:
        """Mark callback as sent."""
        session = self.get_session(session_id)
        session.callbackSent = True
        self.update_session(session)
    
    def get_intelligence_count(self, session_id: str) -> int:
        """Count total intelligence items extracted."""
        session = self.get_session(session_id)
        intel = session.intelligence
        return (
            len(intel.bankAccounts) +
            len(intel.upiIds) +
            len(intel.phishingLinks) +
            len(intel.phoneNumbers)
        )


# Global memory store instance
memory = MemoryStore()
