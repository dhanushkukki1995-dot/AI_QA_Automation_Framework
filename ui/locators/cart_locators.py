
"""File: cart_locators.py
Module: Ecommerce - SauceDemo - UI
Description: Centralized XPath locators for shopping cart functionality.
"""

class CartLocators:
    PAGE_TITLE = "xpath=//*[@data-test='title']"
    CART_LIST = "xpath=//*[@data-test='cart-list']"
    CART_ITEM = "xpath=//*[@data-test='inventory-item']"
    PRODUCT_NAME = "xpath=//*[@data-test='inventory-item-name']"
    PRODUCT_PRICE = "xpath=.//*[@data-test='inventory-item-price']"
    PRODUCT_QUANTITY = "xpath=.//*[@data-test='item-quantity']"
    REMOVE_BUTTON = "xpath=.//button[starts-with(@data-test,'remove-')]"
    CART_BADGE = "xpath=//*[@data-test='shopping-cart-badge']"
    CHECKOUT_BUTTON = "xpath=//button[@data-test='checkout']"
