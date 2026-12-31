"""Exercise the same generation path for six business domains and all four exports."""

import csv
import io
import json
import unittest
from unittest.mock import patch

from gherkin.parser import Parser
from openpyxl import load_workbook

from .design import RequestSpec, generate, validate
from .exports import export
from .flow import schema

EXAMPLES = [
    (
        "A customer signs in and searches for a watch",
        "the customer has an active account",
        ["the customer signs in", "the customer searches for a watch"],
        "the results should include a watch",
    ),
    (
        "Transfer funds",
        "the balance is 500 rupees",
        ["the customer transfers 100 rupees"],
        "the balance should be 400 rupees",
    ),
    (
        "Book a visit",
        "a 10 AM appointment is available",
        ["the patient books the 10 AM appointment"],
        "the patient should see a booking for 10 AM",
    ),
    (
        "Track a shipment",
        "the courier has dispatched parcel P1",
        ["the recipient tracks parcel P1"],
        "the tracking page should show P1 as dispatched",
    ),
    (
        "Course enrollment",
        "the course has a vacancy",
        ["the learner enrols in the course"],
        "the course should appear in the learner's timetable",
    ),
    (
        "Retrieve a user",
        "user 7 exists",
        ["the client requests user 7"],
        "the response should contain user ID 7",
    ),
]


def draft(example):
    title, given, actions, outcome = example
    return {
        "title": title,
        "given": [given],
        "when": actions,
        "then": [outcome],
        "assumption": "",
    }


