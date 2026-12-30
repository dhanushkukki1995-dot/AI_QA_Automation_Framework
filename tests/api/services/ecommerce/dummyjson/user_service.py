"""
File: user_service.py
Description: Handles user API operations, test data loading and response validation.
Module: Ecommerce - DummyJSON
"""
from core.exceptions import APIRequestError
from core.utilities.test_data_manager import TestDataManager
from tests.api.endpoints.ecommerce.dummyjson_endpoints import DummyJSONEndpoints
from tests.api.validators.response_validator import ResponseValidator


class UserService:
    TEST_DATA_FILE = "api/ecommerce/dummyjson/user_data.json"

    def __init__(self, api_client): self.client = api_client

    # Endpoint validation
    @staticmethod
    def _user_endpoint(user_id, endpoint):
        if type(user_id) is not int or user_id <= 0:
            raise APIRequestError("Invalid user ID")
        return endpoint.format(user_id=user_id)

    # Reusable CRUD operations
    def get_all_users(self, params=None): return self.client.get(DummyJSONEndpoints.USERS, params=params)
    def get_user_by_id(self, user_id): return self.client.get(self._user_endpoint(user_id, DummyJSONEndpoints.USER_BY_ID))
    def create_user(self, payload): return self.client.post(DummyJSONEndpoints.ADD_USER, json=payload)
    def update_user(self, user_id, payload): return self.client.put(self._user_endpoint(user_id, DummyJSONEndpoints.USER_BY_ID), json=payload)
    def patch_user(self, user_id, payload): return self.client.patch(self._user_endpoint(user_id, DummyJSONEndpoints.USER_BY_ID), json=payload)
    def delete_user(self, user_id): return self.client.delete(self._user_endpoint(user_id, DummyJSONEndpoints.USER_BY_ID))

    # Search and filter operations
    def search_users(self, search_term): return self.client.get(DummyJSONEndpoints.SEARCH_USERS, params={"q": search_term})
    def filter_users(self, key, value): return self.client.get(DummyJSONEndpoints.FILTER_USERS, params={"key": key, "value": value})

    # User-associated resources
    def get_user_carts(self, user_id): return self.client.get(self._user_endpoint(user_id, DummyJSONEndpoints.USER_CARTS))
    def get_user_posts(self, user_id): return self.client.get(self._user_endpoint(user_id, DummyJSONEndpoints.USER_POSTS))
    def get_user_todos(self, user_id): return self.client.get(self._user_endpoint(user_id, DummyJSONEndpoints.USER_TODOS))

    # External test data management
    def load_test_data(self, test_case_id): return TestDataManager.get_test_case(self.TEST_DATA_FILE, test_case_id)

    # BDD CRUD automation
    def retrieve_user(self, test_data): return self.get_user_by_id(test_data["user_id"])
    def retrieve_all_users(self, test_data): return self.get_all_users(params=test_data.get("params"))
    def add_user(self, test_data): return self.create_user(test_data["payload"])
    def modify_user(self, test_data): return self.update_user(test_data["user_id"], test_data["payload"])
    def partially_modify_user(self, test_data): return self.patch_user(test_data["user_id"], test_data["payload"])
    def remove_user(self, test_data): return self.delete_user(test_data["user_id"])

    # BDD search and filter automation
    def search_user(self, test_data): return self.search_users(test_data["search_term"])
    def filter_user(self, test_data): return self.filter_users(test_data["key"], test_data["value"])

    # BDD associated resource automation
    def retrieve_user_carts(self, test_data): return self.get_user_carts(test_data["user_id"])
    def retrieve_user_posts(self, test_data): return self.get_user_posts(test_data["user_id"])
    def retrieve_user_todos(self, test_data): return self.get_user_todos(test_data["user_id"])

    # Validate response against external expectations
    def validate_user_response(self, response, test_data): ResponseValidator.validate_expected_response(response, test_data["expected"])
