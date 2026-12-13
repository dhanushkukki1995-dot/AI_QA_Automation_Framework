# File: auth.feature
# Description: Validates user authentication, token refresh and unauthorized access.
# Module: Ecommerce - DummyJSON

@api @ecommerce @dummyjson @regression
Feature: Authentication API Management
  As an API consumer
  I want to authenticate and manage access tokens
  So that secured API functionality can be validated

  @smoke @positive
  Scenario Outline: Login with valid credentials
    Given the authentication API test data "<test_case_id>" is loaded
    When the user logs in with valid credentials
    Then the authentication API response should match the expected results
    Examples:
      | test_case_id |
      | TC_AUTH_001  |

  @positive
  Scenario Outline: Retrieve authenticated user details
    Given the authentication API test data "<test_case_id>" is loaded
    When the user retrieves authenticated user details
    Then the authentication API response should match the expected results
    Examples:
      | test_case_id |
      | TC_AUTH_002  |

  @positive
  Scenario Outline: Refresh authentication tokens
    Given the authentication API test data "<test_case_id>" is loaded
    When the user refreshes authentication tokens
    Then the authentication API response should match the expected results
    Examples:
      | test_case_id |
      | TC_AUTH_003  |

  @smoke @negative
  Scenario Outline: Retrieve user details without authentication
    Given the authentication API test data "<test_case_id>" is loaded
    When the user accesses secured API without authentication
    Then the authentication API response should match the expected results
    Examples:
      | test_case_id |
      | TC_AUTH_004  |

  @negative
  Scenario Outline: Login with invalid credentials
    Given the authentication API test data "<test_case_id>" is loaded
    When the user logs in with invalid credentials
    Then the authentication API response should match the expected results
    Examples:
      | test_case_id |
      | TC_AUTH_005  |