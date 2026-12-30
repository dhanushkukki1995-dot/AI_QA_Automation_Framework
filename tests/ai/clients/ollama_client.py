
"""File: ollama_client.py
Module: AI Automation
Description: Reusable Ollama client for LLM communication and response processing.
"""
from requests import exceptions as request_errors

from core.exceptions import (
    AIConnectionError,
    AIExecutionError,
    AIResponseError,
    AITimeoutError,
)
from core.exceptions.exception_handler import ExceptionHandler
from core.logging.logger_utils import LoggerUtils
from tests.api.clients.base_api_client import BaseAPIClient


class OllamaClient:
    """Manages communication with the Ollama LLM."""
    GENERATE_ENDPOINT = "/api/generate"

    def __init__(self, api_client: BaseAPIClient):
        self.api_client = api_client
        self.settings = api_client.settings
        self.logger = LoggerUtils.get_logger("OllamaClient")

            # Generate multiple responses for consistency testing
    def generate_multiple_responses(self, prompt: str, iterations: int) -> list[dict]:
        return [self.generate_response(prompt) for _ in range(iterations)]

    # Generate AI response using external configuration
    def generate_response(self, prompt: str) -> dict:
        with ExceptionHandler.guard("Generate AI response", "OllamaClient"):
            if not isinstance(prompt, str) or not prompt.strip():
                raise AIExecutionError("AI prompt must be a non-empty string")
            payload = {
                "model": self.settings["model"],
                "prompt": prompt,
                "stream": self.settings["stream"],
                "options": {"temperature": self.settings["temperature"]}
            }
            self.logger.info("Generating AI response using model: %s", payload["model"])
            try:
                response = self.api_client.post(self.GENERATE_ENDPOINT, json=payload)
            except request_errors.Timeout as error:
                raise AITimeoutError("AI response generation timed out") from error
            except request_errors.ConnectionError as error:
                raise AIConnectionError("Unable to connect to Ollama") from error
            except request_errors.RequestException as error:
                raise AIExecutionError("AI request execution failed") from error
            if response.status_code != 200:
                raise AIResponseError(f"Unexpected AI response status: {response.status_code}")
            try:
                result = response.json()
            except ValueError as error:
                raise AIResponseError("Invalid AI JSON response") from error
            if not isinstance(result, dict) or not isinstance(result.get("response"), str):
                raise AIResponseError("Invalid AI response structure")
            if result.get("done") is not True:
                raise AIResponseError("AI response generation is incomplete")
            self.logger.info("AI response generated successfully")
            return result
