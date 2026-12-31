Feature: Coupon eligibility and discounts at checkout
  Assumption A1 (all scenarios): Use whole-rupee order totals with no other adjustments. Display exact discounts to the paise.

  @positive
  Scenario Outline: Apply the 10% discount on an order of ₹<order_total>
    Given the customer's order total is ₹<order_total>
    When the customer applies a valid coupon at checkout
    Then the checkout should show a discount of ₹<discount>
    And the final payable amount should be ₹<payable>

    Examples:
      | order_total | discount | payable |
      | 2,000       | 200      | 1,800   |
      | 3,000       | 300      | 2,700   |
      | 4,000       | 400      | 3,600   |

  @negative
  Scenario: Reject an expired coupon on an order of ₹2,000
    Given the customer's order total is ₹2,000
    When the customer applies an expired coupon at checkout
    Then the checkout should reject the coupon
    And the discount should be ₹0
    And the final payable amount should be ₹2,000

  @negative
  Scenario: Reject an invalid coupon on an order of ₹2,000
    Given the customer's order total is ₹2,000
    When the customer applies an invalid coupon at checkout
    Then the checkout should reject the coupon
    And the discount should be ₹0
    And the final payable amount should be ₹2,000

  @negative @boundary
  Scenario: Reject a coupon below the minimum order value on an order of ₹999
    Given the customer's order total is ₹999
    When the customer applies a valid coupon at checkout
    Then the checkout should reject the coupon
    And the discount should be ₹0
    And the final payable amount should be ₹999

  @boundary @positive
  Scenario Outline: <scenario_title>
    Given the customer's order total is ₹<order_total>
    When the customer applies a valid coupon at checkout
    Then the checkout should show a discount of ₹<discount>
    And the final payable amount should be ₹<payable>

    Examples:
      | order_total | discount | payable | scenario_title                                                      |
      | 1,000       | 100      | 900     | Accept the minimum eligible order on an order of ₹1,000             |
      | 1,001       | 100.10   | 900.90  | Discount an order one rupee above the minimum on an order of ₹1,001 |
      | 5,000       | 500      | 4,500   | Reach the exact discount cap on an order of ₹5,000                  |

  @edge @boundary @positive
  Scenario Outline: <scenario_title>
    Given the customer's order total is ₹<order_total>
    When the customer applies a valid coupon at checkout
    Then the checkout should show a discount of ₹<discount>
    And the final payable amount should be ₹<payable>

    Examples:
      | order_total | discount | payable  | scenario_title                                                        |
      | 4,999       | 499.90   | 4,499.10 | Keep the calculated discount just below the cap on an order of ₹4,999 |
      | 5,001       | 500      | 4,501    | Limit the discount just above the cap threshold on an order of ₹5,001 |

  @edge @boundary @negative
  Scenario: Reject an expired coupon even when the order qualifies for the maximum discount on an order of ₹5,001
    Given the customer's order total is ₹5,001
    When the customer applies an expired coupon at checkout
    Then the checkout should reject the coupon
    And the discount should be ₹0
    And the final payable amount should be ₹5,001
