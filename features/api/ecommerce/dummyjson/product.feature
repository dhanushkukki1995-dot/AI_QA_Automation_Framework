@api @ecommerce @dummyjson @regression
Feature: Product API Management

  As an API consumer
  I want to manage and retrieve products
  So that product API functionality can be validated

  @smoke @positive
  Scenario Outline: Retrieve product by valid ID
    Given the product API test data "<test_case_id>" is loaded
    When the user retrieves a product by ID
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_001 |

  @positive
  Scenario Outline: Retrieve products with pagination
    Given the product API test data "<test_case_id>" is loaded
    When the user retrieves all products
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_002 |

  @positive
  Scenario Outline: Search products by keyword
    Given the product API test data "<test_case_id>" is loaded
    When the user searches for products
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_003 |

  @positive
  Scenario Outline: Create a new product
    Given the product API test data "<test_case_id>" is loaded
    When the user creates a product
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_004 |

  @positive
  Scenario Outline: Update an existing product
    Given the product API test data "<test_case_id>" is loaded
    When the user updates a product
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_005 |

  @positive
  Scenario Outline: Partially update an existing product
    Given the product API test data "<test_case_id>" is loaded
    When the user partially updates a product
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_006 |

  @positive
  Scenario Outline: Delete an existing product
    Given the product API test data "<test_case_id>" is loaded
    When the user deletes a product
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_007 |

  @positive
  Scenario Outline: Retrieve product categories
    Given the product API test data "<test_case_id>" is loaded
    When the user retrieves product categories
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_008 |

  @positive
  Scenario Outline: Retrieve product category list
    Given the product API test data "<test_case_id>" is loaded
    When the user retrieves the product category list
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_009 |

  @positive
  Scenario Outline: Retrieve products by category
    Given the product API test data "<test_case_id>" is loaded
    When the user retrieves products by category
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_010 |

  @smoke @negative
  Scenario Outline: Retrieve a nonexistent product
    Given the product API test data "<test_case_id>" is loaded
    When the user retrieves a product by ID
    Then the product API response should match the expected results

    Examples:
      | test_case_id   |
      | TC_PRODUCT_011 |