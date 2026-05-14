import os
import logging
from logging.handlers import RotatingFileHandler

def setup_logger(name: str) -> logging.Logger:
    """Setup and return a configured logger."""
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    logger = logging.getLogger(name)
    
    # Only configure if no handlers are present to avoid duplication
    if not logger.handlers:
        logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))

        # File Handler
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, f"{name}.log"), 
            maxBytes=5*1024*1024, 
            backupCount=3
        )
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)

        # Console Handler
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(levelname)s: %(message)s'
        )
        console_handler.setFormatter(console_formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger

logger = setup_logger("edupilot_system")
