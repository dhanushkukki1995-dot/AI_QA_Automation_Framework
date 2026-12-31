"""Offline checks for model selection, caching, extraction and shared validation."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from . import __main__ as app
from . import design
from .discounts import discount_variants
from .engine import MODELS, payload
from .review import review_issue
from .rules import extract_rules

CASE = {
    "title": "Confirm appointment",
    "given": "the patient has a reservation",
    "when": "the patient confirms the booking",
    "then": "the booking status is confirmed",
}
SPEC = {
    "requirement": "Confirm an appointment.",
    "categories": ["positive"],
    "count": 1,
}


class PerformanceChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(app, "DB", Path(tmp.name) / "test.sqlite3"))
        self.enterContext(patch.dict(os.environ, QAFORGE_CACHE="1"))
        self.client = TestClient(app.app, base_url=app.URL, headers={"origin": app.URL})

    def test_provider_options(self):
        spec = design.RequestSpec(**SPEC)
        llama, qwen = [payload(model, spec, "positive") for model in MODELS]
        self.assertEqual(llama["prompt"], qwen["prompt"])
        self.assertNotIn("think", llama)
        self.assertFalse(qwen["think"])

    @patch("tools.qa_studio.design.request_cases", return_value=[CASE])
    def test_cache_and_metrics(self, provider):
        result = self.client.post("/generate", json=SPEC).json()
        self.assertEqual(result["metrics"]["attempts"][0]["accepted"], 1)
        data = self.client.post("/generate/live", json=SPEC).text
        self.assertTrue(json.loads(data)["metrics"]["cache_hit"])
        provider.assert_called_once()
        with patch.dict(app.SETTINGS, model="another-model"):
            self.client.post("/generate", json=SPEC)
        self.client.post("/generate", json={**SPEC, "requirement": "Different input"})
        with patch.dict(os.environ, QAFORGE_CACHE="0"):
            self.client.post("/generate", json=SPEC)
        self.assertEqual(provider.call_count, 4)
        with app.connect() as db:
            db.execute("UPDATE runs SET created=datetime('now','-2 days')")
        db.close()
        self.assertIsNone(app.cached(design.RequestSpec(**SPEC)))

    @patch("tools.qa_studio.design.request_cases", return_value=[CASE])
    def test_partial_generation_is_never_cached(self, provider):
        for _ in range(2):
            result = self.client.post("/generate", json={**SPEC, "count": 2}).json()
            self.assertFalse(result["metrics"]["cache_hit"])
            self.assertEqual(result["metrics"]["retries"], 1)
        self.assertEqual(provider.call_count, 4)

    def test_ranges(self):
        rules = extract_rules(
            "Books may be borrowed for 2 to 14 days. Reject expired cards."
        )
        self.assertEqual(rules[0]["range"], ["2", "14 days"])
        self.assertIn("policy", rules[1])
        self.assertEqual(
            extract_rules("A discount is capped at ₹1,000.")[0]["value"], "₹1,000"
        )
        self.assertEqual(
            extract_rules("Use between 09:00 and 17:30.")[0]["range"],
            ["09:00", "17:30"],
        )
        self.assertEqual(extract_rules("Use a blue button."), [])

    def test_gherkin(self):
        for key, value in [
            ("given", "the booking should exist"),
            ("when", "the customer selects <item>"),
            ("then", "the response is displayed"),
        ]:
            self.assertTrue(
                review_issue({**CASE, "type": "positive", key: value}, "", [])
            )

    def test_custom_provider(self):
        spec = design.RequestSpec(**SPEC)
        events = list(design.batches(spec, ["positive"], provider=lambda *_: [CASE]))
        self.assertEqual(len(events[-1]["rows"]), 1)

    @patch(
        "tools.qa_studio.design.request_cases",
        side_effect=AssertionError("Unexpected model call"),
    )
    def test_capped_coupon(self, provider):
        story = (
            "A customer can apply a discount coupon during checkout. The coupon provides a 10% discount on "
            "orders worth ₹1,000 or more, with a maximum discount of ₹500. Expired and invalid coupons must "
            "be rejected. The final payable amount must reflect the applied discount."
        )
        spec = {"requirement": story, "categories": list(design.TYPES), "count": 3}
        result = self.client.post("/generate", json=spec).json()
        self.assertEqual(result["notes"], [])
        self.assertEqual(len(result["rows"]), 12)
        for row, total in zip(
            result["rows"],
            [
                "1,800",
                "2,700",
                "3,600",
                "2,000",
                "2,000",
                "999",
                "900",
                "900.90",
                "4,500",
                "4,499.10",
                "4,501",
                "5,001",
            ],
            strict=True,
        ):
            self.assertTrue(row["then"].endswith("₹" + total))
        self.assertTrue(
            self.client.post("/generate", json=spec).json()["metrics"]["cache_hit"]
        )
        provider.assert_not_called()

    def test_other_coupon_terms(self):
        story = "Reject expired and invalid coupons. Apply a 20% discount on orders of ₹500 or more, capped at ₹300."
        self.assertEqual(
            discount_variants(story, "edge", 2)[1]["then"][-1],
            "the final payable amount should be ₹1,201",
        )
        self.assertEqual(discount_variants(story + " Apply tax first.", "edge", 2), [])
