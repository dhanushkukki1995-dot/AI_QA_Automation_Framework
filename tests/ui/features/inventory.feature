
# File: inventory.feature
# Module: Ecommerce - SauceDemo - UI
# Description: Validates product listing, product details and sorting.

@ui @ecommerce @saucedemo @inventory @regression
Feature: Product inventory functionality

  Background:
    Given the user is logged in to SauceDemo using test case "TC_LOGIN_001"

  @smoke @positive
  Scenario: Verify products are displayed
    Then the user should see the expected products for "TC_PRODUCT_001"

  @positive
  Scenario: Verify selected product details
    When the user selects a product using test case "TC_PRODUCT_002"
    Then the user should see the expected product details for "TC_PRODUCT_002"

  @positive
  Scenario: Verify products are sorted by price
    When the user sorts products using test case "TC_PRODUCT_003"
    Then the products should be sorted as expected for "TC_PRODUCT_003"
