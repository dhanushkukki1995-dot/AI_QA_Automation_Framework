import os

from dotenv import load_dotenv

from config.settings.framework_config import PROJECT_ROOT
from core.exceptions import ConfigurationError
from core.exceptions.exception_handler import ExceptionHandler
from core.logging.logger_utils import LoggerUtils


class SecretManager:
    """
    Centralized secret management for UI, API,
    AI and LLM automation.
    """

    logger = LoggerUtils.get_logger("SecretManager")

    # ==========================================
    # LOAD ENVIRONMENT VARIABLES
    # ==========================================

    @classmethod
    def load_environment(cls) -> None:
        with ExceptionHandler.guard(operation="Load environment variables", module="SecretManager"):
            load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=False, interpolate=False)

            cls.logger.debug("Environment variables initialized")

    # ==========================================
    # RETRIEVE REQUIRED SECRET
    # ==========================================

    @classmethod
    def get_secret(cls, name: str) -> str:
        with ExceptionHandler.guard(operation="Retrieve required secret", module="SecretManager"):
            if not isinstance(name, str) or not name.strip():
                raise ConfigurationError("Invalid secret identifier")

            cls.load_environment()

            value = os.getenv(name)

            if value is None or not value.strip():
                raise ConfigurationError("Required environment variable is missing")

            return value

    # ==========================================
    # CHECK SECRET AVAILABILITY
    # ==========================================

    @classmethod
    def has_secret(cls, name: str) -> bool:
        cls.load_environment()

        value = os.getenv(name)

        return bool(value is not None and value.strip())
