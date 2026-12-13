"""
Centralized custom exception hierarchy.

Supports framework, UI, API and AI automation.
"""

# ============================================================
# BASE FRAMEWORK EXCEPTION
# ============================================================


class FrameworkError(Exception):
    """Base exception for all custom framework exceptions."""

    error_code = "FRAMEWORK_ERROR"
    category = "FRAMEWORK"


# ============================================================
# CORE FRAMEWORK EXCEPTIONS
# ============================================================


class ConfigurationError(FrameworkError):
    """Invalid or missing framework configuration."""

    error_code = "CONFIGURATION_ERROR"


class TestDataError(FrameworkError):
    """Missing, invalid or unreadable test data."""

    error_code = "TEST_DATA_ERROR"


class DependencyError(FrameworkError):
    """Missing framework dependency or external resource."""

    error_code = "DEPENDENCY_ERROR"


class ArtifactError(FrameworkError):
    """Failure while generating or managing test artifacts."""

    error_code = "ARTIFACT_ERROR"


# ============================================================
# UI AUTOMATION EXCEPTIONS
# ============================================================


class UIAutomationError(FrameworkError):
    """Base exception for UI automation failures."""

    error_code = "UI_AUTOMATION_ERROR"
    category = "UI"


class BrowserInitializationError(UIAutomationError):
    """Failure while initializing the browser."""

    error_code = "BROWSER_INITIALIZATION_ERROR"


class ElementNotFoundError(UIAutomationError):
    """Required UI element could not be located."""

    error_code = "ELEMENT_NOT_FOUND"


class ElementInteractionError(UIAutomationError):
    """Failure while interacting with a UI element."""

    error_code = "ELEMENT_INTERACTION_ERROR"


class UITimeoutError(UIAutomationError):
    """UI operation exceeded the configured timeout."""

    error_code = "UI_TIMEOUT"


class NavigationError(UIAutomationError):
    """Failure during page navigation."""

    error_code = "NAVIGATION_ERROR"


# ============================================================
# API AUTOMATION EXCEPTIONS
# ============================================================


class APIAutomationError(FrameworkError):
    """Base exception for API automation failures."""

    error_code = "API_AUTOMATION_ERROR"
    category = "API"


class APIConnectionError(APIAutomationError):
    """Unable to establish an API connection."""

    error_code = "API_CONNECTION_ERROR"


class APITimeoutError(APIAutomationError):
    """API request exceeded the configured timeout."""

    error_code = "API_TIMEOUT"


class APIAuthenticationError(APIAutomationError):
    """Unexpected authentication or token acquisition failure."""

    error_code = "API_AUTHENTICATION_ERROR"


class APIRequestError(APIAutomationError):
    """Failure while preparing or executing an API request."""

    error_code = "API_REQUEST_ERROR"


class APIResponseError(APIAutomationError):
    """Unable to process the API response."""

    error_code = "API_RESPONSE_ERROR"


class APISchemaError(APIAutomationError):
    """API response does not satisfy the required schema."""

    error_code = "API_SCHEMA_ERROR"


# ============================================================
# COMMON VALIDATION EXCEPTIONS
# ============================================================


class ValidationError(FrameworkError):
    """Failure during business or functional validation."""

    error_code = "VALIDATION_ERROR"
    category = "VALIDATION"


# ============================================================
# AI / LLM AUTOMATION EXCEPTIONS
# ============================================================


class AIExecutionError(FrameworkError):
    """Base exception for AI automation execution failures."""

    error_code = "AI_EXECUTION_ERROR"
    category = "AI"


class AIConnectionError(AIExecutionError):
    """Unable to connect to the AI model or provider."""

    error_code = "AI_CONNECTION_ERROR"


class AITimeoutError(AIExecutionError):
    """AI model invocation exceeded the configured timeout."""

    error_code = "AI_TIMEOUT"


class AIResponseError(AIExecutionError):
    """Unable to process the AI model response."""

    error_code = "AI_RESPONSE_ERROR"


class AIEvaluationError(AIExecutionError):
    """Failure while executing AI response evaluation."""

    error_code = "AI_EVALUATION_ERROR"
