"""Tests for JSON logging formatter and redaction rules."""

import json
import logging

from crop_guard.logging_config import JSONFormatter


def test_json_formatter_standard_fields():
    formatter = JSONFormatter()
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname=__file__,
        lineno=10,
        msg="Test event occurred",
        args=(),
        exc_info=None,
    )
    formatted = formatter.format(record)
    data = json.loads(formatted)
    assert data["level"] == "INFO"
    assert data["logger"] == "test_logger"
    assert data["message"] == "Test event occurred"
    assert "timestamp" in data


def test_json_formatter_omits_raw_bytes():
    formatter = JSONFormatter()
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname=__file__,
        lineno=20,
        msg="Processing image",
        args=(),
        exc_info=None,
    )
    record.image_bytes = b"\xff\xd8\xff\xe0" * 100
    formatted = formatter.format(record)
    data = json.loads(formatted)
    assert "image_bytes" in data
    assert "bytes omitted" in data["image_bytes"]
    assert not isinstance(data["image_bytes"], bytes)


def test_json_formatter_truncates_long_user_text_at_info():
    formatter = JSONFormatter()
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname=__file__,
        lineno=30,
        msg="Diagnosing crop",
        args=(),
        exc_info=None,
    )
    record.user_text = "A" * 200
    formatted = formatter.format(record)
    data = json.loads(formatted)
    assert len(data["user_text"]) <= 60
    assert data["user_text"].endswith("...")
