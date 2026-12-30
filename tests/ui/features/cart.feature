
# File: cart.feature
# Module: Ecommerce - SauceDemo - UI
# Description: Validates adding and removing products from the shopping cart.

@ui @ecommerce @saucedemo @cart @regression
Feature: Shopping cart functionality

  Background:
    Given the user is logged in to SauceDemo using test case "TC_LOGIN_001"

  @smoke @positive
  Scenario: Verify adding a single product to the cart
    When the user adds products to the cart using test case "TC_CART_001"
    And the user opens the shopping cart
    Then the shopping cart should contain the expected products for "TC_CART_001"

  @positive
  Scenario: Verify adding multiple products to the cart
    When the user adds products to the cart using test case "TC_CART_002"
    And the user opens the shopping cart
    Then the shopping cart should contain the expected products for "TC_CART_002"

  @positive
  Scenario: Verify removing a product from the cart
    When the user adds products to the cart using test case "TC_CART_003"
    And the user opens the shopping cart
    And the user removes a product using test case "TC_CART_003"
    Then the shopping cart should contain the expected products for "TC_CART_003"
