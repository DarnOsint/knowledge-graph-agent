"""Relation model for the knowledge graph."""

from __future__ import annotations

from typing import Any, Dict

from pydantic import BaseModel, Field


class Relation(BaseModel):
    """Represents a directed edge between two entities.

    Attributes:
        source: ID of the source entity.
        target: ID of the target entity.
        type: Label describing the relationship (e.g. "works_at").
        properties: Arbitrary key-value metadata attached to the relation.
        weight: Numeric weight/confidence of the relation (0.0 – 1.0).
    """

    source: str
    target: str
    type: str = "related_to"
    properties: Dict[str, Any] = Field(default_factory=dict)
    weight: float = Field(default=1.0, ge=0.0, le=1.0)

    @property
    def key(self) -> str:
        """Deterministic key for deduplication."""
        return f"{self.source}->{self.target}:{self.type}"

    def __hash__(self) -> int:
        return hash(self.key)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Relation):
            return self.key == other.key
        return NotImplemented
