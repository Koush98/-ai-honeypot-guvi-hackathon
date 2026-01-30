from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings
from app.utils.keywords import calculate_keyword_score


class ScamDetector:
    """Hybrid scam detection using keywords and LLM verification."""
    
    def __init__(self):
        self.llm = ChatGroq(
            model=settings.model_name,
            temperature=0.0,
            groq_api_key=settings.groq_api_key
        )
        
        self.verification_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a scam detection system. Analyze the message and determine if it's a scam attempt.

Consider these scam indicators:
- Urgency or threats
- Requests for money, bank details, UPI IDs, OTP, passwords
- Prize/lottery claims requiring payment
- Impersonation of banks, government, officials
- Suspicious links
- Too-good-to-be-true offers

Respond ONLY with a JSON object:
{{"is_scam": true/false, "confidence": 0.0-1.0, "reason": "brief explanation"}}"""),
            ("user", "Message: {message}")
        ])
    
    def detect(self, message: str) -> tuple[bool, float]:
        """
        Detect if message is a scam.
        
        Returns:
            tuple: (is_scam: bool, score: float)
        """
        # Step 1: Keyword heuristic
        keyword_score = calculate_keyword_score(message)
        
        # Step 2: LLM verification for borderline cases
        if keyword_score >= settings.scam_score_threshold:
            # High keyword score - likely scam, verify with LLM
            llm_result = self._verify_with_llm(message)
            
            if llm_result["is_scam"]:
                # Combine scores (weighted average)
                final_score = (keyword_score * 0.4) + (llm_result["confidence"] * 0.6)
                return True, final_score
            else:
                # LLM disagrees, use lower threshold
                return False, keyword_score * 0.5
        
        elif keyword_score >= 0.3:
            # Medium keyword score - needs LLM verification
            llm_result = self._verify_with_llm(message)
            final_score = (keyword_score * 0.3) + (llm_result["confidence"] * 0.7)
            
            return llm_result["is_scam"], final_score
        
        else:
            # Low keyword score - likely not a scam
            return False, keyword_score
    
    def _verify_with_llm(self, message: str) -> dict:
        """Use LLM to verify scam likelihood."""
        try:
            chain = self.verification_prompt | self.llm
            response = chain.invoke({"message": message})
            
            # Parse JSON response
            import json
            result = json.loads(response.content)
            return result
        
        except Exception as e:
            # Fallback on LLM error
            return {"is_scam": False, "confidence": 0.0, "reason": f"LLM error: {str(e)}"}


# Global detector instance
detector = ScamDetector()
