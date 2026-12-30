"""DummyJSON service fixtures."""
import pytest

from tests.api.services.ecommerce.dummyjson.auth_service import AuthService
from tests.api.services.ecommerce.dummyjson.product_service import ProductService
from tests.api.services.ecommerce.dummyjson.user_service import UserService


@pytest.fixture(scope="function")
def product_service(api_client):
    """Provide the product API service."""

    return ProductService(api_client)


@pytest.fixture(scope="function")
def user_service(api_client):
    """Provide the user API service."""

    return UserService(api_client)


@pytest.fixture(scope="function")
def auth_service(api_client):
    """Provide the authentication API service."""

    return AuthService(api_client)
