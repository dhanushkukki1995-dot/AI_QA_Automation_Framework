Feature: Search queries and matching results
  Assumption A1 (marked scenarios): Confirm that a controlled set of search records is available.

  # Assumption: A1
  @boundary
  Scenario: No matches for "running shoes"
    Given the user is on the search page
    And zero records match "running shoes"
    When the user searches for "running shoes"
    Then no matching records are displayed

  # Assumption: A1
  @boundary
  Scenario: One match for "running shoes"
    Given the user is on the search page
    And exactly one record matches "running shoes"
    When the user searches for "running shoes"
    Then the only matching record is displayed

  # Assumption: A1
  @boundary
  Scenario: Two matches for "running shoes"
    Given the user is on the search page
    And exactly 2 records match "running shoes"
    When the user searches for "running shoes"
    Then both matching records are displayed

  # Assumption: Confirm that search ignores letter case.
  @edge
  Scenario: Different letter case in the search for "running shoes"
    Given the user is on the search page
    And the user has already searched for "running shoes"
    When the user searches for "RUNNING SHOES"
    Then the new results should contain exactly the same items as the original results

  # Assumption: Confirm that search ignores leading spaces.
  @edge
  Scenario: Leading space in the search for "running shoes"
    Given the user is on the search page
    And the user has already searched for "running shoes"
    When the user searches for " running shoes"
    Then the new results should contain exactly the same items as the original results

  # Assumption: Confirm that search ignores trailing spaces.
  @edge
  Scenario: Trailing space in the search for "running shoes"
    Given the user is on the search page
    And the user has already searched for "running shoes"
    When the user searches for "running shoes "
    Then the new results should contain exactly the same items as the original results
