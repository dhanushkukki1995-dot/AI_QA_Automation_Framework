
# File: logout.feature
# Module: Ecommerce - SauceDemo - UI
# Description: Validate successful logout from SauceDemo.
@ui @ecommerce @saucedemo @logout @smoke @positive @regression
Feature: Logout functionality
  Background:
    Given the user is logged in to SauceDemo using test case "TC_LOGIN_001"
  Scenario: Verify successful logout
    When the user logs out of SauceDemo
    Then the login page should match the expected details for "TC_LOGOUT_001"
