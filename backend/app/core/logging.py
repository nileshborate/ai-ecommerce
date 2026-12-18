"""Logging setup (Episode 026).
 
Every log line carries the request id, so all lines of one request can be found together.
LOG_FORMAT=text  → easy to read in the terminal (development)
LOG_FORMAT=json  → one JSON object per line, for log tools like CloudWatch (production)
"""
import json
import logging
import logging.config
from contextvars import ContextVar
from datetime import datetime, timezone

# The id of the request this code is running for. "-" = not inside a request (e.g. startup).
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

# Episode 037: the caller's IP address, for the rate limiter and the audit log.
client_ip_var: ContextVar[str] = ContextVar("client_ip", default="-")

class RequestIdFilter(logging.Filter):
    """Adds record.request_id to every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get()
        return True

class JsonFormatter(logging.Formatter):
    """One JSON object per line. Extra fields (logger.info(..., extra={...})) are included."""

    STANDARD = set(logging.makeLogRecord({}).__dict__) | {"message", "asctime", "request_id"}
    
    def format(self, record: logging.LogRecord) -> str:
        data = {
            "time": datetime.fromtimestamp(record.created, timezone.utc).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", "-"),
        }
        data.update({k: v for k, v in record.__dict__.items() if k not in self.STANDARD})
        if record.exc_info:
            data["exception"] = self.formatException(record.exc_info)
        return json.dumps(data, default=str)

def setup_logging(level: str = "INFO", fmt: str = "text") -> None:
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "filters": {"request_id": {"()": RequestIdFilter}},
        "formatters": {
            "text": {"format": "%(asctime)s %(levelname)-7s [%(request_id)s] %(name)s: %(message)s"},
            "json": {"()": JsonFormatter},
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "json" if fmt == "json" else "text",
                "filters": ["request_id"],
            }
        },
        # Our own loggers are all named "shopsphere.<something>".
        "loggers": {"shopsphere": {"handlers": ["console"], "level": level.upper(), "propagate": True}},
    })