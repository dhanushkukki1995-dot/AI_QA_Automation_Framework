"""
File: auth_service.py
Description: Handles authentication, token management, test data loading and response validation.
Module: Ecommerce - DummyJSON
"""
from core.utilities.secret_manager import SecretManager
from core.utilities.test_data_manager import TestDataManager
from tests.api.endpoints.ecommerce.dummyjson_endpoints import DummyJSONEndpoints
from tests.api.validators.response_validator import ResponseValidator


class AuthService:
    TEST_DATA_FILE = "api/ecommerce/dummyjson/auth_data.json"

    def __init__(self, api_client): self.client = api_client

    # Reusable authentication operations
    def login(self, username, password):
        self.client._validate_authentication(username, password)
        return self.client.post(DummyJSONEndpoints.LOGIN, json={"username": username, "password": password})

    def login_using_secrets(self, username_secret, password_secret): return self.login(SecretManager.get_secret(username_secret), SecretManager.get_secret(password_secret))
    def set_access_token(self, access_token): self.client.set_bearer_token(access_token)
    def get_current_user(self): return self.client.get(DummyJSONEndpoints.CURRENT_USER)

    def refresh_access_token(self, refresh_token):
        self.client._validate_authentication(refresh_token)
        return self.client.post(DummyJSONEndpoints.REFRESH_TOKEN, json={"refreshToken": refresh_token})

    def clear_authentication(self): self.client.clear_authentication()

    # External test data management
    def load_test_data(self, test_case_id): return TestDataManager.get_test_case(self.TEST_DATA_FILE, test_case_id)

    # BDD login operations
    def login_with_valid_credentials(self, test_data): return self.login_using_secrets(test_data["username_secret"], test_data["password_secret"])
    def login_with_invalid_credentials(self, test_data): return self.login(**test_data["payload"])

    # Generate and validate authentication tokens
    def _get_login_token(self, test_data, token_name):
        response = self.login_with_valid_credentials(test_data)
        ResponseValidator.validate_status_code(response, 200)
        token = ResponseValidator.get_json_value(response, token_name)
        assert isinstance(token, str) and token.strip(), f"Missing or invalid {token_name}"
        return token

    # BDD authenticated user and token refresh operations
    def retrieve_authenticated_user(self, test_data):
        self.set_access_token(self._get_login_token(test_data, "accessToken"))
        return self.get_current_user()

    def refresh_authentication_tokens(self, test_data): return self.refresh_access_token(self._get_login_token(test_data, "refreshToken"))

    # BDD unauthorized access
    def access_without_authentication(self):
        self.clear_authentication()
        return self.get_current_user()

    # Validate response against external expectations
    def validate_auth_response(self, response, test_data):
        ResponseValidator.validate_expected_response(response, test_data["expected"])
        for field in test_data["expected"].get("required_fields", []):
            if field in ("accessToken", "refreshToken"):
                token = ResponseValidator.get_json_value(response, field)
                assert isinstance(token, str) and token.strip(), f"Missing or invalid {field}"
