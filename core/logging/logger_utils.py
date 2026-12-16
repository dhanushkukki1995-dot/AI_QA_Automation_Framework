
"""File: logger_utils.py
Module: Framework Logging
Description: Centralized logging with sequential and parallel execution support.
"""
import logging
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from config.settings.framework_config import (
    CONSOLE_LOGGING,
    FILE_LOGGING,
    LOG_DATE_FORMAT,
    LOG_DIR,
    LOG_FORMAT,
)


class LoggerUtils:
    LOGGER_NAME = "AI_QA_Framework"

    # Initialize execution logger
    @staticmethod
    def initialize_logger(settings):
        logger = logging.getLogger(LoggerUtils.LOGGER_NAME)
        logger.setLevel(getattr(logging, settings["log_level"]))
        logger.propagate = False
        LoggerUtils.close_logger()
        worker_id = settings.get("worker_id", "main")
        formatter = logging.Formatter(f"{LOG_FORMAT} | Worker: {worker_id}", datefmt=LOG_DATE_FORMAT)

        # Console logging
        if CONSOLE_LOGGING:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        # Worker-specific file logging
        if FILE_LOGGING:
            log_folder = Path(LOG_DIR) / settings["domain"] / settings["application"] / settings["environment"]
            log_folder.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = uuid4().hex[:8]
            log_file = log_folder / f"execution_{worker_id}_{timestamp}_{unique_id}.log"
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        return logger

    # Retrieve module-specific logger
    @staticmethod
    def get_logger(module_name=None):
        logger_name = LoggerUtils.LOGGER_NAME
        if module_name: logger_name = f"{logger_name}.{module_name}"
        return logging.getLogger(logger_name)

    # Close execution logger
    @staticmethod
    def close_logger():
        logger = logging.getLogger(LoggerUtils.LOGGER_NAME)
        for handler in logger.handlers[:]:
            handler.flush()
            handler.close()
            logger.removeHandler(handler)
