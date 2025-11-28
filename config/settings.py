"""
Configuration settings for Content Pipeline Agent
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings and configuration"""

    # API Keys
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY", "")

    # Model Configuration
    GEMINI_MODEL: str = "gemini-2.0-flash-exp"

    # Agent Settings
    MAX_SEARCH_RESULTS: int = 5
    DEFAULT_BLOG_LENGTH: int = 1500
    DEFAULT_TEMPERATURE: float = 0.7

    # Content Settings
    TONE_OPTIONS = [
        "Professional",
        "Casual",
        "Technical",
        "Conversational",
        "Academic"
    ]

    AUDIENCE_OPTIONS = [
        "General Audience",
        "Beginners",
        "Intermediate",
        "Experts",
        "Business Professionals"
    ]

    # SEO Settings
    SEO_TITLE_MAX_LENGTH: int = 60
    SEO_DESCRIPTION_MAX_LENGTH: int = 155

    # Social Media Settings
    TWITTER_MAX_LENGTH: int = 280
    LINKEDIN_OPTIMAL_LENGTH: int = 200

    @classmethod
    def validate(cls):
        """Validate required settings"""
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required. Set it in .env file")
        return True

# Create global settings instance
settings = Settings()