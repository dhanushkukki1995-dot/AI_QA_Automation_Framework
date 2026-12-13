"""
Centralized exception classifier.

Identifies native Python, Playwright, Requests
and custom framework exceptions.
"""

import json

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from requests import exceptions as requests_exceptions

from core.exceptions.framework_exceptions import FrameworkError


class ExceptionClassifier:
    """Classifies exceptions into standardized framework categories."""

    # ========================================================
    # EXCEPTION CLASSIFICATION RULES
    # ========================================================

    EXCEPTION_RULES = (
        # UI AUTOMATION
        (
            PlaywrightTimeoutError,
            "UI",
            "UI_TIMEOUT",
            "UI operation exceeded the configured timeout.",
        ),
        (
            PlaywrightError,
            "UI",
            "UI_AUTOMATION_ERROR",
            "A browser automation operation failed.",
        ),
        # API AUTOMATION
        (
            requests_exceptions.Timeout,
            "API",
            "API_TIMEOUT",
            "API request exceeded the configured timeout.",
        ),
        (
            requests_exceptions.ConnectionError,
            "API",
            "API_CONNECTION_ERROR",
            "Unable to establish an API connection.",
        ),
        (
            requests_exceptions.HTTPError,
            "API",
            "API_RESPONSE_ERROR",
            "An unexpected HTTP response was received.",
        ),
        (
            requests_exceptions.JSONDecodeError,
            "API",
            "API_RESPONSE_ERROR",
            "Unable to decode the API response as JSON.",
        ),
        (
            requests_exceptions.RequestException,
            "API",
            "API_REQUEST_ERROR",
            "An API request operation failed.",
        ),
        # VALIDATION
        (
            AssertionError,
            "VALIDATION",
            "VALIDATION_ERROR",
            "Test assertion or validation failed.",
        ),
        # NATIVE PYTHON EXCEPTIONS
        (
            FileNotFoundError,
            "FRAMEWORK",
            "FILE_NOT_FOUND",
            "A required file could not be found.",
        ),
        (
            PermissionError,
            "FRAMEWORK",
            "PERMISSION_ERROR",
            "Permission denied for the requested operation.",
        ),
        (
            json.JSONDecodeError,
            "FRAMEWORK",
            "INVALID_JSON",
            "Invalid JSON content was encountered.",
        ),
        (
            ImportError,
            "FRAMEWORK",
            "DEPENDENCY_ERROR",
            "A required Python module could not be imported.",
        ),
        (
            KeyError,
            "FRAMEWORK",
            "KEY_ERROR",
            "A required dictionary key was not found.",
        ),
        (
            TypeError,
            "FRAMEWORK",
            "TYPE_ERROR",
            "An operation received an incompatible data type.",
        ),
        (
            ValueError,
            "FRAMEWORK",
            "VALUE_ERROR",
            "An operation received an invalid value.",
        ),
        (
            TimeoutError,
            "FRAMEWORK",
            "OPERATION_TIMEOUT",
            "An operation exceeded its allowed time.",
        ),
        (
            OSError,
            "FRAMEWORK",
            "SYSTEM_ERROR",
            "An operating system or file operation failed.",
        ),
    )

    # ========================================================
    # CUSTOM FRAMEWORK EXCEPTION CLASSIFICATION
    # ========================================================

    @staticmethod
    def _classify_framework_exception(
        error: FrameworkError,
    ) -> dict:

        return {
            "category": error.category,
            "error_code": error.error_code,
            "exception_type": type(error).__name__,
            "message": (f"{error.error_code.replace('_', ' ').title()} occurred."),
        }

    # ========================================================
    # NATIVE EXCEPTION CLASSIFICATION
    # ========================================================

    @classmethod
    def classify(cls, error: Exception) -> dict:
        """
        Return standardized exception information.

        Classification does not suppress, replace or
        modify the original exception.
        """

        if not isinstance(error, Exception):
            raise TypeError("ExceptionClassifier requires an Exception instance.")

        # Custom framework exceptions take priority.

        if isinstance(error, FrameworkError):
            return cls._classify_framework_exception(error)

        # Identify native exceptions using ordered rules.

        for (
            exception_class,
            category,
            error_code,
            message,
        ) in cls.EXCEPTION_RULES:
            if isinstance(error, exception_class):
                return {
                    "category": category,
                    "error_code": error_code,
                    "exception_type": type(error).__name__,
                    "message": message,
                }

        # Fallback for unrecognized exceptions.

        return {
            "category": "UNKNOWN",
            "error_code": "UNEXPECTED_ERROR",
            "exception_type": type(error).__name__,
            "message": "An unexpected exception occurred.",
        }
