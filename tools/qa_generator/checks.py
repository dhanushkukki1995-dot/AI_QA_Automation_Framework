"""Build 4 | Offline checks for generation, validation and draft export."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from gherkin.parser import Parser

from .__main__ import EXAMPLES, save_draft
from .generator import TestCaseGenerator, case_schema, validate_cases


class GeneratorChecks(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads((EXAMPLES / "login.json").read_text())
        self.client = Mock(
            settings={
                "base_url": "http://localhost:11434",
                "model": "demo",
                "temperature": 0,
            }
        )
        self.response = self.client.post.return_value
        self.response.status_code = 200
        self.response.json.return_value = {
            "done": True,
            "response": json.dumps(self.cases),
        }
        self.generator = TestCaseGenerator(self.client)

    def test_request(self):
        self.assertEqual(self.generator.generate("Login"), self.cases)
        self.assertEqual(self.client.post.call_args.args, ("/api/generate",))
        self.assertEqual(
            self.client.post.call_args.kwargs["json"]["format"], case_schema(1)
        )

    def test_blank_input(self):
        with self.assertRaises(ValueError):
            self.generator.generate(" ")
        self.client.post.assert_not_called()

    def test_remote_url(self):
        self.client.settings["base_url"] = "https://example.com"
        with self.assertRaises(ValueError):
            self.generator.generate("Login")
        self.client.post.assert_not_called()

    def test_invalid_responses(self):
        for result in (
            {},
            {"done": True, "response": "invalid"},
            {"done": False, "response": "{}"},
        ):
            self.response.json.return_value = result
            with self.assertRaises(ValueError):
                self.generator.generate("Login")

    def test_missing_model(self):
        self.response.status_code = 404
        with self.assertRaisesRegex(ValueError, "404"):
            self.generator.generate("Login")

    def test_wrong_count(self):
        with self.assertRaises(ValueError):
            validate_cases(self.cases, case_schema(2))

    def test_duplicate_steps(self):
        self.cases["negative"][0] = dict(
            self.cases["positive"][0], title="Another title"
        )
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate_cases(self.cases, case_schema(1))

    def test_extra_step(self):
        self.cases["positive"][0]["then"] = "success\nGiven a new step"
        with self.assertRaises(ValueError):
            validate_cases(self.cases, case_schema(1))

    def test_export(self):
        with TemporaryDirectory() as folder:
            first = save_draft(Path(folder), self.cases, "sample", "Login")
            second = save_draft(Path(folder), self.cases, "sample", "Login")
            self.assertNotEqual(first, second)
            feature = Parser().parse((first / "draft.feature").read_text())["feature"]
            self.assertEqual(len(feature["children"]), 2)
            self.assertEqual(
                json.loads((first / "cases.json").read_text())["cases"], self.cases
            )
