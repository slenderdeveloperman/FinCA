"""Tests for dependency-free FinCA query routing."""

import unittest

from orchestrator.router import classify_query


class QueryRoutingTests(unittest.TestCase):
    def test_tax_terms_route_to_tax_agent(self):
        for query in ("How do I file my ITR?", "TDS deduction", "capital gains tax"):
            with self.subTest(query=query):
                decision = classify_query(query)
                self.assertEqual(decision.agent_type, "tax_agent")
                self.assertFalse(decision.ambiguous)

    def test_gst_terms_route_to_gst_agent(self):
        decision = classify_query("Reconcile my GSTR-2B invoice ITC")
        self.assertEqual(decision.agent_type, "gst_agent")
        self.assertIn("gstr", decision.matched_terms)
        self.assertIn("invoice", decision.matched_terms)

    def test_audit_terms_route_to_audit_agent(self):
        decision = classify_query("Review the balance sheet for audit issues")
        self.assertEqual(decision.agent_type, "audit_agent")

    def test_compliance_terms_route_to_compliance_agent(self):
        decision = classify_query("What is the MCA filing deadline?")
        self.assertEqual(decision.agent_type, "compliance_agent")

    def test_unmatched_query_routes_to_advisory(self):
        decision = classify_query("How can I improve my cash flow?")
        self.assertEqual(decision.agent_type, "advisory_agent")
        self.assertEqual(decision.matched_terms, ())
        self.assertFalse(decision.ambiguous)

    def test_overlapping_specialists_are_ambiguous(self):
        decision = classify_query("tax audit")
        self.assertEqual(decision.agent_type, "advisory_agent")
        self.assertTrue(decision.ambiguous)
        self.assertIn("tax", decision.matched_terms)
        self.assertIn("audit", decision.matched_terms)

    def test_matching_is_case_and_punctuation_insensitive(self):
        decision = classify_query("GST: validate an invoice!")
        self.assertEqual(decision.agent_type, "gst_agent")

    def test_substrings_do_not_match(self):
        decision = classify_query("I need a taxi to the office")
        self.assertEqual(decision.agent_type, "advisory_agent")
        self.assertEqual(decision.matched_terms, ())

    def test_empty_and_whitespace_queries_are_safe(self):
        for query in ("", "   ", "!!!"):
            with self.subTest(query=query):
                self.assertEqual(classify_query(query).agent_type, "advisory_agent")


if __name__ == "__main__":
    unittest.main()
