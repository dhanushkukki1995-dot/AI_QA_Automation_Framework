Feature: Temperature validation

  @positive @boundary
  Scenario Outline: Accept boundary temperature of <temperature>
    Given the user is entering the temperature value
    When the user submits the temperature value of <temperature>
    Then the temperature value of <temperature> is accepted

    Examples:
      | temperature |
      | -10.4       |
      | 20.4        |

  @positive
  Scenario: Accept temperature of 5.0
    Given the user is entering the temperature value
    When the user submits the temperature value of 5.0
    Then the temperature value of 5.0 is accepted

  @negative @boundary
  Scenario: Reject boundary temperature of 20.6
    Given the user is entering the temperature value
    When the user submits the temperature value of 20.6
    Then the user sees "Out of range"

  @negative
  Scenario Outline: Reject temperature of <temperature>
    Given the user is entering the temperature value
    When the user submits the temperature value of <temperature>
    Then the user sees "Out of range"

    Examples:
      | temperature |
      | -10.9       |
      | -10.8       |

  @boundary @negative
  Scenario Outline: Reject boundary temperature of <temperature>
    Given the user is entering the temperature value
    When the user submits the temperature value of <temperature>
    Then the user sees "Out of range"

    Examples:
      | temperature |
      | -10.5       |
      | 20.5        |
      | -10.6       |
