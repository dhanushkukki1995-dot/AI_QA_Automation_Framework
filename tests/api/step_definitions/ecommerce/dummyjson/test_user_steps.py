"""
File: test_user_steps.py
Description: Maps User API BDD scenarios to reusable UserService methods.
Module: Ecommerce - DummyJSON
"""
from pytest_bdd import given, parsers, scenarios, then, when

from tests.api.services.ecommerce.dummyjson.user_service import UserService

scenarios("api/features/ecommerce/dummyjson/user.feature")

# Load external test data
@given(parsers.parse('the user API test data "{test_case_id}" is loaded'), target_fixture="test_data")
def load_user_test_data(user_service: UserService, test_case_id): return user_service.load_test_data(test_case_id)

# User CRUD operations
@when("the user retrieves a user by ID", target_fixture="response")
def retrieve_user(user_service: UserService, test_data): return user_service.retrieve_user(test_data)

@when("the user retrieves all users", target_fixture="response")
def retrieve_all_users(user_service: UserService, test_data): return user_service.retrieve_all_users(test_data)

@when("the user creates a new user", target_fixture="response")
def create_user(user_service: UserService, test_data): return user_service.add_user(test_data)

@when("the user updates an existing user", target_fixture="response")
def update_user(user_service: UserService, test_data): return user_service.modify_user(test_data)

@when("the user partially updates an existing user", target_fixture="response")
def patch_user(user_service: UserService, test_data): return user_service.partially_modify_user(test_data)

@when("the user deletes an existing user", target_fixture="response")
def delete_user(user_service: UserService, test_data): return user_service.remove_user(test_data)

# Search and filter operations
@when("the user searches for users", target_fixture="response")
def search_users(user_service: UserService, test_data): return user_service.search_user(test_data)

@when("the user filters users", target_fixture="response")
def filter_users(user_service: UserService, test_data): return user_service.filter_user(test_data)

# User-associated resources
@when("the user retrieves user carts", target_fixture="response")
def retrieve_user_carts(user_service: UserService, test_data): return user_service.retrieve_user_carts(test_data)

@when("the user retrieves user posts", target_fixture="response")
def retrieve_user_posts(user_service: UserService, test_data): return user_service.retrieve_user_posts(test_data)

@when("the user retrieves user todos", target_fixture="response")
def retrieve_user_todos(user_service: UserService, test_data): return user_service.retrieve_user_todos(test_data)

# Response validation
@then("the user API response should match the expected results")
def validate_user_response(user_service: UserService, response, test_data): user_service.validate_user_response(response, test_data)
