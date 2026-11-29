"""Structured JSON logging configuration for CropGuard."""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any, Dict


class JSONFormatter(logging.Formatter):
    """Custom logging formatter that outputs JSON strings."""

    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": self._sanitize_message(record),
        }

        # Add extra custom attributes
        for key, value in record.__dict__.items():
            if key not in {
                "name",
                "msg",
                "args",
                "levelname",
                "levelno",
                "pathname",
                "filename",
                "module",
                "exc_info",
                "exc_text",
                "stack_info",
                "lineno",
                "funcName",
                "created",
                "msecs",
                "relativeCreated",
                "thread",
                "threadName",
                "processName",
                "process",
                "message",
            }:
                # Never log raw image bytes or excessively long user descriptions at INFO
                if isinstance(value, (bytes, bytearray)):
                    log_data[key] = f"<{len(value)} bytes omitted>"
                elif key in {"user_text", "description", "raw_prompt"} and record.levelno <= logging.INFO:
                    if isinstance(value, str) and len(value) > 60:
                        log_data[key] = value[:57] + "..."
                    else:
                        log_data[key] = value
                else:
                    log_data[key] = value

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data, ensure_ascii=False)

    def _sanitize_message(self, record: logging.LogRecord) -> str:
        """Sanitize record message to prevent leaking raw bytes or sensitive text at INFO."""
        msg = record.getMessage()
        # If message contains huge byte-like strings or is excessively long at INFO level
        if record.levelno <= logging.INFO:
            if "bytes" in msg and len(msg) > 500:
                return msg[:300] + "... [truncated]"
        return msg


def setup_logging(level: str = "INFO") -> None:
    """Configure root logger with JSONFormatter."""
    root_logger = logging.getLogger()
    log_level = getattr(logging, level.upper(), logging.INFO)
    root_logger.setLevel(log_level)

    # Remove existing handlers to avoid duplicates
    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    root_logger.addHandler(handler)

    # Quiet external noisy libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.INFO)
