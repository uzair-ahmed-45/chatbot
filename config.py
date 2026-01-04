"""
Configuration management for the AI Chatbot application.
Handles environment variables and API settings.
"""

import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for API keys and settings."""
    
    # OpenAI Configuration
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # Gemini Configuration
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    # Default API Provider
    DEFAULT_API_PROVIDER: str = os.getenv("DEFAULT_API_PROVIDER", "gemini").lower()
    
    @classmethod
    def get_api_key(cls, provider: str) -> Optional[str]:
        """
        Get API key for the specified provider.
        
        Args:
            provider: API provider name ('openai' or 'gemini')
            
        Returns:
            API key string or None if not found
        """
        provider = provider.lower()
        if provider == "openai":
            return cls.OPENAI_API_KEY
        elif provider == "gemini":
            return cls.GEMINI_API_KEY
        return None
    
    @classmethod
    def is_provider_configured(cls, provider: str) -> bool:
        """
        Check if the specified provider has a configured API key.
        
        Args:
            provider: API provider name ('openai' or 'gemini')
            
        Returns:
            True if API key is configured, False otherwise
        """
        return cls.get_api_key(provider) is not None

