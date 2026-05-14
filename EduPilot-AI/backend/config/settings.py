import os
import sys
from dotenv import load_dotenv
from backend.utils.logger import setup_logger

logger = setup_logger("settings")

# Secure env loading
env_path = os.path.join(os.getcwd(), '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)
    logger.info("Successfully loaded environment variables from .env file.")
else:
    logger.warning("No .env file found. Proceeding with system environment variables.")

class Settings:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    CHROMA_DB_DIR = os.getenv("CHROMA_DB_DIR", "./vector_store")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    API_PORT = int(os.getenv("API_PORT", 8000))
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

    @classmethod
    def validate(cls):
        """Startup validation for critical environment variables."""
        if not cls.GEMINI_API_KEY:
            error_msg = "CRITICAL: GEMINI_API_KEY is not set in the environment variables."
            logger.error(error_msg)
            # Clean error handling: exit gracefully on missing critical config
            sys.exit(error_msg)
        logger.info("Environment variables validation passed.")

settings = Settings()
# Run validation on startup
settings.validate()
