
# File: login.feature
# Description: Validates successful and unsuccessful login scenarios.
# Module: Ecommerce - SauceDemo - UI

@ui @ecommerce @saucedemo @login
Feature: Login functionality

  As a SauceDemo user
  I want to log in to the application
  So that I can access the products page

  @smoke @regression @positive
  Scenario Outline: Successful login - <test_case_id>
    Given the user opens the SauceDemo application
    When the user logs in using test case "<test_case_id>"
    Then the user should see the products page

    Examples:
      | test_case_id |
      | TC_LOGIN_001 |

  @regression @negative
  Scenario Outline: Unsuccessful login - <test_case_id>
    Given the user opens the SauceDemo application
    When the user logs in using test case "<test_case_id>"
    Then the user should see the expected login error for "<test_case_id>"

    Examples:
      | test_case_id |
      | TC_LOGIN_002 |
      | TC_LOGIN_003 |
      | TC_LOGIN_004 |
      | TC_LOGIN_005 |
      | TC_LOGIN_006 |
      | TC_LOGIN_007 |
