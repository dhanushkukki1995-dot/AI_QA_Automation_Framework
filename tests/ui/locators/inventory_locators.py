
"""File: inventory_locators.py
Module: Ecommerce - SauceDemo - UI
Description: Centralized XPath locators for inventory functionality.
"""

class InventoryLocators:
    # INVENTORY PAGE
    PAGE_TITLE = "//*[@data-test='title']"
    PRODUCT_LIST = "//*[@data-test='inventory-list']"
    PRODUCT_ITEM = "//*[@data-test='inventory-item']"
    PRODUCT_NAME = "//*[@data-test='inventory-item-name']"
    PRODUCT_PRICE = "//*[@data-test='inventory-item-price']"
    SORT_DROPDOWN = "//select[@data-test='product-sort-container']"

    # PRODUCT DETAILS PAGE
    DETAILS_NAME = "//*[@data-test='inventory-item-name']"
    DETAILS_PRICE = "//*[@data-test='inventory-item-price']"
    DETAILS_DESCRIPTION = "//*[@data-test='inventory-item-desc']"
    BACK_TO_PRODUCTS = "//button[@data-test='back-to-products']"

    # SHOPPING CART OPERATIONS
    ADD_TO_CART_BUTTON = "xpath=.//button[starts-with(@data-test,'add-to-cart-')]"
    SHOPPING_CART_LINK = "//*[@data-test='shopping-cart-link']"

    # LOGOUT LOCATORS
    MENU_BUTTON = "xpath=//button[@id='react-burger-menu-btn']"
    LOGOUT_LINK = "xpath=//a[@id='logout_sidebar_link']"