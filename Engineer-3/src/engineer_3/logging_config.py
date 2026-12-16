import logging
import os
from pathlib import Path

LOG_PATH_ENV = "ORGANISER_LOG_PATH"
DEFAULT_LOG_PATH = "organiser.log"


def get_log_path() -> Path:
    return Path(os.environ.get(LOG_PATH_ENV, DEFAULT_LOG_PATH))


def setup_logging() -> Path:
    log_path = get_log_path()
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        force=True,
    )
    return log_path
