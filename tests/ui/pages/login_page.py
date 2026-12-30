
"""File: login_page.py
Module: Ecommerce - SauceDemo - UI
Description: Handles login operations and login page validations.
"""
import re

from playwright.sync_api import Page

from core.utilities.test_data_manager import TestDataManager
from tests.ui.base.base_page import BasePage
from tests.ui.locators.login_locators import LoginLocators

LOGIN_DATA_FILE = "ui/login_data.json"


class LoginPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
    # APPLICATION NAVIGATION
    def open(self, base_url):
        self.open_url(base_url)
    # LOGIN OPERATIONS
    def enter_username(self, username):
        self.enter_text(LoginLocators.USERNAME, username, "Username field")
    def enter_password(self, password):
        self.enter_text(LoginLocators.PASSWORD, password, "Password field")
    def click_login(self):
        self.click(LoginLocators.LOGIN_BUTTON, "Login button")
    def login(self, username, password):
        self.logger.info("Performing login operation")
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
    # TEST DATA DRIVEN LOGIN
    def login_with_test_data(self, test_case_id):
        test_data = TestDataManager.get_test_case(LOGIN_DATA_FILE, test_case_id)
        self.login(test_data["username"], test_data["password"])
    def login_using_test_case(self, base_url, test_case_id):
        self.open(base_url)
        self.login_with_test_data(test_case_id)
        self.verify_products_page()
    # LOGIN VALIDATIONS
    def verify_login_error_using_test_case(self, test_case_id):
        test_data = TestDataManager.get_test_case(LOGIN_DATA_FILE, test_case_id)
        if test_data["expected_result"] != "failure":
            raise ValueError(f"Test case {test_case_id} is not configured as a negative login scenario")
        if not test_data["expected_error"]:
            raise ValueError(f"Expected error is missing for test case {test_case_id}")
        self.verify_login_error(test_data["expected_error"])
    def verify_login_error(self, expected_error):
        self.logger.info("Verifying unsuccessful login")
        self.assert_visible(LoginLocators.ERROR_MESSAGE, "Login error message")
        self.assert_text(LoginLocators.ERROR_MESSAGE, expected_error, "Login error message")
    def verify_products_page(self):
        self.logger.info("Verifying successful login")
        self.assert_url(re.compile(r"/inventory\.html$"))
    def verify_login_page(self, expected_url):
        self.assert_url(expected_url)
        self.assert_visible(LoginLocators.USERNAME, "Username field")
        self.assert_visible(LoginLocators.PASSWORD, "Password field")
        self.assert_visible(LoginLocators.LOGIN_BUTTON, "Login button")
