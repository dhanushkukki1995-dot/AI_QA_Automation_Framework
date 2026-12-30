"""Ollama client fixture."""
import pytest

from tests.ai.clients.ollama_client import OllamaClient
from tests.api.clients.base_api_client import BaseAPIClient


# AI CLIENT FIXTURE
@pytest.fixture(scope="function")
def ollama_client(api_client: BaseAPIClient) -> OllamaClient:
    """Provide a reusable Ollama client for each AI scenario."""
    return OllamaClient(api_client)
