Feature: Shopping cart quantity validation

  @positive @boundary
  Scenario Outline: Accept boundary quantity of <quantity>
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of <quantity>
    Then the cart should show a quantity of <quantity> for the product

    Examples:
      | quantity |
      | 2        |
      | 9        |

  @positive
  Scenario: Accept quantity of 5
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of 5
    Then the cart should show a quantity of 5 for the product

  @negative @boundary
  Scenario: Reject boundary quantity of 11
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of 11
    Then the customer should see "Quantity must be between 1 and 10"
    And the shopping cart should remain unchanged

  @negative
  Scenario Outline: Reject quantity of <quantity>
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of <quantity>
    Then the customer should see "Quantity must be between 1 and 10"
    And the shopping cart should remain unchanged

    Examples:
      | quantity |
      | -3       |
      | -2       |

  @boundary
  Scenario Outline: Accept boundary quantity of <quantity>
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of <quantity>
    Then the cart should show a quantity of <quantity> for the product

    Examples:
      | quantity |
      | 1        |
      | 10       |

  @boundary @negative
  Scenario: Reject boundary quantity of 0
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of 0
    Then the customer should see "Quantity must be between 1 and 10"
    And the shopping cart should remain unchanged
