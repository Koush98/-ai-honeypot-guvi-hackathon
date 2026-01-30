"""Scam-related keywords for heuristic detection."""

SCAM_KEYWORDS = {
    # Financial urgency
    "urgent": 0.3,
    "immediately": 0.3,
    "right now": 0.3,
    "hurry": 0.2,
    "quick": 0.2,
    "fast": 0.2,
    
    # Money requests
    "send money": 0.4,
    "transfer": 0.3,
    "payment": 0.3,
    "pay now": 0.4,
    "deposit": 0.3,
    "bank account": 0.3,
    "account number": 0.4,
    "upi": 0.3,
    "paytm": 0.3,
    "phonepe": 0.3,
    "gpay": 0.3,
    "google pay": 0.3,
    
    # Prize/lottery scams
    "congratulations": 0.3,
    "winner": 0.3,
    "won": 0.3,
    "prize": 0.4,
    "lottery": 0.5,
    "jackpot": 0.5,
    "claim": 0.3,
    "reward": 0.3,
    
    # Threats
    "block": 0.4,
    "suspend": 0.4,
    "closed": 0.3,
    "terminate": 0.4,
    "legal action": 0.5,
    "police": 0.4,
    "arrest": 0.5,
    "fine": 0.4,
    
    # Impersonation
    "bank": 0.2,
    "government": 0.3,
    "officer": 0.3,
    "official": 0.3,
    "tax": 0.3,
    "income tax": 0.4,
    "gst": 0.3,
    "kyc": 0.4,
    "verify": 0.3,
    "update": 0.2,
    
    # Links and credentials
    "click here": 0.4,
    "link": 0.3,
    "website": 0.2,
    "password": 0.4,
    "otp": 0.4,
    "pin": 0.4,
    "cvv": 0.5,
    "card number": 0.5,
    "expiry": 0.4,
    
    # Job/investment scams
    "work from home": 0.3,
    "easy money": 0.5,
    "investment": 0.3,
    "profit": 0.3,
    "guaranteed": 0.4,
    "risk-free": 0.5,
    "double": 0.4,
    
    # Refund scams
    "refund": 0.3,
    "reversed": 0.3,
    "credited": 0.2,
    "debited": 0.3,
    "transaction": 0.2,
}


def calculate_keyword_score(message: str) -> float:
    """Calculate scam score based on keyword matching."""
    message_lower = message.lower()
    total_score = 0.0
    
    for keyword, weight in SCAM_KEYWORDS.items():
        if keyword in message_lower:
            total_score += weight
    
    # Normalize to 0-1 range (cap at 1.0)
    return min(total_score, 1.0)
