"""Offline acceptance tests for scenario grouping, coverage and display."""

import csv
import io
import json
import unittest

from gherkin.parser import Parser
from gherkin.pickles.compiler import Compiler
from openpyxl import load_workbook

from .design import TYPES, RequestSpec, generate
from .exports import export
from .feature_writer import presentation

COUPON = (
    "A customer can apply a discount coupon during checkout. The coupon provides a 10% discount on "
    "orders worth ₹1,000 or more, with a maximum discount of ₹500. Expired and invalid coupons must "
    "be rejected. The final payable amount must reflect the applied discount."
)
BANK = (
    "A registered customer can transfer money to an existing beneficiary. The minimum transfer amount is ₹1 "
    "and the maximum is ₹50,000 per transaction. Transactions exceeding the available balance must be rejected. "
    "Successful transfers must update the account balance and generate a unique transaction reference number."
)


def examples(story, kinds):
    rows, notes = generate(
        RequestSpec(requirement=story, categories=list(kinds), count=3)
    )
    if notes:
        raise AssertionError(notes)
    return rows


def compile_cases(text):
    doc = Parser().parse(text)
    doc["uri"] = "cases.feature"
    return Compiler().compile(doc)


def booking(slot):
    return {
        "type": "positive",
        "title": f"Book a visit at {slot}:00",
        "given": f"the patient has selected the {slot}:00 appointment",
        "when": "the patient confirms the booking",
        "then": f"the patient should see a confirmation for {slot}:00",
    }


class PresentationChecks(unittest.TestCase):
    def check_roundtrip(self, rows):
        text = export(rows, "feature").decode()
        cases = compile_cases(text)
        self.assertEqual([c["name"] for c in cases], [r["title"] for r in rows])
        for case, row in zip(cases, rows, strict=True):
            expected = []
            for key in ("given", "when", "then"):
                first, *rest = row[key].splitlines()
                expected.extend([first, *(s.split(" ", 1)[1] for s in rest)])
            self.assertEqual([step["text"] for step in case["steps"]], expected)
            self.assertEqual(case["tags"][0]["name"], "@" + row["type"])
        return text

    def test_checkout(self):
        rows = examples(COUPON, TYPES)
        text = self.check_roundtrip(rows)
        self.assertIn("Feature: Coupon eligibility", text)
        self.assertEqual(text.count(rows[0]["assumption"]), 1)
        self.assertIn("Scenario Outline: Apply the 10%", text)
        self.assertIn("| order_total | discount | payable |", text)
        self.assertEqual(
            sum(
                {"@edge", "@boundary"} <= {t["name"] for t in case["tags"]}
                for case in compile_cases(text)
            ),
            3,
        )
        self.assertIn("@negative @boundary", text)
        self.assertEqual(len(compile_cases(text)), 12)

    def test_selections_and_edits(self):
        rows = examples(COUPON, TYPES)
        self.assertNotIn("Outline:", self.check_roundtrip(rows[1:2]))
        self.assertIn("Outline:", self.check_roundtrip([rows[0], rows[2]]))
        rows[1]["when"] = "the customer scans the coupon"
        self.assertNotIn("Outline:", self.check_roundtrip(rows[:3]))

    def test_shared_subset(self):
        rows = [booking("09"), booking("10"), booking("11")]
        rows[0]["assumption"] = rows[1]["assumption"] = "The clinic is open."
        rows[2]["assumption"] = "A separate slot is available."
        text = self.check_roundtrip(rows)
        self.assertEqual(text.count("The clinic is open."), 1)
        self.assertIn("marked scenarios", text)
        self.assertIn("A separate slot is available.", text)
        self.assertIn("Feature: Appointment booking", text)

    def test_export_compatibility(self):
        rows = examples(COUPON, TYPES)
        self.assertEqual(json.loads(export(rows, "json")), rows)
        self.assertEqual(
            len(list(csv.reader(io.StringIO(export(rows, "csv").decode("utf-8-sig"))))),
            13,
        )
        book = load_workbook(io.BytesIO(export(rows, "xlsx")))
        self.assertEqual(book.active.max_row, 13)
        self.assertEqual(book["Shared assumptions"]["C2"].value, rows[0]["assumption"])
        self.assertEqual(book["Shared assumptions"].max_row, 2)
        self.assertEqual(book.properties.title, presentation(rows)["name"])
        self.assertIn("boundary", book.active["G11"].value)

    def test_local_flows(self):
        for story, kinds in [
            (BANK, ["positive", "negative", "boundary"]),
            ("Search for running shoes", ["boundary", "edge"]),
            ("6P2", TYPES),
        ]:
            with self.subTest(story=story):
                self.check_roundtrip(examples(story, kinds))

    def test_escaped_data(self):
        rows = [booking("09"), booking("10")]
        for row in rows:
            row["when"] = (
                'the patient chooses "A | B"\nBut the patient declines reminders'
            )
        text = self.check_roundtrip(rows)
        self.assertNotIn("Outline:", text)
        self.assertIn("But the patient", text)

    def test_api_and_password(self):
        for field, subject in [
            ("password", "the customer"),
            ("shipment", "the courier"),
            ("API request", "the client"),
        ]:
            rows = [
                {
                    "title": f"Check {field} {i}",
                    "type": "positive",
                    "given": f"{subject} is ready",
                    "when": f'{subject} selects "{field} {i}"',
                    "then": f"the record should show ID {i}",
                }
                for i in (1, 2, 3)
            ]
            text = self.check_roundtrip(rows)
            self.assertIn("Scenario Outline:", text)


CART = """A customer can add a product to the shopping cart.
The minimum allowed quantity is 1 and the maximum allowed quantity is 10.
Valid quantities must be added successfully.
Invalid quantities must display "Quantity must be between 1 and 10".
The shopping cart must remain unchanged when an invalid quantity is entered.
Test with quantities 0, 1, 2, 5, 9, 10 and 11."""


class CartChecks(unittest.TestCase):
    def test_quantity_examples(self):
        rows, notes = generate(
            RequestSpec(requirement=CART, categories=list(TYPES), count=3)
        )
        self.assertEqual(len(rows), 7, notes)
        text = export(rows, "feature").decode()
        self.assertEqual(text.count("Scenario Outline:"), 3, text)
        self.assertEqual(text.count("Examples:"), 3)
        self.assertIn("Shopping cart quantity validation", text)
        self.assertIn("<quantity>", text)
        cases = compile_cases(text)
        self.assertEqual(len(cases), 7)
        self.assertEqual(
            {int(c["steps"][1]["text"].split()[-1]) for c in cases},
            {0, 1, 2, 5, 9, 10, 11},
        )
        for case in cases:
            n = int(case["steps"][1]["text"].split()[-1])
            if n in (0, 11):
                self.assertIn(
                    "Quantity must be between 1 and 10", case["steps"][2]["text"]
                )
                self.assertIn("unchanged", case["steps"][3]["text"])
            else:
                self.assertIn(f"quantity of {n} for", case["steps"][2]["text"])

    def test_target_and_other_range(self):
        story = CART.replace("10", "20").replace("11.", "21.")
        rows, notes = generate(
            RequestSpec(requirement=story, categories=["negative"], count=2)
        )
        self.assertEqual(len(rows), 2)
        self.assertIn("1, 2, 5, 9, 20", notes[0])
        self.assertIn("21", rows[1]["when"])
