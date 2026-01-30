import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""
    
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    api_key: str = os.getenv("API_KEY", "")
    model_name: str = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
    guvi_callback_url: str = os.getenv(
        "GUVI_CALLBACK_URL", 
        "https://hackathon.guvi.in/api/updateHoneyPotFinalResult"
    )
    
    # Agent configuration
    max_turns: int = 20
    scam_score_threshold: float = 0.6
    intelligence_sufficiency_threshold: int = 3
    
    class Config:
        env_file = ".env"


settings = Settings()
