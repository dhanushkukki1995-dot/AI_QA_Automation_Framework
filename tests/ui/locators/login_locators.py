
"""File: login_locators.py
Module: Ecommerce - SauceDemo - UI
Description: Centralized XPath locators for login functionality.
"""


class LoginLocators:
    USERNAME = "xpath=//input[@id='user-name']"
    PASSWORD = "xpath=//input[@id='password']"
    LOGIN_BUTTON = "xpath=//input[@id='login-button']"
    ERROR_MESSAGE = "xpath=//*[@data-test='error']"
