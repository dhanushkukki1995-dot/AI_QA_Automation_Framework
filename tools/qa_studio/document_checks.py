"""QAForge | Verify plain text upload limits and failure handling."""

import unittest

from fastapi.testclient import TestClient

from .__main__ import URL, app


class DocumentChecks(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app, base_url=URL, headers={"origin": URL})

    def test_text_preview(self):
        response = self.client.post(
            "/extract/txt", content="₹100 to ₹500".encode("utf-8-sig")
        )
        self.assertEqual(response.json(), {"text": "₹100 to ₹500"})

    def test_invalid_files(self):
        for kind in ("pdf", "docx", "txt"):
            response = self.client.post(f"/extract/{kind}", content=b"\x00")
            self.assertEqual(response.status_code, 422)

    def test_limits(self):
        self.assertEqual(
            self.client.post("/extract/doc", content=b"abc").status_code, 415
        )
        self.assertEqual(
            self.client.post("/extract/txt", content=b"a" * 100001).status_code, 413
        )
