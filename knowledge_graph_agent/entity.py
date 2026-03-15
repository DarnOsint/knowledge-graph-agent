"""Entity model for the knowledge graph."""

from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class Entity(BaseModel):
    """Represents a node in the knowledge graph.

    Attributes:
        id: Unique identifier for the entity.
        name: Human-readable name.
        type: Category or class of the entity (e.g. "person", "organization").
        properties: Arbitrary key-value metadata attached to the entity.
    """

    id: str
    name: str
    type: str = "unknown"
    properties: Dict[str, Any] = Field(default_factory=dict)

    def merge(self, other: Entity) -> Entity:
        """Merge another entity's properties into this one.

        Properties from *other* take precedence on conflict.
        """
        merged_props = {**self.properties, **other.properties}
        return Entity(
            id=self.id,
            name=other.name or self.name,
            type=other.type if other.type != "unknown" else self.type,
            properties=merged_props,
        )

    def has_property(self, key: str) -> bool:
        """Check whether a property key exists on this entity."""
        return key in self.properties

    def get_property(self, key: str, default: Any = None) -> Any:
        """Return a property value, or *default* if the key is absent."""
        return self.properties.get(key, default)

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Entity):
            return self.id == other.id
        return NotImplemented
