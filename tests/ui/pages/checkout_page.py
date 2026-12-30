
"""File: checkout_page.py
Module: Ecommerce - SauceDemo - UI
Description: Handles checkout information, order summary validation and order completion.
"""
import re
from decimal import Decimal

from playwright.sync_api import Page, expect

from tests.ui.base.base_page import BasePage
from tests.ui.locators.checkout_locators import CheckoutLocators


class CheckoutPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
    # CHECKOUT INFORMATION
    def enter_first_name(self, first_name):
        self.enter_text(CheckoutLocators.FIRST_NAME, first_name, "First name")
    def enter_last_name(self, last_name):
        self.enter_text(CheckoutLocators.LAST_NAME, last_name, "Last name")
    def enter_postal_code(self, postal_code):
        self.enter_text(CheckoutLocators.POSTAL_CODE, postal_code, "Postal code")
    def click_continue(self):
        self.click(CheckoutLocators.CONTINUE_BUTTON, "Continue button")
    def submit_checkout_information(self, first_name, last_name, postal_code):
        self.enter_first_name(first_name)
        self.enter_last_name(last_name)
        self.enter_postal_code(postal_code)
        self.click_continue()
    def verify_checkout_error(self, expected_error):
        self.assert_visible(CheckoutLocators.ERROR_MESSAGE, "Checkout error message")
        self.assert_text(CheckoutLocators.ERROR_MESSAGE, expected_error, "Checkout error message")
    # ORDER SUMMARY VALIDATION
    def get_checkout_product(self, product_name):
        return self.get_element(CheckoutLocators.PRODUCT_ITEM).filter(has=self.get_element(CheckoutLocators.PRODUCT_NAME).filter(has_text=re.compile(f"^{re.escape(product_name)}$")))
    def verify_checkout_product(self, product_name, expected_price):
        def operation():
            product = self.get_checkout_product(product_name)
            expect(product).to_have_count(1)
            expect(product).to_be_visible()
            expect(product.locator(CheckoutLocators.PRODUCT_PRICE)).to_have_text(expected_price)
            expect(product.locator(CheckoutLocators.PRODUCT_QUANTITY)).to_have_text("1")
        self._execute(f"Validating checkout product: {product_name}", operation)
    def get_amount(self, locator, element_name):
        amount_text = self.get_text(locator, element_name)
        return Decimal(amount_text.split("$")[-1].strip())
    def verify_price_calculation(self, expected_subtotal, expected_tax, expected_total):
        def operation():
            subtotal = self.get_amount(CheckoutLocators.SUBTOTAL, "Order subtotal")
            tax = self.get_amount(CheckoutLocators.TAX, "Order tax")
            total = self.get_amount(CheckoutLocators.TOTAL, "Order total")
            assert subtotal == Decimal(expected_subtotal), f"Expected subtotal: {expected_subtotal}, Actual: {subtotal}"
            assert tax == Decimal(expected_tax), f"Expected tax: {expected_tax}, Actual: {tax}"
            assert total == Decimal(expected_total), f"Expected total: {expected_total}, Actual: {total}"
            assert subtotal + tax == total, "Order total calculation is incorrect"
        self._execute("Validating checkout price calculation", operation)
    def verify_order_summary(self, test_data):
        self.assert_text(CheckoutLocators.PAGE_TITLE, test_data["expected_page_title"], "Checkout overview title")
        self.assert_visible(CheckoutLocators.CART_LIST, "Checkout product list")
        self._execute("Validating checkout product count", lambda: expect(self.get_element(CheckoutLocators.PRODUCT_ITEM)).to_have_count(test_data["expected_product_count"]))
        for product in test_data["expected_products"]:
            self.verify_checkout_product(product["name"], product["price"])
        self.verify_price_calculation(test_data["expected_subtotal"], test_data["expected_tax"], test_data["expected_total"])
    # ORDER COMPLETION
    def complete_order(self):
        self.click(CheckoutLocators.FINISH_BUTTON, "Finish button")
    def verify_order_confirmation(self, test_data):
        self.assert_text(CheckoutLocators.PAGE_TITLE, test_data["expected_page_title"], "Order completion title")
        self.assert_text(CheckoutLocators.CONFIRMATION_HEADER, test_data["expected_confirmation_header"], "Order confirmation header")
        self.assert_text(CheckoutLocators.CONFIRMATION_MESSAGE, test_data["expected_confirmation_message"], "Order confirmation message")
