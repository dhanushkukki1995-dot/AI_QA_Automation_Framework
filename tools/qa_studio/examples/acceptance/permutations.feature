Feature: Permutations and combinations
  Assumption A1 (marked scenarios): Additional selection size for the same population, without replacement.
  Assumption A2 (marked scenarios): Use distinct items without replacement. Reject negative counts and selections larger than the population.

  @positive
  Scenario: Evaluate perm(6,2)
    Given the calculator is ready
    When the user evaluates perm(6,2)
    Then the result should be perm(6,2) = 30

  # Assumption: A1
  @positive
  Scenario Outline: Evaluate perm(6,<when_1>)
    Given the calculator is ready
    When the user evaluates perm(6,<when_1>)
    Then the result should be perm(6,<when_1>) = <then_2>

    Examples:
      | when_1 | then_2 |
      | 3      | 120    |
      | 4      | 360    |

  # Assumption: A2
  @negative
  Scenario Outline: Check perm(6,<when_1>)
    Given the calculator is ready
    When the user evaluates perm(6,<when_1>)
    Then the calculator should report an invalid selection size

    Examples:
      | when_1 |
      | 7      |
      | -1     |

  # Assumption: A2
  @negative
  Scenario: Check perm(-1,1)
    Given the calculator is ready
    When the user evaluates perm(-1,1)
    Then the calculator should report an invalid population size

  # Assumption: A2
  @boundary
  Scenario Outline: Check perm(6,<when_1>)
    Given the calculator is ready
    When the user evaluates perm(6,<when_1>)
    Then the result should be perm(6,<when_1>) = <then_2>

    Examples:
      | when_1 | then_2 |
      | 0      | 1      |
      | 1      | 6      |
      | 6      | 720    |

  # Assumption: A2
  @edge
  Scenario Outline: Check perm(<when_1>,<when_2>)
    Given the calculator is ready
    When the user evaluates perm(<when_1>,<when_2>)
    Then the result should be perm(<when_1>,<when_2>) = <then_3>

    Examples:
      | when_1 | when_2 | then_3 |
      | 0      | 0      | 1      |
      | 1      | 1      | 1      |
      | 6      | 5      | 720    |
