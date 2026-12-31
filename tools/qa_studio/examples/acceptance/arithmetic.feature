Feature: Calculator results and input validation

  @positive
  Scenario: Evaluate 10% of ₹1,200
    Given the calculator is ready
    When the user evaluates 10% of ₹1,200
    Then the result should be 10% of ₹1,200 = 120

  @positive
  Scenario: Evaluate (1200 - 120) * 1.18
    Given the calculator is ready
    When the user evaluates (1200 - 120) * 1.18
    Then the result should be (1200 - 120) * 1.18 = 1274.4

  @positive
  Scenario: Evaluate round(2.675,2)
    Given the calculator is ready
    When the user evaluates round(2.675,2)
    Then the result should be round(2.675,2) = 2.68
