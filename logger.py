"""TamperShield VC logger.

Writes activity events to:
  logs/activity.log

Log format (per requirements):
  YYYY-MM-DD HH:MM:SS - <Event>
"""

from __future__ import annotations

import logging
import os



_DEFAULT_LOG_DIRNAME = "logs"
_DEFAULT_LOG_FILENAME = "activity.log"


def _get_log_path() -> str:
    project_root = os.path.dirname(os.path.abspath(__file__))
    logs_dir = os.path.join(project_root, _DEFAULT_LOG_DIRNAME)
    os.makedirs(logs_dir, exist_ok=True)
    return os.path.join(logs_dir, _DEFAULT_LOG_FILENAME)


def get_logger(name: str = "tampershield", log_level: int = logging.INFO) -> logging.Logger:
    """Return a configured logger writing to logs/activity.log.

    Uses a file handler with a simple time-stamped formatter.
    """

    logger = logging.getLogger(name)
    logger.setLevel(log_level)

    # Prevent duplicate handlers if get_logger() is called multiple times.
    if getattr(logger, "_tampershield_configured", False):
        return logger

    log_path = _get_log_path()

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.propagate = False

    # Mark as configured to avoid adding handlers again.
    setattr(logger, "_tampershield_configured", True)
    return logger


# Convenience default logger
logger: logging.Logger = get_logger()


def log_event(message: str) -> None:
    """Log an event message with timestamp."""

    logger.info(message)


def log_exception(message: str) -> None:
    """Log an exception with stack trace."""

    logger.exception(message)

