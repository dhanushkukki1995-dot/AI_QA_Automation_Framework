"""Build 4 | Convert a requirement into positive and negative test cases using local Ollama."""

import json
from urllib.parse import urlsplit

from jsonschema import Draft7Validator

from tests.ai.clients.ollama_client import OllamaClient
from tests.api.clients.base_api_client import BaseAPIClient
from tools.qa_generator.scenario_prompt import clean_step, scenario_prompt

FIELDS = ("title", "given", "when", "then")
CATEGORIES = ("positive", "negative")
CASE = {
    "type": "object",
    "properties": {key: {"type": "string"} for key in FIELDS},
    "required": list(FIELDS),
    "additionalProperties": False,
}


def case_schema(count: int) -> dict:
    """Require the requested number of cases in each category."""
    if not 1 <= count <= 3:
        raise ValueError("Choose 1 to 3 scenarios per category.")
    group = {"type": "array", "items": CASE, "minItems": count, "maxItems": count}
    return {
        "type": "object",
        "properties": {key: group for key in CATEGORIES},
        "required": list(CATEGORIES),
        "additionalProperties": False,
    }


def validate_cases(data: dict, schema: dict) -> dict:
    """Reject incomplete cases, extra Gherkin lines and duplicate scenarios."""
    if not Draft7Validator(schema).is_valid(data):
        raise ValueError(
            "Unexpected case structure or count. Try a clearer requirement."
        )
    titles, scenarios = set(), set()
    for category in CATEGORIES:
        for case in data[category]:
            for key, value in case.items():
                value = clean_step(key, value)
                if (
                    not value.strip()
                    or len(value.splitlines()) != 1
                    or not value.isprintable()
                ):
                    raise ValueError(f"Expected a single non-empty line for {key}.")
                case[key] = " ".join(value.split())
            title = case["title"].casefold()
            steps = tuple(case[key].casefold() for key in FIELDS[1:])
            if title in titles or steps in scenarios:
                raise ValueError(
                    "Duplicate case. Reduce --count or add distinct acceptance criteria."
                )
            titles.add(title)
            scenarios.add(steps)
    return data


class TestCaseGenerator:
    """Use the framework HTTP client with an output schema specific to test design."""

    def __init__(self, client: BaseAPIClient):
        self.client = client

    def generate(self, requirement: str, count: int = 1) -> dict:
        requirement = requirement.strip()
        if not 1 <= len(requirement) <= 4000:
            raise ValueError("Provide a requirement of 1 to 4,000 characters.")
        settings = self.client.settings
        if urlsplit(settings["base_url"]).hostname not in {
            "localhost",
            "127.0.0.1",
            "::1",
        }:
            raise ValueError("Only a local Ollama server is supported.")
        schema = case_schema(count)
        prompt = scenario_prompt(requirement, CATEGORIES, count)
        payload = {
            "model": settings["model"],
            "prompt": prompt,
            "stream": False,
            "format": schema,
            "options": {"temperature": settings["temperature"]},
        }
        response = self.client.post(OllamaClient.GENERATE_ENDPOINT, json=payload)
        if response.status_code != 200:
            raise ValueError(
                f"Ollama returned HTTP {response.status_code}. Check the model with ollama list."
            )
        result = response.json()
        if (
            not isinstance(result, dict)
            or result.get("done") is not True
            or result.get("done_reason") == "length"
        ):
            raise ValueError("Ollama returned an incomplete answer.")
        if not isinstance(result.get("response"), str):
            raise TypeError("Missing response text.")
        return validate_cases(json.loads(result["response"]), schema)
