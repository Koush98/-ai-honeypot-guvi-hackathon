import re
from typing import List
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings
from app.models import IntelligenceData


class IntelligenceExtractor:
    """Extract intelligence from scam messages using regex and LLM fallback."""
    
    def __init__(self):
        self.llm = ChatGroq(
            model=settings.model_name,
            temperature=0.0,
            groq_api_key=settings.groq_api_key
        )
        
        self.extraction_prompt = ChatPromptTemplate.from_messages([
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
    
    def extract(self, message: str) -> IntelligenceData:
        """
        Extract intelligence from message.
        
        Returns:
            IntelligenceData with extracted information
        """
        # Primary: Regex extraction
        data = IntelligenceData(
            bankAccounts=self._extract_bank_accounts(message),
            upiIds=self._extract_upi_ids(message),
            phishingLinks=self._extract_links(message),
            phoneNumbers=self._extract_phone_numbers(message),
            suspiciousKeywords=self._extract_keywords(message)
        )
        
        # Fallback: LLM extraction if regex found nothing
        total_items = (
            len(data.bankAccounts) + 
            len(data.upiIds) + 
            len(data.phishingLinks) + 
            len(data.phoneNumbers)
        )
        
        if total_items == 0:
            llm_data = self._extract_with_llm(message)
            return llm_data
        
        return data
    
    def _extract_bank_accounts(self, text: str) -> List[str]:
        """Extract bank account numbers (9-18 digits)."""
        pattern = r'\b\d{9,18}\b'
        matches = re.findall(pattern, text)
        return list(set(matches))
    
    def _extract_upi_ids(self, text: str) -> List[str]:
        """Extract UPI IDs."""
        # Pattern: alphanumeric@alphanumeric
        pattern = r'\b[a-zA-Z0-9._-]+@[a-zA-Z0-9]+\b'
        matches = re.findall(pattern, text)
        
        # Filter to common UPI banks
        upi_banks = ['paytm', 'phonepe', 'gpay', 'ybl', 'oksbi', 'okaxis', 'okicici', 'okhdfcbank']
        upi_ids = [m for m in matches if any(bank in m.lower() for bank in upi_banks)]
        
        return list(set(upi_ids))
    
    def _extract_links(self, text: str) -> List[str]:
        """Extract URLs."""
        pattern = r'https?://[^\s]+'
        matches = re.findall(pattern, text)
        return list(set(matches))
    
    def _extract_phone_numbers(self, text: str) -> List[str]:
        """Extract phone numbers."""
        # Indian phone numbers: 10 digits, optional +91
        pattern = r'(?:\+91[-\s]?)?[6-9]\d{9}'
        matches = re.findall(pattern, text)
        # Normalize format
        normalized = [re.sub(r'[-\s]', '', m) for m in matches]
        return list(set(normalized))
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract suspicious keywords."""
        from app.utils.keywords import SCAM_KEYWORDS
        
        text_lower = text.lower()
        found_keywords = []
        
        for keyword in SCAM_KEYWORDS.keys():
            if keyword in text_lower:
                found_keywords.append(keyword)
        
        return list(set(found_keywords))
    
    def _extract_with_llm(self, message: str) -> IntelligenceData:
        """Use LLM to extract intelligence as fallback."""
        try:
            chain = self.extraction_prompt | self.llm
            response = chain.invoke({"message": message})
            
            # Parse JSON response
            import json
            result = json.loads(response.content)
            
            return IntelligenceData(**result)
        
        except Exception as e:
            # Return empty on error
            return IntelligenceData()


# Global extractor instance
extractor = IntelligenceExtractor()
