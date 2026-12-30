
"""File: test_inventory_steps.py
Module: Ecommerce - SauceDemo - UI
Description: BDD step definitions for inventory functionality.
"""
from pytest_bdd import parsers, scenarios, then, when

from core.utilities.test_data_manager import TestDataManager
from tests.ui.pages.inventory_page import InventoryPage

# FEATURE REGISTRATION AND TEST DATA
scenarios("ui/features/inventory.feature")
INVENTORY_DATA_FILE = "ui/inventory_data.json"


# WHEN
@when(parsers.parse('the user selects a product using test case "{test_case_id}"'))
def select_product(inventory_page: InventoryPage, test_case_id):
    test_data = TestDataManager.get_test_case(INVENTORY_DATA_FILE, test_case_id)
    inventory_page.select_product(test_data["product_name"])

@when(parsers.parse('the user sorts products using test case "{test_case_id}"'))
def sort_products(inventory_page: InventoryPage, test_case_id):
    test_data = TestDataManager.get_test_case(INVENTORY_DATA_FILE, test_case_id)
    inventory_page.sort_products(test_data["sort_value"])

# THEN
@then(parsers.parse('the user should see the expected products for "{test_case_id}"'))
def verify_products(inventory_page: InventoryPage, test_case_id):
    test_data = TestDataManager.get_test_case(INVENTORY_DATA_FILE, test_case_id)
    inventory_page.verify_products(test_data["expected_page_title"], test_data["expected_product_count"])

@then(parsers.parse('the user should see the expected product details for "{test_case_id}"'))
def verify_product_details(inventory_page: InventoryPage, test_case_id):
    test_data = TestDataManager.get_test_case(INVENTORY_DATA_FILE, test_case_id)
    inventory_page.verify_product_details(test_data["expected_product_name"], test_data["expected_price"])

@then(parsers.parse('the products should be sorted as expected for "{test_case_id}"'))
def verify_price_sorting(inventory_page: InventoryPage, test_case_id):
    test_data = TestDataManager.get_test_case(INVENTORY_DATA_FILE, test_case_id)
    inventory_page.verify_price_sorting(test_data["expected_sort_order"])
