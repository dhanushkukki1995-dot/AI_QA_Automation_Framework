"""Regression checks for AI-only generation using simulated cart examples."""

import unittest
from unittest.mock import patch

from .design import RequestSpec, generate
from .review import review_issue

STORY = "The cart accepts at most 10 units. Reject larger quantities without changing the cart."
CASE = {
    "title": "Reject eleven units",
    "given": "The cart contains two units.",
    "when": "The customer requests 11 units.",
    "then": "The cart should still contain two units.",
    "assumption": "The quantity limit is 10 units.",
}


class ReviewChecks(unittest.TestCase):
    def test_conflicting_limit(self):
        row = dict(CASE, type="boundary", assumption="The quantity limit is 20 units.")
        self.assertIn("stated", review_issue(row, STORY, []))

    def test_duplicate(self):
        row = dict(
            CASE,
            type="boundary",
            title="Another title",
            when=CASE["when"].upper().strip("."),
        )
        self.assertIn("different", review_issue(row, STORY, [CASE]))

    def test_distinct_numbers(self):
        row = dict(CASE, type="boundary", when="The customer requests 12 units.")
        self.assertFalse(review_issue(row, STORY, [CASE]))

    @patch("tools.qa_studio.design.request_cases")
    def test_repair(self, model):
        model.side_effect = [
            [dict(CASE, then="The cart should work correctly.")],
            [CASE],
        ]
        spec = RequestSpec(requirement=STORY, categories=["boundary"], count=1)
        rows, _ = generate(spec)
        self.assertEqual(rows[0]["then"], "the cart should still contain two units")
        self.assertIn("visible field", model.call_args.args[2])

    def test_bad_steps(self):
        for clause in (
            "User",
            "Open the account menu",
            "Press Enter",
            "The customer enters the",
            "The customer should see an error",
            "The customer pays. The merchant confirms",
        ):
            with self.subTest(step=clause):
                self.assertTrue(
                    review_issue(dict(CASE, type="negative", when=clause), STORY, [])
                )

    @patch("tools.qa_studio.design.request_cases")
    def test_declarative_results_without_retry(self, model):
        for result in (
            "the account remains locked",
            "the system displays a warning",
            "matching products are displayed",
            "the balance decreases by 50 rupees",
        ):
            model.reset_mock()
            model.return_value = [
                dict(CASE, given=["The customer", "is signed in"], then=[result])
            ]
            rows, notes = generate(
                RequestSpec(requirement=STORY, categories=["positive"], count=1)
            )
            self.assertFalse(notes)
            self.assertEqual(rows[0]["given"], "the customer is signed in")
            self.assertEqual(rows[0]["then"], result)
            model.assert_called_once()

    @patch("tools.qa_studio.design.request_cases")
    def test_unsupported_does_not_repeat(self, model):
        model.return_value = [dict(CASE, title="")]
        rows, notes = generate(
            RequestSpec(requirement="Open the app", categories=["boundary"], count=1)
        )
        self.assertFalse(rows)
        self.assertIn("0 of 1", notes[0])
        model.assert_called_once()

    def test_incomplete_outcomes(self):
        for outcome in (
            "the search results page",
            "the account",
            "the account should",
            "it works correctly",
            "the transfer is successful",
        ):
            self.assertTrue(
                review_issue(dict(CASE, type="positive", then=outcome), STORY, [])
            )

    @patch("tools.qa_studio.design.request_cases")
    def test_search_variants(self, model):
        for story in (
            "i want user to login to amazon and search for fossil watch.",
            'Search for "active records"',
            "The customer searches for invoices",
        ):
            rows, notes = generate(
                RequestSpec(requirement=story, categories=["boundary", "edge"], count=3)
            )
            self.assertEqual(notes, [])
            self.assertEqual(len(rows), 6)
            self.assertTrue(all(row["assumption"] for row in rows))
            self.assertIn('for " ', rows[4]["when"])
            self.assertNotEqual(rows[4]["when"], rows[5]["when"])
        model.assert_not_called()

    @patch("tools.qa_studio.design.request_cases", return_value=[CASE])
    def test_explicit_rules_stay_with_model(self, model):
        for story in ("Search for shoes under 50", "Search for shoes and sort", STORY):
            rows, _ = generate(
                RequestSpec(requirement=story, categories=["edge"], count=1)
            )
            self.assertEqual(len(rows), 1)
        self.assertEqual(model.call_count, 3)

    @patch("tools.qa_studio.design.request_cases")
    def test_no_repeated_ungrounded_boundary(self, model):
        model.return_value = [
            dict(
                CASE,
                given="the account is active",
                when="the user opens the profile",
                then="the profile is displayed",
                assumption="",
            )
        ]
        rows, notes = generate(
            RequestSpec(requirement="Open a profile", categories=["boundary"], count=1)
        )
        self.assertFalse(rows)
        self.assertIn("limit", notes[0])
        model.assert_called_once()

    @patch("tools.qa_studio.design.request_cases")
    def test_real_limit_can_be_repaired(self, model):
        model.side_effect = [
            [dict(CASE, when="the customer requests more units")],
            [dict(CASE, title="Scenario: Reject eleven units")],
        ]
        rows, _ = generate(
            RequestSpec(requirement=STORY, categories=["boundary"], count=1)
        )
        self.assertEqual(rows[0]["title"], CASE["title"])
        self.assertEqual(model.call_count, 2)

    @patch("tools.qa_studio.design.request_cases")
    def test_transfer_limits_and_balances(self, model):
        story = (
            "A registered customer can transfer money to an existing beneficiary. "
            "The minimum transfer amount is ₹1 and the maximum is ₹50,000 per transaction. "
            "Transactions exceeding the available balance must be rejected. "
            "Successful transfers must update the account balance and generate a unique transaction reference number."
        )
        for low, high in [(1, "50,000"), (10, "1,00,000")]:
            requirement = story.replace("₹1 ", f"₹{low} ").replace("50,000", high)
            rows, notes = generate(
                RequestSpec(
                    requirement=requirement,
                    categories=["positive", "negative", "boundary"],
                    count=3,
                )
            )
            self.assertFalse(notes)
            self.assertEqual(len(rows), 9)
            self.assertIn(f"₹{low - 1}", rows[4]["when"])
            for row in rows:
                if row["type"] == "negative":
                    self.assertIn("remain", row["then"])
                else:
                    self.assertIn("unique transaction reference", row["then"])
        model.assert_not_called()

    def test_wrong_debit(self):
        row = {
            "type": "positive",
            "given": "the customer has ₹10,000 in their account",
            "when": "the customer initiates a transfer of ₹5,000",
            "then": "the account balance is ₹15,000",
        }
        self.assertIn("closing balance", review_issue(row, "", []))
        self.assertFalse(
            review_issue(dict(row, then="the account balance is ₹5,000"), "", [])
        )
