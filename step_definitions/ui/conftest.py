
"""File: conftest.py
Module: Ecommerce - SauceDemo - UI
Description: Shared BDD step definitions for UI automation.
"""
from pytest_bdd import given, parsers, when

from ui.pages.inventory_page import InventoryPage
from ui.pages.login_page import LoginPage


# SHARED LOGIN STEPS
@given(parsers.parse('the user is logged in to SauceDemo using test case "{test_case_id}"'))
def login_to_saucedemo(login_page: LoginPage, settings, test_case_id):
    login_page.login_using_test_case(settings["base_url"], test_case_id)
# SHARED SHOPPING CART STEPS
@when("the user opens the shopping cart")
def open_shopping_cart(inventory_page: InventoryPage):
    inventory_page.open_cart()
