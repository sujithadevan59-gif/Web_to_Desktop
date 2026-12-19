"""Configure console and file logging for the automation project."""

import logging
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_LOG_DIRECTORY = PROJECT_ROOT / "output" / "Automation_Logs"
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging(log_directory: Path | str | None = None) -> logging.Logger:
    """Create the log directory and configure a reusable project logger."""
    directory = Path(log_directory) if log_directory is not None else DEFAULT_LOG_DIRECTORY
    directory.mkdir(parents=True, exist_ok=True)
    log_file = (directory / "automation.log").resolve()

    logger = logging.getLogger("ecommerce_automation")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    has_file_handler = any(
        isinstance(handler, logging.FileHandler)
        and Path(handler.baseFilename).resolve() == log_file
        for handler in logger.handlers
    )
    if not has_file_handler:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logger.addHandler(file_handler)

    has_console_handler = any(
        isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, logging.FileHandler)
        for handler in logger.handlers
    )
    if not has_console_handler:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logger.addHandler(console_handler)

    logger.info("Logging initialized. Log file: %s", log_file)
    return logger
