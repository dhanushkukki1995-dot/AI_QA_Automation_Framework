
"""File: response_evaluator.py
Module: AI Automation
Description: Validates AI response content, format, performance and consistency.
"""
import json


class ResponseEvaluator:
    """Reusable AI response validation methods."""

    # Validate response availability
    @staticmethod
    def validate_response_not_empty(response: str):
        assert isinstance(response, str) and response.strip(), "AI response is empty or invalid"

    # Validate expected content
    @classmethod
    def validate_contains(cls, response: str, expected: str):
        cls.validate_response_not_empty(response)
        assert expected.casefold() in response.casefold(), f"Expected: {expected} | Actual: {response}"

    # Validate JSON response format
    @classmethod
    def validate_json_format(cls, response: str):
        cls.validate_response_not_empty(response)
        try:
            return json.loads(response)
        except ValueError as error:
            raise AssertionError("AI response is not valid JSON") from error

    # Validate response duration
    @classmethod
    def validate_response_time(cls, ai_result: dict, max_seconds: float):
        cls.validate_response_not_empty(ai_result["response"])
        duration = ai_result["total_duration"] / 1_000_000_000
        assert 0 < duration <= max_seconds, f"AI response duration: {duration:.2f}s, expected maximum: {max_seconds}s"

    # Validate response consistency
    @classmethod
    def validate_consistency(cls, ai_results: list[dict], expected: str):
        assert ai_results, "No AI responses available"
        for result in ai_results:
            cls.validate_contains(result["response"], expected)
