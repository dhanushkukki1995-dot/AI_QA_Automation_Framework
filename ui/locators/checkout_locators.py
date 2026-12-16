
"""File: checkout_locators.py
Module: Ecommerce - SauceDemo - UI
Description: Centralized XPath locators for checkout functionality.
"""

class CheckoutLocators:
    # COMMON PAGE ELEMENTS
    PAGE_TITLE = "xpath=//*[@data-test='title']"
    # CHECKOUT INFORMATION
    FIRST_NAME = "xpath=//input[@data-test='firstName']"
    LAST_NAME = "xpath=//input[@data-test='lastName']"
    POSTAL_CODE = "xpath=//input[@data-test='postalCode']"
    CONTINUE_BUTTON = "xpath=//input[@data-test='continue']"
    ERROR_MESSAGE = "xpath=//*[@data-test='error']"
    # CHECKOUT ORDER SUMMARY
    CART_LIST = "xpath=//*[@data-test='cart-list']"
    PRODUCT_ITEM = "xpath=//*[@data-test='inventory-item']"
    PRODUCT_NAME = "xpath=//*[@data-test='inventory-item-name']"
    PRODUCT_PRICE = "xpath=.//*[@data-test='inventory-item-price']"
    PRODUCT_QUANTITY = "xpath=.//*[@data-test='item-quantity']"
    SUBTOTAL = "xpath=//*[@data-test='subtotal-label']"
    TAX = "xpath=//*[@data-test='tax-label']"
    TOTAL = "xpath=//*[@data-test='total-label']"
    FINISH_BUTTON = "xpath=//button[@data-test='finish']"
    # ORDER CONFIRMATION
    CONFIRMATION_HEADER = "xpath=//*[@data-test='complete-header']"
    CONFIRMATION_MESSAGE = "xpath=//*[@data-test='complete-text']"
