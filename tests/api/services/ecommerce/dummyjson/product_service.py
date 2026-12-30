import re

from core.exceptions import APIRequestError
from core.utilities.test_data_manager import TestDataManager
from tests.api.endpoints.ecommerce.dummyjson_endpoints import (
    DummyJSONEndpoints,
)
from tests.api.validators.response_validator import ResponseValidator


class ProductService:
    TEST_DATA_FILE = "api/ecommerce/dummyjson/product_data.json"

    def __init__(self, api_client):
        self.client = api_client

    # ========================================================
    # ENDPOINT VALIDATION
    # ========================================================

    @staticmethod
    def _product_endpoint(product_id):
        if type(product_id) is not int or product_id <= 0:
            raise APIRequestError("Invalid product ID")

        return DummyJSONEndpoints.PRODUCT_BY_ID.format(product_id=product_id)

    # ========================================================
    # REUSABLE API METHODS
    # ========================================================

    def get_all_products(self, params=None):
        return self.client.get(DummyJSONEndpoints.PRODUCTS, params=params)

    def get_product_by_id(self, product_id):
        return self.client.get(self._product_endpoint(product_id))

    def create_product(self, payload):
        return self.client.post(DummyJSONEndpoints.ADD_PRODUCT, json=payload)

    def update_product(self, product_id, payload):
        return self.client.put(self._product_endpoint(product_id), json=payload)

    def patch_product(self, product_id, payload):
        return self.client.patch(self._product_endpoint(product_id), json=payload)

    def delete_product(self, product_id):
        return self.client.delete(self._product_endpoint(product_id))

    def search_products(self, search_term):
        return self.client.get(DummyJSONEndpoints.SEARCH_PRODUCTS, params={"q": search_term})

    def get_categories(self):
        return self.client.get(DummyJSONEndpoints.PRODUCT_CATEGORIES)

    def get_category_list(self):
        return self.client.get(DummyJSONEndpoints.CATEGORY_LIST)

    def get_products_by_category(self, category):
        if not isinstance(category, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", category):
            raise APIRequestError("Invalid product category")

        endpoint = DummyJSONEndpoints.PRODUCTS_BY_CATEGORY.format(category=category)

        return self.client.get(endpoint)

    # ========================================================
    # BDD TEST DATA METHODS
    # ========================================================

    def load_test_data(self, test_case_id):
        return TestDataManager.get_test_case(self.TEST_DATA_FILE, test_case_id)

    # ========================================================
    # BDD AUTOMATION METHODS
    # ========================================================

    def retrieve_product(self, test_data):
        return self.get_product_by_id(test_data["product_id"])

    def retrieve_all_products(self, test_data):
        return self.get_all_products(params=test_data.get("params"))

    def search_product(self, test_data):
        return self.search_products(test_data["search_term"])

    def add_product(self, test_data):
        return self.create_product(test_data["payload"])

    def modify_product(self, test_data):
        return self.update_product(test_data["product_id"], test_data["payload"])

    def partially_modify_product(self, test_data):
        return self.patch_product(test_data["product_id"], test_data["payload"])

    def remove_product(self, test_data):
        return self.delete_product(test_data["product_id"])

    def retrieve_products_by_category(self, test_data):
        return self.get_products_by_category(test_data["category"])

    # ========================================================
    # RESPONSE VALIDATION
    # ========================================================

    def validate_product_response(self, response, test_data):
        expected = test_data["expected"]

        list_path = None

        if expected.get("schema") == ("ecommerce/dummyjson/product_list_schema.json"):
            list_path = "products"

        ResponseValidator.validate_expected_response(response, expected, list_path=list_path)
