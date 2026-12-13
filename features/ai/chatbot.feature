
# File: chatbot.feature
# Module: AI Automation
# Description: Validates Ollama AI chatbot responses.

@ai @ollama @regression
Feature: AI Chatbot Validation

  @smoke @positive
  Scenario Outline: Verify AI response accuracy
    Given AI test data "<test_case_id>"
    When the user submits a prompt to the AI chatbot
    Then the AI response should contain the expected answer

    Examples:
      | test_case_id |
      | TC_AI_001    |
      | TC_AI_002    |
      | TC_AI_003    |

  @positive
  Scenario: Verify AI response JSON format
    Given AI test data "TC_AI_004"
    When the user submits a prompt to the AI chatbot
    Then the AI response should be valid JSON

  @positive
  Scenario: Verify AI response performance
    Given AI test data "TC_AI_005"
    When the user submits a prompt to the AI chatbot
    Then the AI response time should be within the expected limit

  @positive
  Scenario: Verify AI response consistency
    Given AI test data "TC_AI_006"
    When the user submits the same prompt multiple times
    Then all AI responses should contain the expected answer
