Feature: Transfers to an existing beneficiary
  Assumption A1 (all scenarios): Assume inclusive limits, no fees or reserved funds, and no debit on rejection.

  @positive
  Scenario Outline: <scenario_title>
    Given the registered customer has an existing beneficiary
    And the customer has an available balance of ₹<opening_balance>
    When the customer selects the existing beneficiary
    And the customer requests a transfer of ₹<amount>
    Then the sender's available balance should be ₹<closing_balance>
    And the transfer should receive a unique transaction reference number

    Examples:
      | opening_balance | amount | closing_balance | scenario_title                                    |
      | 50,000          | 25,000 | 25,000          | Transfer part of the available balance (₹25,000)  |
      | 2               | 2      | 0               | Transfer the entire available balance (₹2)        |
      | 25,002          | 25,001 | 1               | Leave one rupee in the sender's account (₹25,001) |

  @negative
  Scenario: Reject a transfer exceeding the available balance (₹25,000)
    Given the registered customer has an existing beneficiary
    And the customer has an available balance of ₹24,999
    When the customer selects the existing beneficiary
    And the customer requests a transfer of ₹25,000
    Then the transfer should be rejected
    And the sender's available balance should remain ₹24,999

  @negative @boundary
  Scenario Outline: <scenario_title>
    Given the registered customer has an existing beneficiary
    And the customer has an available balance of ₹<opening_balance>
    When the customer selects the existing beneficiary
    And the customer requests a transfer of ₹<amount>
    Then the transfer should be rejected
    And the sender's available balance should remain ₹<opening_balance>

    Examples:
      | opening_balance | amount | scenario_title                               |
      | 50,000          | 0      | Reject an amount below the minimum (₹0)      |
      | 50,002          | 50,001 | Reject an amount above the maximum (₹50,001) |

  @boundary @positive
  Scenario Outline: <scenario_title>
    Given the registered customer has an existing beneficiary
    And the customer has an available balance of ₹<opening_balance>
    When the customer selects the existing beneficiary
    And the customer requests a transfer of ₹<amount>
    Then the sender's available balance should be ₹<closing_balance>
    And the transfer should receive a unique transaction reference number

    Examples:
      | opening_balance | amount | closing_balance | scenario_title                               |
      | 50,000          | 1      | 49,999          | Accept the minimum transfer amount (₹1)      |
      | 50,001          | 50,000 | 1               | Accept the maximum transfer amount (₹50,000) |
      | 50,001          | 49,999 | 2               | Accept one rupee below the maximum (₹49,999) |
