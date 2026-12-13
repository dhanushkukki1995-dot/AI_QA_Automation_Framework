import re

from ui.base.base_page import BasePage
from ui.locators.login_locators import LoginLocators


class LoginPage(BasePage):
    def __init__(self, page):
        super().__init__(page)

    # ==========================================
    # OPEN APPLICATION
    # ==========================================

    def open(self, base_url):
        self.open_url(base_url)

    # ==========================================
    # ENTER USERNAME
    # ==========================================

    def enter_username(self, username):
        self.enter_text(LoginLocators.USERNAME, username, "Username field")

    # ==========================================
    # ENTER PASSWORD
    # ==========================================

    def enter_password(self, password):
        self.enter_text(LoginLocators.PASSWORD, password, "Password field")

    # ==========================================
    # CLICK LOGIN
    # ==========================================

    def click_login(self):
        self.click(LoginLocators.LOGIN_BUTTON, "Login button")

    # ==========================================
    # LOGIN BUSINESS WORKFLOW
    # ==========================================

    def login(self, username, password):
        self.logger.info("Performing login operation")

        self.enter_username(username)

        self.enter_password(password)

        self.click_login()

    # ==========================================
    # LOGIN ERROR OPERATIONS
    # ==========================================

    def is_error_visible(self):
        return self.is_visible(LoginLocators.ERROR_MESSAGE, "Login error message")

    def get_error_message(self):
        return self.get_text(LoginLocators.ERROR_MESSAGE, "Login error message")

    def verify_login_error(self, expected_error):
        self.logger.info("Verifying unsuccessful login")

        self.assert_visible(LoginLocators.ERROR_MESSAGE, "Login error message")

        self.assert_text(LoginLocators.ERROR_MESSAGE, expected_error, "Login error message")

    # ==========================================
    # SUCCESSFUL LOGIN VALIDATION
    # ==========================================

    def is_products_page(self):
        result = self.get_current_url().endswith("/inventory.html")

        self.logger.debug("Products page validation result: %s", result)

        return result

    def verify_products_page(self):
        self.logger.info("Verifying successful login")

        self.assert_url(re.compile(r"/inventory\.html$"))
