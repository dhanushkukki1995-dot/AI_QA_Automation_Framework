"""QAForge | Regression coverage for deterministic scenario intelligence and batched inference."""

import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from . import __main__ as studio
from .boundary import boundary_issue
from .classification import tags
from .design import TYPES, RequestSpec, generate, validate
from .exports import export
from .presentation_checks import CART, compile_cases
from .rules import extract_rules
from .semantics import duplicate

STRICT = (
    "The temperature must be between -10.5 and 20.5 exclusive. Use 1 decimal place. "
    'Valid values must be accepted. Invalid values must display "Out of range".'
)
FORMULA = (
    "Formula: score = correct answers * 4 - incorrect answers * 1\n"
    "Example: correct answers = 8; incorrect answers = 2\n"
    "Example: correct answers = 6; incorrect answers = 4\n"
    "Example: correct answers = 4; incorrect answers = 6"
)
STORY = "The queue supports batch updates. The maximum batch size is 8."


def row(title, given, when, then, kind="positive"):
    return {"title": title, "given": given, "when": when, "then": then, "type": kind}


def fixtures(kind, n):
    indices = {
        "positive": [2, 3, 4],
        "negative": [10, 11, 12],
        "boundary": [7, 8, 9],
        "edge": [0, 1, 6],
    }[kind]
    rows = []
    for i in indices[:n]:
        rejected = i > 8
        rows.append(
            {
                "title": f"{'Reject' if rejected else 'Process'} batch size {i}",
                "given": ["the queue is ready"],
                "when": [f"the operator submits a batch size of {i}"],
                "then": [
                    f'the operator sees "Batch {i} exceeds the limit"'
                    if rejected
                    else f"the queue contains {i} new entries"
                ],
                "assumption": "",
            }
        )
    return rows


class IntelligenceChecks(unittest.TestCase):
    def test_numeric_and_policy_rules(self):
        rules = extract_rules(
            'If the amount is at least ₹1,000.50, display "Eligible". Reject orders of ₹20 or less.'
        )
        bounds = [r for r in rules if "operator" in r]
        self.assertEqual([r["operator"] for r in bounds], [">=", "<="])
        self.assertEqual(
            [x["value"] for x in bounds[0]["boundary"]],
            ["1000.49", "1000.50", "1000.51"],
        )
        self.assertEqual(
            [x["matches"] for x in bounds[0]["boundary"]], [False, True, True]
        )
        condition = next(r for r in rules if "condition" in r)
        self.assertEqual(condition["condition"], "the amount is at least ₹1,000.50")
        self.assertEqual(condition["messages"], ['"Eligible"'])
        self.assertFalse(
            any(
                "operator" in r
                for r in extract_rules(
                    'Display "Must be between 1 and 10". Start date is 2026-12-31.'
                )
            )
        )

    def test_exclusive_and_time_boundaries(self):
        rule = extract_rules(
            "Temperature is between -10.5 and 20.5 degrees exclusive."
        )[0]
        self.assertEqual(rule["operator"], "exclusive_range")
        actual = {Decimal(p["value"]): p["matches"] for p in rule["boundary"]}
        self.assertFalse(actual[Decimal("-10.5")])
        self.assertFalse(actual[Decimal("20.5")])
        self.assertTrue(actual[Decimal("20.4")])
        time = extract_rules("Book between 09:00 and 17:30 inclusive.")[0]
        self.assertEqual(
            [x["value"] for x in time["boundary"]],
            ["08:59", "09:00", "09:01", "17:29", "17:30", "17:31"],
        )
        self.assertEqual(
            extract_rules("Score must be not more than 50.")[0]["operator"], "<="
        )
        self.assertIn("warning", extract_rules("Use between 23:00 and 02:00.")[0])

    @patch(
        "tools.qa_studio.design.request_cases",
        side_effect=AssertionError("local rules must not call the model"),
    )
    def test_numeric_validation_local(self, model):
        spec = RequestSpec(
            requirement=STRICT, categories=["positive", "negative", "boundary"], count=3
        )
        rows, notes = generate(spec)
        self.assertFalse(notes)
        self.assertEqual(len(rows), 9)
        values = {}
        for r in rows:
            value = Decimal(r["when"].split()[-1])
            self.assertNotIn(value, values)
            values[value] = r
            self.assertEqual(
                '"Out of range"' in r["then"],
                not Decimal("-10.5") < value < Decimal("20.5"),
            )
        self.assertTrue(
            {Decimal(x) for x in ("-10.6", "-10.5", "-10.4", "20.4", "20.5", "20.6")}
            <= set(values)
        )
        text = export(rows, "feature").decode()
        self.assertIn("Scenario Outline:", text)
        self.assertEqual(len(compile_cases(text)), 9)
        model.assert_not_called()

    @patch(
        "tools.qa_studio.design.request_cases",
        side_effect=AssertionError("cart must not call the model"),
    )
    def test_cart_without_example_list(self, model):
        story = CART.rsplit("\n", 1)[0]
        rows, notes = generate(
            RequestSpec(
                requirement=story,
                categories=["positive", "negative", "boundary"],
                count=3,
            )
        )
        self.assertEqual(len(rows), 9, notes)
        values = {int(r["when"].split()[-1]): r["then"] for r in rows}
        self.assertTrue({0, 1, 2, 9, 10, 11} <= set(values))
        self.assertIn("cart should remain unchanged", values[0])
        self.assertIn("quantity of 10", values[10])
        model.assert_not_called()

    @patch(
        "tools.qa_studio.design.request_cases",
        side_effect=AssertionError("formula must not call the model"),
    )
    def test_business_formula(self, model):
        rows, notes = generate(
            RequestSpec(requirement=FORMULA, categories=["positive"], count=3)
        )
        self.assertFalse(notes)
        self.assertEqual(
            [r["then"].splitlines()[0] for r in rows],
            [
                "the score should be 30",
                "the score should be 20",
                "the score should be 10",
            ],
        )
        self.assertTrue(all(tags(r) == ("positive",) for r in rows))
        text = export(rows, "feature").decode()
        self.assertIn("Feature: Score calculation", text)
        self.assertIn("| correct_answers | incorrect_answers | score |", text)
        self.assertEqual(len(compile_cases(text)), 3)
        for fmt in ("json", "csv", "xlsx"):
            self.assertTrue(export(rows, fmt))
        with self.assertRaisesRegex(ValueError, "Incorrect business result"):
            validate(
                [
                    {
                        **rows[0],
                        "then": rows[0]["then"].replace("should be 30", "should be 31"),
                    }
                ]
            )
        with self.assertRaises(ValueError):
            generate(
                RequestSpec(
                    requirement="Formula: score = x / y\nExample: x = 10; y = 0",
                    categories=["positive"],
                    count=1,
                )
            )
        model.assert_not_called()

    def test_semantic_duplicates_keep_values_and_actions(self):
        first = row(
            "Confirm login",
            "the customer is signed in",
            'the customer enters "ABC"',
            "the page should display a confirmation",
        )
        para = row(
            "Confirm sign-in",
            "the customer is logged in",
            'the customer types "ABC"',
            "the page shows a confirmation",
        )
        self.assertTrue(duplicate(first, para))
        self.assertFalse(duplicate(first, {**para, "when": 'the customer types "abc"'}))
        self.assertFalse(
            duplicate(first, {**para, "given": "the customer is logged out"})
        )
        self.assertFalse(
            duplicate(first, {**para, "given": "the administrator is logged in"})
        )
        self.assertFalse(
            duplicate(first, {**para, "then": "the page does not show a confirmation"})
        )
        with self.assertRaisesRegex(ValueError, "Semantically duplicate"):
            validate([first, para])

    def test_outline_with_distinct_titles_and_negative_decimal(self):
        rows = [
            row(
                "Reject low measurement",
                "the form is open",
                "the user enters -1.5",
                "the form shows an error message",
                "negative",
            ),
            row(
                "Reject high measurement",
                "the form is open",
                "the user enters 20.5",
                "the form shows an error message",
                "negative",
            ),
        ]
        text = export(validate(rows), "feature").decode()
        self.assertIn("Scenario Outline: <scenario_title>", text)
        compiled = compile_cases(text)
        self.assertEqual([r["title"] for r in rows], [c["name"] for c in compiled])
        self.assertEqual(
            [r["when"] for r in rows], [c["steps"][1]["text"] for c in compiled]
        )

    def test_boundary_review(self):
        req = "The minimum age is 18 and maximum age is 65."
        base = row(
            "Check age",
            "the registration form is open",
            "the user submits an age of 17",
            "the form displays an error message",
            "boundary",
        )
        self.assertEqual(boundary_issue(base, req), "")
        self.assertTrue(
            boundary_issue({**base, "when": "the user submits an age of 30"}, req)
        )
        self.assertEqual(
            boundary_issue({**base, "when": "the user enters reference ID 30"}, req), ""
        )
        self.assertEqual(tags(base), ("boundary", "negative"))


class BatchedProviderChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(studio, "DB", Path(tmp.name) / "test.sqlite3"))
        self.client = TestClient(
            studio.app, base_url=studio.URL, headers={"origin": studio.URL}
        )

    @patch("tools.qa_studio.engine.OllamaProvider._request")
    def test_one_call_per_six_cases_and_cache(self, request):
        def respond(body):
            targets = {
                k: group["maxItems"]
                for k, group in body["format"]["properties"].items()
            }
            self.assertLessEqual(sum(targets.values()), 6)
            return {
                "done": True,
                "response": json.dumps({k: fixtures(k, n) for k, n in targets.items()}),
            }

        request.side_effect = respond
        spec = {"requirement": STORY, "categories": list(TYPES), "count": 3}
        final = json.loads(
            self.client.post("/generate/live", json=spec).text.splitlines()[-1]
        )
        self.assertEqual(len(final["rows"]), 12, final["notes"])
        self.assertEqual(final["metrics"]["llm_calls"], 2)
        self.assertEqual(final["metrics"]["retries"], 0)
        self.assertEqual(request.call_count, 2)
        cached = self.client.post("/generate", json=spec).json()
        self.assertTrue(cached["metrics"]["cache_hit"])
        self.assertEqual(cached["metrics"]["llm_calls"], 0)
        self.assertEqual(request.call_count, 2)

    @patch("tools.qa_studio.engine.OllamaProvider._request")
    def test_repair_missing_group_only(self, request):
        calls = []

        def respond(body):
            targets = {
                k: group["maxItems"]
                for k, group in body["format"]["properties"].items()
            }
            calls.append(targets)
            cases = {k: fixtures(k, n) for k, n in targets.items()}
            if len(calls) == 1:
                cases["negative"] = []
            return {"done": True, "response": json.dumps(cases)}

        request.side_effect = respond
        result = self.client.post(
            "/generate",
            json={
                "requirement": STORY,
                "categories": ["positive", "negative"],
                "count": 2,
            },
        ).json()
        self.assertEqual(calls, [{"positive": 2, "negative": 2}, {"negative": 2}])
        self.assertEqual(result["metrics"]["llm_calls"], 2)
        self.assertEqual(len(result["rows"]), 4, result["notes"])
        self.assertEqual(result["metrics"]["retries"], 1)
