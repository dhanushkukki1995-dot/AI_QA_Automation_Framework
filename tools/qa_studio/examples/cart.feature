Feature: Shopping cart quantity validation

  @positive
  Scenario Outline: Accept a quantity of <quantity>
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of <quantity>
    Then the cart should show a quantity of <quantity> for the product

    Examples:
      | quantity |
      | 2        |
      | 5        |
      | 9        |

  @negative @boundary
  Scenario Outline: Reject a boundary quantity of <quantity>
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of <quantity>
    Then the customer should see "Quantity must be between 1 and 10"
    And the shopping cart should remain unchanged

    Examples:
      | quantity |
      | 0        |
      | 11       |

  @boundary
  Scenario Outline: Accept a boundary quantity of <quantity>
    Given the customer is viewing a product that is not yet in the shopping cart
    When the customer tries to add the product to the cart with a quantity of <quantity>
    Then the cart should show a quantity of <quantity> for the product

    Examples:
      | quantity |
      | 1        |
      | 10       |
