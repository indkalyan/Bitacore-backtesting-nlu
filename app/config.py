"""
Configuration settings for the Backtesting API.
"""
from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings with environment variable support."""
    # Data paths
    DATA_DIR: Path = Path("data")
    
    # Backtesting defaults
    DEFAULT_END_DATE: str = "2025-01-22"
    
    # LLM Configuration (for prompt parsing)
    LLM_API_KEY: str = "not required for local"
    LLM_MODEL: str = "llama3.1:latest"
    LLM_API_URL: str = "http://ollama:11434/v1"
    
    # API Settings
    API_TITLE: str = "Backtesting API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "A simple backtesting API for index calculations"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
