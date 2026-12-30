"""
File: test_auth_steps.py
Description: Maps authentication API BDD scenarios to reusable AuthService methods.
Module: Ecommerce - DummyJSON
"""
from pytest_bdd import given, parsers, scenarios, then, when

from tests.api.services.ecommerce.dummyjson.auth_service import AuthService

scenarios("api/features/ecommerce/dummyjson/auth.feature")

# Load external test data
@given(parsers.parse('the authentication API test data "{test_case_id}" is loaded'), target_fixture="test_data")
def load_auth_test_data(auth_service: AuthService, test_case_id): return auth_service.load_test_data(test_case_id)

# Login operations
@when("the user logs in with valid credentials", target_fixture="response")
def login_with_valid_credentials(auth_service: AuthService, test_data): return auth_service.login_with_valid_credentials(test_data)

@when("the user logs in with invalid credentials", target_fixture="response")
def login_with_invalid_credentials(auth_service: AuthService, test_data): return auth_service.login_with_invalid_credentials(test_data)

# Authenticated user and token refresh operations
@when("the user retrieves authenticated user details", target_fixture="response")
def retrieve_authenticated_user(auth_service: AuthService, test_data): return auth_service.retrieve_authenticated_user(test_data)

@when("the user refreshes authentication tokens", target_fixture="response")
def refresh_authentication_tokens(auth_service: AuthService, test_data): return auth_service.refresh_authentication_tokens(test_data)

# Unauthorized access
@when("the user accesses secured API without authentication", target_fixture="response")
def access_without_authentication(auth_service: AuthService): return auth_service.access_without_authentication()

# Response validation
@then("the authentication API response should match the expected results")
def validate_auth_response(auth_service: AuthService, response, test_data): auth_service.validate_auth_response(response, test_data)
