
"""File: test_chatbot_steps.py
Module: AI Automation
Description: BDD step definitions for AI chatbot validation.
"""
from pytest_bdd import given, parsers, scenarios, then, when

from core.utilities.test_data_manager import TestDataManager
from tests.ai.clients.ollama_client import OllamaClient
from tests.ai.evaluators.response_evaluator import ResponseEvaluator

scenarios("ai/features/chatbot.feature")
TEST_DATA_FILE = "ai/chatbot_data.json"

# Load external test data
@given(parsers.parse('AI test data "{test_case_id}"'), target_fixture="test_data")
def load_test_data(test_case_id: str): return TestDataManager.get_test_case(TEST_DATA_FILE, test_case_id)

# Submit AI prompts
@when("the user submits a prompt to the AI chatbot", target_fixture="ai_result")
def submit_prompt(ollama_client: OllamaClient, test_data: dict): return ollama_client.generate_response(test_data["prompt"])

@when("the user submits the same prompt multiple times", target_fixture="ai_results")
def submit_multiple_prompts(ollama_client: OllamaClient, test_data: dict): return ollama_client.generate_multiple_responses(test_data["prompt"], test_data["iterations"])

# Validate AI responses
@then("the AI response should contain the expected answer")
def validate_answer(ai_result: dict, test_data: dict): ResponseEvaluator.validate_contains(ai_result["response"], test_data["expected"])

@then("the AI response should be valid JSON")
def validate_json(ai_result: dict): ResponseEvaluator.validate_json_format(ai_result["response"])

@then("the AI response time should be within the expected limit")
def validate_performance(ai_result: dict, test_data: dict): ResponseEvaluator.validate_response_time(ai_result, test_data["max_seconds"])

@then("all AI responses should contain the expected answer")
def validate_consistency(ai_results: list, test_data: dict): ResponseEvaluator.validate_consistency(ai_results, test_data["expected"])
