"""Check values independently of Ollama and the browser."""

import math
import unittest
from unittest.mock import patch

from gherkin.parser import Parser

from .arithmetic import calculate, display
from .design import TYPES, RequestSpec, generate, validate
from .exports import export


class ArithmeticChecks(unittest.TestCase):
    def test_examples(self):
        for source, expected in [
            ("0.1 + 0.2", "0.3"),
            ("10% of ₹1,200", "120"),
            ("₹1,00,000 - ₹50,000", "50000"),
            ("200*(1+18%)", "236"),
            ("round(2.675,2)", "2.68"),
            ("round(-1.5,0)", "-2"),
            ("(8 + 2) × 3 ÷ 4", "7.5"),
            ("2^3^2", "512"),
            ("-2^2", "-4"),
            ("2^-3", "0.125"),
            ("1/3", "1/3"),
            ("sqrt(81)", "9"),
            ("avg(2,3,4)", "3"),
            ("mod(7,3)", "1"),
            ("5P3", "60"),
            ("5C3", "10"),
            ("0!", "1"),
            ("5!", "120"),
            ("min(100, 20% * 600)", "100"),
            ("sum(1,2,3)", "6"),
            ("abs(-3)", "3"),
            ("max(4,5)", "5"),
        ]:
            with self.subTest(source=source):
                self.assertEqual(display(calculate(source)), expected)

    def test_selection_counts(self):
        for n in range(26):
            for r in range(n + 1):
                self.assertEqual(
                    calculate(f"perm({n},{r})"),
                    math.factorial(n) // math.factorial(n - r),
                )
                self.assertEqual(calculate(f"comb({n},{r})"), math.comb(n, r))

    def test_invalid(self):
        for expr in [
            "5/0",
            "0^0",
            "comb(2,3)",
            "perm(5,-1)",
            "fact(-1)",
            "2^1000000",
            "sqrt(2)",
            "sqrt(-1)",
            "1 +",
            "x.y()",
            "₹5 + $1",
            "(1+2",
            "12 34",
            "(-3)!",
            "1e999",
        ]:
            with self.subTest(expr=expr), self.assertRaises(ValueError):
                calculate(expr)

    def test_equations(self):
        row = {
            "type": "positive",
            "title": "Check price",
            "given": "the order exists",
            "when": "the customer checks out",
            "then": "the final amount is ₹1,200 - ₹120 = ₹1,080",
        }
        validate([row])
        with self.assertRaisesRegex(ValueError, "1080"):
            validate([{**row, "then": "the final amount is ₹1,200 - ₹120 = ₹1,100"}])

    @patch(
        "tools.qa_studio.design.request_cases",
        side_effect=AssertionError("Model called"),
    )
    def test_fast_path(self, model):
        spec = RequestSpec(
            requirement="5P3\n5C3\n10% of ₹1,200", categories=["positive"], count=3
        )
        rows, notes = generate(spec)
        self.assertFalse(notes)
        self.assertEqual(
            len(
                Parser().parse(export(rows, "feature").decode())["feature"]["children"]
            ),
            3,
        )
        for expr in (
            "Calculate permutations of 6 items taken 2 at a time",
            "Calculate combinations of 6 items taken 2 at a time",
        ):
            rows, notes = generate(
                RequestSpec(requirement=expr, categories=list(TYPES), count=3)
            )
            self.assertEqual(len(rows), 12)
        with self.assertRaises(ValueError):
            generate(RequestSpec(requirement="5/0", categories=["positive"], count=1))
        model.assert_not_called()
