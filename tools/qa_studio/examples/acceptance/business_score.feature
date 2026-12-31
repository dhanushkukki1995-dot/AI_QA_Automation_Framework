Feature: Score calculation

  # Evidence: Formula: score = correct answers * 4 - incorrect answers * 1
  @positive
  Scenario Outline: Calculate score with correct answers = <correct_answers>, incorrect answers = <incorrect_answers>
    Given the score calculation is available
    When the user calculates the score with correct answers = <correct_answers>, incorrect answers = <incorrect_answers>
    Then the score should be <score>
    And the calculation is (<correct_answers>) * 4 - (<incorrect_answers>) * 1 = <score>

    Examples:
      | correct_answers | incorrect_answers | score |
      | 8               | 2                 | 30    |
      | 6               | 4                 | 20    |
      | 4               | 6                 | 10    |
