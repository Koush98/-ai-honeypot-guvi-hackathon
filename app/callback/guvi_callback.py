import httpx
import logging
from app.config import settings
from app.models import SessionState, GuviCallbackPayload

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def send_callback(session: SessionState) -> bool:
    """
    Send final callback to GUVI API.
    
    Args:
        session: Complete session state
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Prepare payload exactly as per GUVI spec
        payload = GuviCallbackPayload(
            sessionId=session.sessionId,
            scamDetected=session.scamDetected,
            totalMessagesExchanged=len(session.conversationHistory),
            extractedIntelligence=session.intelligence,
            conversationHistory=session.conversationHistory,
            agentNotes=f"Scam detected with confidence score: {session.scamScore:.2f}. "
                      f"Extracted {len(session.intelligence.bankAccounts)} bank accounts, "
                      f"{len(session.intelligence.upiIds)} UPI IDs, "
                      f"{len(session.intelligence.phishingLinks)} phishing links, "
                      f"{len(session.intelligence.phoneNumbers)} phone numbers."
        )
        
        # Send POST request
        with httpx.Client(timeout=10.0) as client:
            response = client.post(
                settings.guvi_callback_url,
                json=payload.model_dump(),
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                logger.info(f"Callback sent successfully for session {session.sessionId}")
                return True
            else:
                logger.error(
                    f"Callback failed for session {session.sessionId}: "
                    f"status={response.status_code}, body={response.text}"
                )
                return False
    
    except httpx.TimeoutException:
        logger.error(f"Callback timeout for session {session.sessionId}")
        return False
    
    except Exception as e:
        logger.error(f"Callback error for session {session.sessionId}: {str(e)}")
        return False
