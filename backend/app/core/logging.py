"""Logging configuration for development and production environments."""
import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any

from app.config import settings


def _is_production() -> bool:
    return settings.env.lower() in ("production", "prod")


# Standard LogRecord attributes to exclude from extra fields
_STD_ATTRS = frozenset(
    {"name", "msg", "args", "created", "filename", "funcName", "levelname",
     "levelno", "lineno", "module", "msecs", "pathname", "process", "processName",
     "relativeCreated", "stack_info", "exc_info", "exc_text", "thread", "threadName",
     "message", "taskName"}
)


class JsonFormatter(logging.Formatter):
    """JSON formatter for production logs (log-aggregator friendly)."""

    def format(self, record: logging.LogRecord) -> str:
        log_data: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        # Include extra fields passed via logger.error(..., extra={...})
        for k, v in record.__dict__.items():
            if k not in _STD_ATTRS and v is not None:
                log_data[k] = v
        return json.dumps(log_data, default=str)


def setup_logging() -> logging.Logger:
    """
    Configure logging based on environment.
    - Development: DEBUG level, human-readable console output
    - Production: INFO level, JSON structured logs
    """
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    # Remove existing handlers to avoid duplicates (e.g. in tests)
    for h in root.handlers[:]:
        root.removeHandler(h)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG)

    if _is_production():
        handler.setFormatter(JsonFormatter())
        root.setLevel(logging.INFO)
    else:
        fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
        handler.setFormatter(logging.Formatter(fmt, datefmt="%Y-%m-%d %H:%M:%S"))

    root.addHandler(handler)

    logger = logging.getLogger("app")
    logger.setLevel(logging.DEBUG)
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Get a logger instance. Use 'app' or module name."""
    return logging.getLogger(name or "app")


# Initialize on import
logger = setup_logging()
