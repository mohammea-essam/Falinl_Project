from __future__ import annotations

from datetime import datetime, timezone
import logging


def setup_logger(name: str = 'recommender') -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(name)s | %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


logger = setup_logger()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
