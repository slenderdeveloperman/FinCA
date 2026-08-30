"""Deterministic, dependency-free query routing for FinCA.

Routing is intentionally separate from LangGraph so it can be tested without
LLM credentials, vector stores, or a running application.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Literal


AgentType = Literal[
    "tax_agent",
    "gst_agent",
    "audit_agent",
    "compliance_agent",
    "advisory_agent",
]


@dataclass(frozen=True)
class RouteDecision:
    """The routing result and enough evidence to explain it to a caller."""

    agent_type: AgentType
    matched_terms: tuple[str, ...]
    ambiguous: bool = False


# Terms are deliberately token/phrase based. Substring matching would route
# unrelated words such as "taxi" to the tax agent.
_ROUTE_TERMS: dict[AgentType, tuple[str, ...]] = {
    "tax_agent": (
        "tax",
        "income tax",
        "itr",
        "income",
        "tds",
        "deduction",
        "capital gains",
    ),
    "gst_agent": (
        "gst",
        "invoice",
        "gstr",
        "hsn",
        "input tax credit",
        "itc",
    ),
    "audit_agent": (
        "audit",
        "balance sheet",
        "financial statement",
        "ledger",
        "reconciliation",
    ),
    "compliance_agent": (
        "compliance",
        "roc",
        "mca",
        "deadline",
        "filing date",
        "statutory return",
    ),
}


def _normalise(query: str) -> str:
    """Lowercase a query and collapse punctuation/whitespace."""

    return re.sub(r"[^a-z0-9]+", " ", query.lower()).strip()


def _matches(query: str, term: str) -> bool:
    """Match a complete token or phrase, never a substring of a token."""

    return re.search(rf"(?<!\w){re.escape(term)}(?!\w)", query) is not None


def classify_query(query: str) -> RouteDecision:
    """Classify a query without invoking an external model.

    A tie between specialist domains is marked ambiguous and falls back to the
    advisory agent. Callers can use ``ambiguous`` to ask the user to clarify.
    Queries with no specialist evidence also go to advisory.
    """

    normalised = _normalise(query)
    scores: dict[AgentType, tuple[int, tuple[str, ...]]] = {}
    for agent_type, terms in _ROUTE_TERMS.items():
        matched = tuple(term for term in terms if _matches(normalised, term))
        if matched:
            scores[agent_type] = (len(matched), matched)

    if not scores:
        return RouteDecision("advisory_agent", ())

    highest_score = max(score for score, _ in scores.values())
    leaders = [agent for agent, (score, _) in scores.items() if score == highest_score]
    if len(leaders) > 1:
        matched_terms = tuple(
            term for agent in leaders for term in scores[agent][1]
        )
        return RouteDecision("advisory_agent", matched_terms, ambiguous=True)

    selected = leaders[0]
    return RouteDecision(selected, scores[selected][1])
