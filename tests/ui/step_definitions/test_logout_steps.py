
"""File: test_logout_steps.py
Module: Ecommerce - SauceDemo - UI
Description: BDD step definitions for logout functionality.
"""
from pytest_bdd import parsers, scenarios, then, when

from core.utilities.test_data_manager import TestDataManager
from tests.ui.pages.inventory_page import InventoryPage
from tests.ui.pages.login_page import LoginPage

# FEATURE REGISTRATION AND TEST DATA
scenarios("ui/features/logout.feature")
LOGOUT_DATA_FILE = "ui/logout_data.json"
# LOGOUT OPERATIONS
@when("the user logs out of SauceDemo")
def logout_from_saucedemo(inventory_page: InventoryPage):
    inventory_page.logout()
# LOGOUT VALIDATIONS
@then(parsers.parse('the login page should match the expected details for "{test_case_id}"'))
def verify_login_page(login_page: LoginPage, test_case_id):
    test_data = TestDataManager.get_test_case(LOGOUT_DATA_FILE, test_case_id)
    login_page.verify_login_page(test_data["expected_url"])
