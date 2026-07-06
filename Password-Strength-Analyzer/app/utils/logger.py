"""
app.utils.logger
===================
Centralized logging configuration.

Hard rule: raw password material is never passed to a logger anywhere in
this codebase. Call sites must use `app.utils.helpers.mask_password`
first. This module also rotates log files so `logs/app.log` doesn't grow
unbounded during long-running dev sessions.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_FILE = LOG_DIR / "app.log"

_configured = False


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Idempotently configures and returns the application's root logger."""
    global _configured
    logger = logging.getLogger("password_analyzer")

    if _configured:
        return logger

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger.setLevel(level)

    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    stream_handler = logging.StreamHandler()

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    file_handler.setFormatter(formatter)
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

    _configured = True
    return logger


def get_logger() -> logging.Logger:
    return configure_logging()
