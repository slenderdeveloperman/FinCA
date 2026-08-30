"""Contract tests that never invoke an LLM or external service."""

import unittest

from api.contracts import QueryRequest, QueryValidationError, route_request


class QueryContractTests(unittest.TestCase):
    def test_tax_request_returns_routing_evidence(self):
        result = route_request(QueryRequest.from_payload({"query": "How do I file my ITR?"}))
        self.assertEqual(result.status, "routed")
        self.assertEqual(result.agent_type, "tax_agent")
        self.assertIn("itr", result.matched_terms)
        self.assertFalse(result.ambiguous)

    def test_ambiguous_request_requires_clarification(self):
        result = route_request(QueryRequest.from_payload({"query": "tax audit"}))
        self.assertEqual(result.status, "needs_clarification")
        self.assertIsNone(result.agent_type)
        self.assertTrue(result.ambiguous)

    def test_extra_fields_are_rejected(self):
        with self.assertRaises(QueryValidationError):
            QueryRequest.from_payload({"query": "GST invoice", "unexpected": "value"})

    def test_blank_and_oversized_queries_are_rejected(self):
        with self.assertRaises(QueryValidationError):
            QueryRequest.from_payload({"query": " "})
        with self.assertRaises(QueryValidationError):
            QueryRequest.from_payload({"query": "x" * 4_001})

    def test_history_is_bounded(self):
        with self.assertRaises(QueryValidationError):
            QueryRequest.from_payload({"query": "tax", "history": ["previous"] * 21})


if __name__ == "__main__":
    unittest.main()
