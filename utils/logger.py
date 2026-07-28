"""
Centralized Enterprise Logging Subsystem.
Configures file rotation and formatted console stream outputs.
"""

import logging
from logging.handlers import RotatingFileHandler
import sys
from config.app_config import LOGS_DIR

# Logger name
LOGGER_NAME = "HRMS_Enterprise"

def setup_logger() -> logging.Logger:
    """Configures and returns the central logger instance."""
    logger = logging.getLogger(LOGGER_NAME)
    
    if logger.handlers:
        return logger  # Already initialized

    logger.setLevel(logging.DEBUG)

    # Formatter
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console Handler (INFO level)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Rotating File Handler (10MB per log file, max 5 backups)
    log_file_path = LOGS_DIR / "app.log"
    file_handler = RotatingFileHandler(
        log_file_path,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Security Log Handler (Dedicated file for Auth & Security events)
    security_log_path = LOGS_DIR / "security.log"
    sec_handler = RotatingFileHandler(
        security_log_path,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    sec_handler.setLevel(logging.INFO)
    sec_handler.setFormatter(formatter)

    sec_logger = logging.getLogger("HRMS_Security")
    sec_logger.setLevel(logging.INFO)
    sec_logger.addHandler(sec_handler)

    return logger

def get_logger() -> logging.Logger:
    """Retrieves the global HRMS logger instance."""
    return logging.getLogger(LOGGER_NAME)

def get_security_logger() -> logging.Logger:
    """Retrieves the security audit logger instance."""
    return logging.getLogger("HRMS_Security")

# Initialize logger on import
logger = setup_logger()
