import logging
import json
import os
from datetime import datetime
from django.conf import settings


class ConsentiumFormatter(logging.Formatter):
    """
    Custom formatter for Consentium.
    Outputs structured JSON logs for production observability.
    """

    def format(self, record):
        log_object = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }

        if record.exc_info:
            log_object["exception"] = self.formatException(record.exc_info)

        if hasattr(record, "extra_data"):
            log_object["extra"] = record.extra_data

        return json.dumps(log_object)


def setup_logging():
    """
    Configures logging for the Consentium project.
    Sets up both StreamHandler (console) and FileHandler (log file).
    """
    logger = logging.getLogger("consentmanagement")
    logger.setLevel(logging.DEBUG if settings.DEBUG else logging.INFO)

    # Clear existing handlers
    if logger.hasHandlers():
        logger.handlers.clear()

    # Formatter selection
    if settings.DEBUG:
        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s [%(name)s:%(lineno)s] %(message)s"
        )
    else:
        formatter = ConsentiumFormatter()

    # Stream Handler (stdout)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    # File Handler
    log_dir = getattr(settings, "LOG_DIR", os.path.join(settings.BASE_DIR, "logs"))
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "consentium.log")

    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


# Central logger for project
logger = logging.getLogger("consentmanagement")


def get_logger(name: str):
    """Returns a logger for a specific module."""
    return logging.getLogger(f"consentmanagement.{name}")


# Initialize
setup_logging()
