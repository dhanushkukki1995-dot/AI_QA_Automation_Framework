
"""File: cart_page.py
Module: Ecommerce - SauceDemo - UI
Description: Handles shopping cart operations and product validations.
"""
import re

from playwright.sync_api import Page, expect

from tests.ui.base.base_page import BasePage
from tests.ui.locators.cart_locators import CartLocators


class CartPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

    # PRODUCT IDENTIFICATION
    def get_cart_product(self, product_name):
        return self.get_element(CartLocators.CART_ITEM).filter(has=self.get_element(CartLocators.PRODUCT_NAME).filter(has_text=re.compile(f"^{re.escape(product_name)}$")))

    # CART OPERATIONS
    def remove_product(self, product_name):
        def operation():
            product = self.get_cart_product(product_name)
            product.locator(CartLocators.REMOVE_BUTTON).click()
            expect(product).to_have_count(0)
        self._execute(f"Removing product from cart: {product_name}", operation)

    # CART VALIDATIONS
    def verify_cart_count(self, expected_count):
        def operation():
            expect(self.get_element(CartLocators.CART_ITEM)).to_have_count(expected_count)
            if expected_count == 0:
                expect(self.get_element(CartLocators.CART_BADGE)).to_have_count(0)
            else:
                expect(self.get_element(CartLocators.CART_BADGE)).to_have_text(str(expected_count))
        self._execute("Validating shopping cart count", operation)

    def verify_cart_product(self, product_name, expected_price):
        def operation():
            product = self.get_cart_product(product_name)
            expect(product).to_have_count(1)
            expect(product).to_be_visible()
            expect(product.locator(CartLocators.PRODUCT_PRICE)).to_have_text(expected_price)
            expect(product.locator(CartLocators.PRODUCT_QUANTITY)).to_have_text("1")
        self._execute(f"Validating cart product: {product_name}", operation)

    def verify_cart(self, expected_products, expected_count):
        self.assert_text(CartLocators.PAGE_TITLE, "Your Cart", "Shopping cart page title")
        self.assert_visible(CartLocators.CART_LIST, "Shopping cart list")
        self.verify_cart_count(expected_count)
        for product in expected_products:
            self.verify_cart_product(product["name"], product["price"])

    def proceed_to_checkout(self):
        self.click(CartLocators.CHECKOUT_BUTTON, "Checkout button")
