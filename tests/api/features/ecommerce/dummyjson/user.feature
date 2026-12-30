# File: user.feature
# Description: Validates DummyJSON user CRUD operations, search, filtering and associated resources.
# Module: Ecommerce - DummyJSON

@api @ecommerce @dummyjson @regression
Feature: User API Management
  As an API consumer
  I want to manage and retrieve users
  So that user API functionality can be validated

  @smoke @positive
  Scenario Outline: Retrieve user by valid ID
    Given the user API test data "<test_case_id>" is loaded
    When the user retrieves a user by ID
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_001  |

  @positive
  Scenario Outline: Retrieve users with pagination
    Given the user API test data "<test_case_id>" is loaded
    When the user retrieves all users
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_002  |

  @positive
  Scenario Outline: Create a new user
    Given the user API test data "<test_case_id>" is loaded
    When the user creates a new user
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_003  |

  @positive
  Scenario Outline: Update an existing user
    Given the user API test data "<test_case_id>" is loaded
    When the user updates an existing user
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_004  |

  @positive
  Scenario Outline: Partially update an existing user
    Given the user API test data "<test_case_id>" is loaded
    When the user partially updates an existing user
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_005  |

  @positive
  Scenario Outline: Delete an existing user
    Given the user API test data "<test_case_id>" is loaded
    When the user deletes an existing user
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_006  |

  @positive
  Scenario Outline: Search users by keyword
    Given the user API test data "<test_case_id>" is loaded
    When the user searches for users
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_007  |

  @positive
  Scenario Outline: Filter users by field value
    Given the user API test data "<test_case_id>" is loaded
    When the user filters users
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_008  |

  @positive
  Scenario Outline: Retrieve carts associated with a user
    Given the user API test data "<test_case_id>" is loaded
    When the user retrieves user carts
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_009  |

  @positive
  Scenario Outline: Retrieve posts associated with a user
    Given the user API test data "<test_case_id>" is loaded
    When the user retrieves user posts
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_010  |

  @positive
  Scenario Outline: Retrieve todos associated with a user
    Given the user API test data "<test_case_id>" is loaded
    When the user retrieves user todos
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_011  |

  @smoke @negative
  Scenario Outline: Retrieve a nonexistent user
    Given the user API test data "<test_case_id>" is loaded
    When the user retrieves a user by ID
    Then the user API response should match the expected results
    Examples:
      | test_case_id |
      | TC_USER_012  |