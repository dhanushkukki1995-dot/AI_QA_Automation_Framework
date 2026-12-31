"""QAForge | Test local routes and file contents with a simulated Ollama response."""

import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from gherkin.parser import Parser
from openpyxl import load_workbook

from . import __main__ as studio


class DashboardChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        db = patch.object(studio, "DB", Path(temp.name) / "test.db")
        db.start()
        self.addCleanup(db.stop)
        self.client = TestClient(
            studio.app, base_url=studio.URL, headers={"origin": studio.URL}
        )
        self.row = {
            "given": "the cart is empty",
            "when": "the user adds a product",
            "then": "checkout should be enabled",
            "title": "Enable checkout",
        }

    def test_page(self):
        for url in ("/", "/studio.js", "/style.css"):
            self.assertEqual(self.client.get(url).status_code, 200)

    @patch("tools.qa_studio.engine.BaseAPIClient.post")
    def test_workflow(self, post):
        post.return_value.status_code = 200
        post.return_value.json.return_value = {
            "done": True,
            "response": json.dumps(
                {
                    "positive": [
                        dict(
                            self.row,
                            assumption="",
                            **{k: [self.row[k]] for k in ("given", "when", "then")},
                        )
                    ]
                }
            ),
        }
        spec = {
            "requirement": "Enable checkout after adding a product.",
            "categories": ["positive"],
            "count": 1,
        }
        rows = self.client.post("/generate", json=spec).json()["rows"]
        rows[0]["title"] = "Edited title"
        self.assertEqual(
            self.client.get("/history").json()["runs"][0]["rows"][0]["title"],
            "Enable checkout",
        )
        self.assertEqual(self.client.post("/export/json", json=rows).json(), rows)
        feature = self.client.post("/export/feature", json=rows).text
        self.assertEqual(
            Parser().parse(feature)["feature"]["children"][0]["scenario"]["name"],
            "Edited title",
        )
        book = load_workbook(
            io.BytesIO(self.client.post("/export/xlsx", json=rows).content)
        )
        self.assertEqual(book.active["B2"].value, "TC_01\nEdited title")
        text = self.client.post("/export/csv", json=rows).content.decode("utf-8-sig")
        self.assertEqual(list(csv.reader(io.StringIO(text)))[1][1], "Edited title")

    def test_formula_is_text(self):
        rows = [dict(self.row, type="positive", title="=1+1")]
        book = load_workbook(
            io.BytesIO(self.client.post("/export/xlsx", json=rows).content)
        )
        self.assertEqual(book.active["B2"].data_type, "s")
        self.assertIn("'=1+1", self.client.post("/export/csv", json=rows).text)

    def test_bad_inputs(self):
        self.assertEqual(self.client.post("/export/feature", json=[]).status_code, 422)
        self.assertEqual(self.client.post("/generate", json={}).status_code, 422)
        self.assertEqual(
            self.client.post(
                "/generate", headers={"origin": "https://example.org"}
            ).status_code,
            403,
        )

    @patch("tools.qa_studio.design.request_cases")
    def test_live_progress(self, model):
        model.side_effect = [
            [self.row],
            [],
            [
                dict(
                    self.row,
                    title="Reject checkout",
                    when="the customer removes the last item",
                    then="the checkout button should be disabled",
                )
            ],
        ]
        spec = {
            "requirement": "Checkout requires a product.",
            "categories": ["positive", "negative"],
            "count": 1,
        }
        response = self.client.post("/generate/live", json=spec)
        events = [json.loads(line) for line in response.text.splitlines()]
        self.assertEqual([len(e["rows"]) for e in events], [0, 1, 1, 2])
        self.assertTrue(events[2]["retry"])
        self.assertTrue(events[-1]["done"])
        self.assertEqual(len(self.client.get("/history").json()["runs"]), 1)

    @patch("tools.qa_studio.design.request_cases", return_value=[])
    def test_live_retry_budget(self, model):
        spec = {
            "requirement": "Refund a payment",
            "categories": ["positive", "negative", "boundary", "edge"],
            "count": 3,
        }
        result = self.client.post("/generate/live", json=spec)
        self.assertEqual(model.call_count, 8)
        self.assertEqual(len(json.loads(result.text.splitlines()[-1])["notes"]), 4)
        self.assertFalse(self.client.get("/history").json()["runs"])
