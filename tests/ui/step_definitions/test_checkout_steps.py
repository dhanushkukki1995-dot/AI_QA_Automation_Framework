
"""File: test_checkout_steps.py
Module: Ecommerce - SauceDemo - UI
Description: BDD step definitions for checkout functionality.
"""
from pytest_bdd import parsers, scenarios, then, when

from core.utilities.test_data_manager import TestDataManager
from tests.ui.pages.cart_page import CartPage
from tests.ui.pages.checkout_page import CheckoutPage
from tests.ui.pages.inventory_page import InventoryPage

# FEATURE REGISTRATION AND TEST DATA
scenarios("ui/features/checkout.feature")
CHECKOUT_DATA_FILE = "ui/checkout_data.json"
# CHECKOUT ACTIONS
@when(parsers.parse('the user adds checkout products using test case "{test_case_id}"'))
def add_checkout_products(inventory_page: InventoryPage, test_case_id):
    test_data = TestDataManager.get_test_case(CHECKOUT_DATA_FILE, test_case_id)
    inventory_page.add_products_to_cart(test_data["products_to_add"])
@when("the user proceeds to checkout")
def proceed_to_checkout(cart_page: CartPage):
    cart_page.proceed_to_checkout()
@when(parsers.parse('the user submits checkout information using test case "{test_case_id}"'))
def submit_checkout_information(checkout_page: CheckoutPage, test_case_id):
    test_data = TestDataManager.get_test_case(CHECKOUT_DATA_FILE, test_case_id)
    checkout_page.submit_checkout_information(test_data["first_name"], test_data["last_name"], test_data["postal_code"])
@when("the user completes the order")
def complete_order(checkout_page: CheckoutPage):
    checkout_page.complete_order()
# CHECKOUT VALIDATIONS
@then(parsers.parse('the checkout error should match the expected error for "{test_case_id}"'))
def verify_checkout_error(checkout_page: CheckoutPage, test_case_id):
    test_data = TestDataManager.get_test_case(CHECKOUT_DATA_FILE, test_case_id)
    checkout_page.verify_checkout_error(test_data["expected_error"])
@then(parsers.parse('the checkout order summary should match the expected details for "{test_case_id}"'))
def verify_order_summary(checkout_page: CheckoutPage, test_case_id):
    test_data = TestDataManager.get_test_case(CHECKOUT_DATA_FILE, test_case_id)
    checkout_page.verify_order_summary(test_data)
@then(parsers.parse('the order confirmation should match the expected details for "{test_case_id}"'))
def verify_order_confirmation(checkout_page: CheckoutPage, test_case_id):
    test_data = TestDataManager.get_test_case(CHECKOUT_DATA_FILE, test_case_id)
    checkout_page.verify_order_confirmation(test_data)
