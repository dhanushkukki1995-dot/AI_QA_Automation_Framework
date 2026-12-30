from pytest_bdd import given, parsers, scenarios, then, when

from tests.api.services.ecommerce.dummyjson.product_service import ProductService

scenarios("api/features/ecommerce/dummyjson/product.feature")


@given(parsers.parse('the product API test data "{test_case_id}" is loaded'), target_fixture="test_data")
def load_product_test_data(product_service: ProductService, test_case_id):
    return product_service.load_test_data(test_case_id)


@when("the user retrieves a product by ID", target_fixture="response")
def retrieve_product(product_service: ProductService, test_data):
    return product_service.retrieve_product(test_data)


@when("the user retrieves all products", target_fixture="response")
def retrieve_all_products(product_service: ProductService, test_data):
    return product_service.retrieve_all_products(test_data)


@when("the user searches for products", target_fixture="response")
def search_products(product_service: ProductService, test_data):
    return product_service.search_product(test_data)


@when("the user creates a product", target_fixture="response")
def create_product(product_service: ProductService, test_data):
    return product_service.add_product(test_data)


@when("the user updates a product", target_fixture="response")
def update_product(product_service: ProductService, test_data):
    return product_service.modify_product(test_data)


@when("the user partially updates a product", target_fixture="response")
def patch_product(product_service: ProductService, test_data):
    return product_service.partially_modify_product(test_data)


@when("the user deletes a product", target_fixture="response")
def delete_product(product_service: ProductService, test_data):
    return product_service.remove_product(test_data)


@when("the user retrieves product categories", target_fixture="response")
def retrieve_categories(product_service: ProductService):
    return product_service.get_categories()


@when("the user retrieves the product category list", target_fixture="response")
def retrieve_category_list(product_service: ProductService):
    return product_service.get_category_list()


@when("the user retrieves products by category", target_fixture="response")
def retrieve_products_by_category(product_service: ProductService, test_data):
    return product_service.retrieve_products_by_category(test_data)


@then("the product API response should match the expected results")
def validate_product_response(product_service: ProductService, response, test_data):
    product_service.validate_product_response(response, test_data)