class FlowChecks(unittest.TestCase):
    @patch("tools.qa_studio.design.request_cases")
    def test_domain_round_trips(self, model):
        for example in EXAMPLES:
            model.return_value = [draft(example)]
            rows, notes = generate(
                RequestSpec(requirement=example[0], categories=["positive"], count=1)
            )
            self.assertFalse(notes)
            feature = export(rows, "feature").decode()
            steps = Parser().parse(feature)["feature"]["children"][0]["scenario"][
                "steps"
            ]
            self.assertEqual(
                [s["text"] for s in steps], [example[1], *example[2], example[3]]
            )
            self.assertEqual(json.loads(export(rows, "json")), rows)
            self.assertEqual(
                list(csv.reader(io.StringIO(export(rows, "csv").decode("utf-8-sig"))))[
                    1
                ][1],
                example[0],
            )
            self.assertEqual(
                load_workbook(io.BytesIO(export(rows, "xlsx")))
                .active["D2"]
                .value.splitlines()[0],
                "When " + example[2][0],
            )
        self.assertEqual(model.call_count, 6)

    @patch("tools.qa_studio.design.request_cases")
    def test_instructions_are_repaired(self, model):
        valid = draft(EXAMPLES[0])
        model.side_effect = [
            [dict(valid, when=["Enter the email", "Open the account menu"])],
            [valid],
        ]
        rows, _ = generate(
            RequestSpec(requirement=valid["title"], categories=["positive"], count=1)
        )
        self.assertEqual(model.call_count, 2)
        self.assertIn("And the customer searches", rows[0]["when"])

    @patch("tools.qa_studio.design.request_cases")
    def test_retry_missing_only(self, model):
        model.side_effect = [
            [draft(EXAMPLES[0])] * 3,
            [draft(EXAMPLES[1]), draft(EXAMPLES[2])],
        ]
        rows, _ = generate(
            RequestSpec(requirement="Combined flow", categories=["positive"], count=3)
        )
        self.assertEqual([call.args[0].count for call in model.call_args_list], [3, 2])
        self.assertEqual(len(rows), 3)

    @patch("tools.qa_studio.design.request_cases", return_value=[])
    def test_shortfall(self, model):
        rows, notes = generate(
            RequestSpec(requirement="Track orders", categories=["edge"], count=3)
        )
        self.assertFalse(rows)
        self.assertEqual(model.call_count, 2)
        self.assertIn("0 of 3", notes[0])

    def test_prior_history(self):
        row = dict(
            draft(EXAMPLES[0]), type="positive", assumption="Needs a signed-in user."
        )
        row["then"].append("But the cart should remain empty")
        feature = export(validate([row]), "feature").decode()
        self.assertIn("But the cart", feature)
        self.assertNotIn("@exploratory", feature)
        with self.assertRaises(ValueError):
            validate([dict(row, when="the user logs in\nThen a new outcome")])

    def test_target_schema(self):
        group = schema("edge", 3)["properties"]["edge"]
        self.assertEqual(group["maxItems"], 3)
        self.assertEqual(group["minItems"], 3)

    @patch("tools.qa_studio.design.request_cases")
    def test_split_actions_and_assertions_in_both_exports(self, model):
        model.return_value = [
            {
                "title": "Confirm a visit",
                "given": ["the patient opens the booking page"],
                "when": ["the patient selects a time and submits the booking"],
                "then": [
                    "the appointment is confirmed and the patient receives a confirmation"
                ],
            }
        ]
        rows, notes = generate(
            RequestSpec(requirement="Book a visit", categories=["positive"], count=1)
        )
        self.assertFalse(notes)
        expected = [
            "Given the patient is on the booking page",
            "When the patient selects a time",
            "And the patient submits the booking",
            "Then the appointment is confirmed",
            "And the patient receives a confirmation",
        ]
        steps = Parser().parse(export(rows, "feature").decode())["feature"]["children"][
            0
        ]["scenario"]["steps"]
        self.assertEqual([step["keyword"] + step["text"] for step in steps], expected)
        sheet = load_workbook(io.BytesIO(export(rows, "xlsx"))).active
        self.assertEqual(
            [line for col in "CDE" for line in sheet[col + "2"].value.splitlines()],
            expected,
        )
        model.assert_called_once()

    @patch("tools.qa_studio.design.request_cases")
    def test_data_and_compound_subjects(self, model):
        request = 'the user enters "read and submit" and presses Enter'
        model.return_value = [
            {
                "title": "Search for a phrase",
                "given": "the search page is open",
                "when": request,
                "then": "the buyer and the seller are notified",
            }
        ]
        rows, _ = generate(
            RequestSpec(requirement="Search", categories=["positive"], count=1)
        )
        self.assertEqual(
            rows[0]["when"],
            'the user enters "read and submit"\nAnd the user presses Enter',
        )
        self.assertEqual(rows[0]["then"], "the buyer and the seller are notified")

    @patch("tools.qa_studio.design.request_cases")
    def test_repair_unspecified_invalid_input(self, model):
        case = {
            "title": "Reject sign-in",
            "given": "the user enters incorrect login credentials",
            "when": "the user submits the form",
            "then": "sign-in fails and an error message is displayed",
        }
        fixed = dict(
            case,
            given=[
                "the user is on the sign-in page",
                "the user enters an incorrect password",
            ],
        )
        model.side_effect = [[case], [fixed]]
        rows, _ = generate(
            RequestSpec(requirement="Sign in", categories=["negative"], count=1)
        )
        self.assertEqual(
            rows[0]["when"],
            "the user enters an incorrect password\nAnd the user submits the form",
        )
        self.assertIn("\nAnd an error message is displayed", rows[0]["then"])
        self.assertIn("assumption", rows[0])
        self.assertEqual(model.call_count, 2)

    @patch("tools.qa_studio.design.request_cases")
    def test_sign_in_failure_shows_observable_result(self, model):
        model.return_value = [
            {
                "title": "Login failure",
                "given": "the user has entered an incorrect password",
                "when": "the user attempts to login",
                "then": "the login attempt fails",
            }
        ]
        rows, _ = generate(
            RequestSpec(requirement="Sign in", categories=["negative"], count=1)
        )
        self.assertIn("signed out", rows[0]["then"])
        self.assertIn("incorrect password", rows[0]["when"])
        self.assertIn("Confirm", rows[0]["assumption"])
        model.assert_called_once()

    @patch("tools.qa_studio.design.request_cases")
    def test_unmatched_search_is_not_invalid(self, model):
        model.return_value = [
            {
                "title": "Invalid search query",
                "given": "the user is signed in",
                "when": "the user searches for a watch",
                "then": "no search results are found",
            }
        ]
        rows, notes = generate(
            RequestSpec(
                requirement="Search for watches", categories=["negative"], count=1
            )
        )
        self.assertFalse(rows)
        self.assertIn("no matches", notes[0])
