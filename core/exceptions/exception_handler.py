"""
Centralized exception handling mechanism.

Supports UI, API, AI and core framework operations.
"""

import logging
from contextlib import contextmanager, suppress
from datetime import UTC, datetime

from core.exceptions.exception_classifier import ExceptionClassifier
from core.logging.logger_utils import LoggerUtils


class ExceptionHandler:
    """Common exception handler for all automation modules."""

    # ========================================================
    # EXCEPTION HANDLING
    # ========================================================

    @classmethod
    def handle(
        cls,
        error: Exception,
        operation: str = "Framework operation",
        module: str = "Framework",
    ) -> dict:
        """
        Classify and log an exception.

        This method does not suppress or replace
        the original exception.

        Operation and module must contain safe labels,
        not credentials, URLs or request payloads.
        """

        existing = getattr(error, "_framework_exception_details", None)
        if isinstance(existing, dict):
            return dict(existing)

        exception_details = ExceptionClassifier.classify(error)

        exception_details.update(
            {
                "operation": operation,
                "module": module,
                "timestamp": datetime.now(UTC).isoformat(),
            }
        )

        # Some exception classes prohibit custom attributes. Logging still runs.
        with suppress(AttributeError, TypeError):
            error._framework_exception_details = dict(exception_details)
        cls._log_exception(exception_details)

        return exception_details

    # ========================================================
    # CENTRALIZED EXCEPTION LOGGING
    # ========================================================

    @staticmethod
    def _log_exception(details: dict) -> None:
        """Log standardized exception information."""

        try:
            logger = LoggerUtils.get_logger("ExceptionHandler")

            if not logger.hasHandlers():
                logger = logging.getLogger("FrameworkFallback")

            logger.error(
                "Category=%s | ErrorCode=%s | ExceptionType=%s | Module=%s | Operation=%s | Message=%s",
                details["category"],
                details["error_code"],
                details["exception_type"],
                details["module"],
                details["operation"],
                details["message"],
            )

        except Exception:  # noqa: BLE001 - Custom log handlers may raise arbitrary errors.
            ExceptionHandler._fallback("Centralized exception logging failed.")

    @staticmethod
    def _fallback(message: str) -> None:
        """Make a final logging attempt without losing the original traceback."""
        with suppress(Exception):
            logging.getLogger("FrameworkFallback").error(message)

    # ========================================================
    # SAFE EXCEPTION HANDLING
    # ========================================================

    @classmethod
    def _handle_safely(
        cls,
        error: Exception,
        operation: str,
        module: str,
    ) -> dict | None:
        """Prevent handler failures from masking test failures."""

        try:
            return cls.handle(
                error=error,
                operation=operation,
                module=module,
            )

        except Exception:  # noqa: BLE001 - Preserve the original error if classification fails.
            cls._fallback("Centralized exception handling failed.")
            return None

    # ========================================================
    # REUSABLE EXCEPTION GUARD
    # ========================================================

    @classmethod
    @contextmanager
    def guard(
        cls,
        operation: str = "Framework operation",
        module: str = "Framework",
    ):
        """
        Execute an operation with centralized exception handling.

        Preserves the original exception and traceback.
        """

        try:
            yield

        except Exception as error:
            cls._handle_safely(
                error=error,
                operation=operation,
                module=module,
            )

            raise
