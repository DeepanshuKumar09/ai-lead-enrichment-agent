
import os
from pathlib import Path

from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")


class Settings:
    """Central configuration for the AI Lead Enrichment Agent."""

    # Gemini configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

    # Browser configuration
    BROWSER_HEADLESS: bool = (
        os.getenv("BROWSER_HEADLESS", "true").lower() == "true"
    )
    BROWSER_TIMEOUT: int = int(
        os.getenv("BROWSER_TIMEOUT", "30000")
    )

    # Crawling configuration
    MAX_PAGES_PER_DOMAIN: int = int(
        os.getenv("MAX_PAGES_PER_DOMAIN", "6")
    )
    MAX_CONTENT_LENGTH: int = int(
        os.getenv("MAX_CONTENT_LENGTH", "20000")
    )

    # Output configuration
    OUTPUT_DIR: Path = BASE_DIR / "output"
    OUTPUT_FILE: Path = OUTPUT_DIR / "output.json"

    # Logging configuration
    LOG_DIR: Path = BASE_DIR / "logs"

    @classmethod
    def validate(cls):
        """Validate required configuration."""

        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.LOG_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
