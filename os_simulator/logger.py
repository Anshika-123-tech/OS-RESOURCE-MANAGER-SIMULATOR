
import logging
from pathlib import Path
from datetime import datetime

# Store logs in the project root's logs folder.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "activity.log"

LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger("OSResourceManager")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)


def log_activity(action, status="SUCCESS", details=""):
    """Record simulator activities in the activity log."""

    message = f"{action} | Status: {status}"

    if details:
        message += f" | Details: {details}"

    if status == "ERROR":
        logger.error(message)
    elif status == "WARNING":
        logger.warning(message)
    else:
        logger.info(message)


def get_log_file():
    """Return the activity log file location."""
    return LOG_FILE
