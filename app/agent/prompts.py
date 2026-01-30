"""Prompt templates for agent interactions."""

from langchain_core.prompts import ChatPromptTemplate


def get_agent_reply_prompt() -> ChatPromptTemplate:
    """Prompt for generating agent replies."""
    return ChatPromptTemplate.from_messages([
        ("system", """{persona}

CONVERSATION HISTORY:
{history}

CURRENT MESSAGE FROM USER:
{user_message}

Generate a natural, in-character response. Remember:
- You don't know this is a scam
- Ask questions to gather more information
- Be cooperative but slightly confused
- Keep responses concise (1-3 sentences)
- Show appropriate emotion

YOUR RESPONSE:"""),
    ])


def get_verification_prompt() -> ChatPromptTemplate:
    """Prompt for LLM scam verification."""
    return ChatPromptTemplate.from_messages([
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


def get_extraction_prompt() -> ChatPromptTemplate:
    """Prompt for LLM intelligence extraction."""
    return ChatPromptTemplate.from_messages([
        ("system", """Extract all scam-related intelligence from the message.

Look for:
- Bank account numbers (9-18 digits)
- UPI IDs (format: user@bank or phone@bank)
- URLs/links
- Phone numbers (10 digits, may have +91)
- Suspicious keywords (urgent, payment, transfer, etc.)

Respond ONLY with JSON:
{{
  "bankAccounts": ["account1", "account2"],
  "upiIds": ["upi1", "upi2"],
  "phishingLinks": ["url1", "url2"],
  "phoneNumbers": ["phone1", "phone2"],
  "suspiciousKeywords": ["keyword1", "keyword2"]
}}"""),
        ("user", "Message: {message}")
    ])
