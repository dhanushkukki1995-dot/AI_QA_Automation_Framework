
"""File: test_cart_steps.py
Module: Ecommerce - SauceDemo - UI
Description: BDD step definitions for shopping cart functionality.
"""
from pytest_bdd import parsers, scenarios, then, when

from core.utilities.test_data_manager import TestDataManager
from tests.ui.pages.cart_page import CartPage
from tests.ui.pages.inventory_page import InventoryPage

# FEATURE REGISTRATION AND TEST DATA
scenarios("ui/features/cart.feature")
CART_DATA_FILE = "ui/cart_data.json"

# WHEN
@when(parsers.parse('the user adds products to the cart using test case "{test_case_id}"'))
def add_products_to_cart(inventory_page: InventoryPage, test_case_id):
    test_data = TestDataManager.get_test_case(CART_DATA_FILE, test_case_id)
    inventory_page.add_products_to_cart(test_data["products_to_add"])


@when(parsers.parse('the user removes a product using test case "{test_case_id}"'))
def remove_product(cart_page: CartPage, test_case_id):
    test_data = TestDataManager.get_test_case(CART_DATA_FILE, test_case_id)
    cart_page.remove_product(test_data["product_to_remove"])

# THEN
@then(parsers.parse('the shopping cart should contain the expected products for "{test_case_id}"'))
def verify_shopping_cart(cart_page: CartPage, test_case_id):
    test_data = TestDataManager.get_test_case(CART_DATA_FILE, test_case_id)
    cart_page.verify_cart(test_data["expected_products"], test_data["expected_cart_count"])
