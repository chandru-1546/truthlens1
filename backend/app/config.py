"""
Configuration settings for TruthLens backend
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # External APIs - News Sources
    NEWSAPI_KEY: str = ""  # Primary news source
    NEWSAPI_URL: str = "https://newsapi.org/v2/everything"
    
    GNEWS_API_KEY: str = ""  # Backup news source
    GNEWS_API_URL: str = "https://gnews.io/api/v4/search"
    
    # AI Model Settings - Use Gemini (Best Free Option)
    USE_GEMINI_API: bool = True
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash-latest"  # Correct model name
    
    # Legacy: Hugging Face (Backup)
    USE_HUGGINGFACE_API: bool = False
    HUGGINGFACE_TOKEN: str = ""
    HUGGINGFACE_API_URL: str = "https://api-inference.huggingface.co/models/"
    AI_MODEL_NAME: str = "facebook/bart-large-mnli"
    USE_LOCAL_MODEL: bool = False
    
    # Optional: OpenAI for upgrade path
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    
    # Cache Settings
    ENABLE_CACHE: bool = True
    CACHE_TTL: int = 3600  # 1 hour
    
    # Verification Settings
    MAX_EVIDENCE_SOURCES: int = 5
    MIN_CONFIDENCE_THRESHOLD: float = 0.3
    VERIFICATION_TIMEOUT: int = 5  # seconds
    
    # Trusted Sources (for rule engine)
    TRUSTED_DOMAINS: list = [
        "who.int",
        "cdc.gov",
        "reuters.com",
        "apnews.com",
        "bbc.com",
        "bbc.co.uk",
        "gov.in",
        "pib.gov.in",
        "thehindu.com",
        "indianexpress.com",
        "nytimes.com",
        "washingtonpost.com",
        "theguardian.com"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"  # Allow extra fields from .env


settings = Settings()

# Debug: Print to verify keys are loaded (remove in production)
if settings.DEBUG:
    if settings.NEWSAPI_KEY:
        print(f"✓ NewsAPI Key loaded: {settings.NEWSAPI_KEY[:10]}...")
    else:
        print("✗ NewsAPI Key not configured")
    
    if settings.GNEWS_API_KEY:
        print(f"✓ GNews API Key loaded: {settings.GNEWS_API_KEY[:10]}...")
    else:
        print("✗ GNews API Key not configured")
    
    if settings.HUGGINGFACE_TOKEN:
        print(f"✓ HuggingFace Token loaded: {settings.HUGGINGFACE_TOKEN[:10]}...")
    else:
        print("✗ HuggingFace Token not configured")
    
    print(f"✓ AI Model: {settings.AI_MODEL_NAME}")
    print(f"✓ Use HF API: {settings.USE_HUGGINGFACE_API}")