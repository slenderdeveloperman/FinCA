"""Local FastAPI contract tests; no network calls are made."""

import importlib.util
import unittest

if importlib.util.find_spec("fastapi"):
    from fastapi.testclient import TestClient
    from api.main import app
else:
    TestClient = None
    app = None


@unittest.skipUnless(TestClient is not None, "FastAPI is not installed")
class ApiContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_query_endpoint_routes_tax_request(self):
        response = self.client.post("/query", json={"query": "TDS deduction"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["agent_type"], "tax_agent")
        self.assertEqual(response.json()["status"], "routed")

    def test_query_endpoint_requires_clarification_for_ambiguity(self):
        response = self.client.post("/query", json={"query": "tax audit"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "needs_clarification")
        self.assertIsNone(response.json()["agent_type"])

    def test_query_endpoint_rejects_invalid_payloads(self):
        for payload in ({}, {"query": "   "}, {"query": "tax", "extra": True}):
            with self.subTest(payload=payload):
                self.assertEqual(self.client.post("/query", json=payload).status_code, 422)

    def test_openapi_documents_query_endpoint(self):
        schema = self.client.get("/openapi.json").json()
        self.assertIn("/query", schema["paths"])
        self.assertEqual(schema["paths"]["/query"]["post"]["responses"]["200"]["description"], "Successful Response")


if __name__ == "__main__":
    unittest.main()
