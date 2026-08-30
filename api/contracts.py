"""Typed HTTP contracts for the FinCA query endpoint."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Literal

from orchestrator.router import AgentType, classify_query


class QueryValidationError(ValueError):
    """Raised when a request violates the public query contract."""


@dataclass(frozen=True)
class QueryRequest:
    """User input accepted by the routing endpoint."""

    query: str
    history: tuple[str, ...] = ()

    @classmethod
    def from_payload(cls, payload: Mapping[str, object]) -> "QueryRequest":
        unexpected = set(payload) - {"query", "history"}
        if unexpected:
            raise QueryValidationError(
                f"unexpected field(s): {', '.join(sorted(unexpected))}"
            )
        query = payload.get("query")
        if not isinstance(query, str) or not query.strip():
            raise QueryValidationError("query must be a non-blank string")
        if len(query) > 4_000:
            raise QueryValidationError("query must be at most 4000 characters")
        history = payload.get("history", [])
        if not isinstance(history, list) or len(history) > 20:
            raise QueryValidationError("history must be a list with at most 20 items")
        if any(not isinstance(item, str) for item in history):
            raise QueryValidationError("history items must be strings")
        return cls(query=query, history=tuple(history))


@dataclass(frozen=True)
class QueryResponse:
    """Routing-only response until specialist execution is implemented."""

    status: Literal["routed", "needs_clarification"]
    agent_type: AgentType | None
    matched_terms: tuple[str, ...]
    ambiguous: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def route_request(request: QueryRequest) -> QueryResponse:
    """Route a validated request without invoking an LLM or external service."""

    decision = classify_query(request.query)
    return QueryResponse(
        status="needs_clarification" if decision.ambiguous else "routed",
        agent_type=None if decision.ambiguous else decision.agent_type,
        matched_terms=decision.matched_terms,
        ambiguous=decision.ambiguous,
    )
