"""QAForge AI | Verify shared scenario wording and exported Gherkin."""

import json
import unittest
from pathlib import Path

from tools.qa_generator.generator import case_schema, validate_cases
from tools.qa_generator.scenario_prompt import LOGIN, scenario_prompt
from tools.qa_studio.design import validate
from tools.qa_studio.exports import export


class WordingChecks(unittest.TestCase):
    def test_login_sample(self):
        demo = Path(__file__).parent / "examples/login.json"
        cases = validate_cases(json.loads(demo.read_text()), case_schema(1))
        self.assertEqual(cases["positive"][0], LOGIN)
        self.assertIn("remain on the login page", cases["negative"][0]["then"])

    def test_unrelated_feature(self):
        prompt = scenario_prompt("Allow 1 to 10 items", ["boundary"], 1)
        self.assertNotIn("products page", prompt)
        self.assertIn("1 to 10", prompt)

    def test_step_labels(self):
        labelled = {
            k: f"{k.title()} {v}" if k != "title" else v for k, v in LOGIN.items()
        }
        case = validate([dict(labelled, type="positive")])
        feature = export(case, "feature").decode()
        for key in ("given", "when", "then"):
            self.assertIn(f"    {key.title()} {LOGIN[key]}\n", feature)

    def test_custom_outcome(self):
        case = dict(
            LOGIN, type="positive", then="the member should see their account balance"
        )
        self.assertIn("account balance", export(validate([case]), "feature").decode())
