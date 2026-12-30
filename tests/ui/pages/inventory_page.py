
"""File: inventory_page.py
Module: Ecommerce - SauceDemo - UI
Description: Handles product inventory, product details and sorting operations.
"""
import re
from decimal import Decimal

from playwright.sync_api import Page, expect

from tests.ui.base.base_page import BasePage
from tests.ui.locators.inventory_locators import InventoryLocators


class InventoryPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

    # PRODUCT LIST VALIDATION
    def verify_products(self, expected_title, expected_count):
        self.assert_text(InventoryLocators.PAGE_TITLE, expected_title, "Inventory page title")
        self.assert_visible(InventoryLocators.PRODUCT_LIST, "Product list")
        self._execute("Validating product count", lambda: expect(self.get_element(InventoryLocators.PRODUCT_ITEM)).to_have_count(expected_count))

    # PRODUCT DETAILS OPERATIONS
    def select_product(self, product_name):
        self._execute(f"Selecting product: {product_name}", lambda: self.get_element(InventoryLocators.PRODUCT_NAME).get_by_text(product_name, exact=True).click())

    def verify_product_details(self, expected_name, expected_price):
        self.assert_visible(InventoryLocators.BACK_TO_PRODUCTS, "Back to products button")
        self.assert_text(InventoryLocators.DETAILS_NAME, expected_name, "Product name")
        self.assert_text(InventoryLocators.DETAILS_PRICE, expected_price, "Product price")
        self.assert_visible(InventoryLocators.DETAILS_DESCRIPTION, "Product description")

    # PRODUCT SORTING OPERATIONS
    def sort_products(self, sort_value):
        self.select_by_value(InventoryLocators.SORT_DROPDOWN, sort_value, "Product sorting dropdown")

    def get_product_prices(self):
        def operation():
            prices = self.get_element(InventoryLocators.PRODUCT_PRICE).all_inner_texts()
            return [Decimal(price.replace("$", "").strip()) for price in prices]
        return self._execute("Retrieving product prices", operation)

    def verify_price_sorting(self, expected_order):
        def operation():
            prices = self.get_product_prices()
            assert len(prices) > 1, "Insufficient products to validate sorting"
            assert expected_order in ("ascending", "descending"), f"Invalid sorting order: {expected_order}"
            expected_prices = sorted(prices, reverse=(expected_order == "descending"))
            assert prices == expected_prices, f"Incorrect sorting. Expected: {expected_prices}, Actual: {prices}"
        self._execute(f"Validating {expected_order} price sorting", operation)



    # SHOPPING CART OPERATIONS
    def add_product_to_cart(self, product_name):
        def operation():
            product = self.get_element(InventoryLocators.PRODUCT_ITEM).filter(has=self.get_element(InventoryLocators.PRODUCT_NAME).filter(has_text=re.compile(f"^{re.escape(product_name)}$")))
            product.locator(InventoryLocators.ADD_TO_CART_BUTTON).click()
        self._execute(f"Adding product to cart: {product_name}", operation)

    def add_products_to_cart(self, product_names):
        for product_name in product_names:
            self.add_product_to_cart(product_name)

    def open_cart(self):
        self.click(InventoryLocators.SHOPPING_CART_LINK, "Shopping cart link")

    # LOGOUT OPERATIONS
    def open_menu(self):
        self.click(InventoryLocators.MENU_BUTTON, "Menu button")
    def click_logout(self):
        self.click(InventoryLocators.LOGOUT_LINK, "Logout link")
    def logout(self):
        self.open_menu()
        self.click_logout()
