
"""File: test_login_steps.py
Module: Ecommerce - SauceDemo - UI
Description: BDD step definitions for login functionality.
"""
from pytest_bdd import given, parsers, scenarios, then, when

from tests.ui.pages.login_page import LoginPage

# FEATURE REGISTRATION
scenarios("ui/features/login.feature")
# LOGIN OPERATIONS
@given("the user opens the SauceDemo application")
def open_saucedemo(login_page: LoginPage, settings):
    login_page.open(settings["base_url"])
@when(parsers.parse('the user logs in using test case "{test_case_id}"'))
def login_using_test_case(login_page: LoginPage, test_case_id):
    login_page.login_with_test_data(test_case_id)
# LOGIN VALIDATIONS
@then("the user should see the products page")
def verify_products_page(login_page: LoginPage):
    login_page.verify_products_page()
@then(parsers.parse('the user should see the expected login error for "{test_case_id}"'))
def verify_login_error(login_page: LoginPage, test_case_id):
    login_page.verify_login_error_using_test_case(test_case_id)
