
# File: checkout.feature
# Module: Ecommerce - SauceDemo - UI
# Description: Validate checkout information, order summary and successful order placement.

@ui @ecommerce @saucedemo @checkout @regression
Feature: Checkout functionality
  Background:
    Given the user is logged in to SauceDemo using test case "TC_LOGIN_001"

  @negative
  Scenario: Verify mandatory checkout field validation
    When the user adds checkout products using test case "TC_CHECKOUT_001"
    And the user opens the shopping cart
    And the user proceeds to checkout
    And the user submits checkout information using test case "TC_CHECKOUT_001"
    Then the checkout error should match the expected error for "TC_CHECKOUT_001"

  @positive
  Scenario: Verify checkout order summary and price calculation
    When the user adds checkout products using test case "TC_CHECKOUT_002"
    And the user opens the shopping cart
    And the user proceeds to checkout
    And the user submits checkout information using test case "TC_CHECKOUT_002"
    Then the checkout order summary should match the expected details for "TC_CHECKOUT_002"

  @smoke @positive
  Scenario: Verify successful order placement
    When the user adds checkout products using test case "TC_CHECKOUT_003"
    And the user opens the shopping cart
    And the user proceeds to checkout
    And the user submits checkout information using test case "TC_CHECKOUT_003"
    And the user completes the order
    Then the order confirmation should match the expected details for "TC_CHECKOUT_003"
