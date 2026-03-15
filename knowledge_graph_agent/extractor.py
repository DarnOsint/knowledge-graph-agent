"""Simple NLP-based entity and relation extraction."""

from __future__ import annotations

import re
from typing import Dict, List, Set, Tuple

from knowledge_graph_agent.entity import Entity
from knowledge_graph_agent.relation import Relation


# Common relation patterns: (regex, relation_type)
_RELATION_PATTERNS: List[Tuple[re.Pattern[str], str]] = [
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+works?\s+(?:at|for)\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "works_at"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+manages?\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "manages"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+leads?\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "leads"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+reports?\s+to\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "reports_to"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+collaborates?\s+with\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "collaborates_with"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+(?:is|was)\s+(?:a\s+)?(?:part|member)\s+of\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "member_of"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+owns?\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "owns"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+founded\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "founded"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+acquired\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "acquired"),
    (re.compile(r"(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s+is\s+located\s+in\s+(\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", re.UNICODE), "located_in"),
]

# Pattern to find capitalized multi-word names (simple named-entity heuristic)
_ENTITY_PATTERN = re.compile(r"\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\b")

# Simple type-inference keywords
_TYPE_HINTS: Dict[str, List[str]] = {
    "organization": ["Corp", "Inc", "LLC", "Ltd", "Company", "Group", "Foundation", "Institute", "University"],
    "location": ["City", "Country", "State", "County", "Island", "Mountain", "River", "Lake"],
}


def _infer_type(name: str) -> str:
    """Guess entity type based on keyword heuristics."""
    for entity_type, keywords in _TYPE_HINTS.items():
        if any(kw in name for kw in keywords):
            return entity_type
    return "person"


def _name_to_id(name: str) -> str:
    """Convert a display name to a snake_case ID."""
    return re.sub(r"\s+", "_", name).lower()


class EntityExtractor:
    """Extract entities and relations from unstructured text.

    Uses simple regex-based NLP patterns. For production workloads consider
    replacing the internals with a transformer-based NER pipeline while keeping
    the same interface.
    """

    def extract_entities_from_text(self, text: str) -> List[Entity]:
        """Identify named entities in *text* and return them as :class:`Entity` objects."""
        seen: Set[str] = set()
        entities: List[Entity] = []

        for match in _ENTITY_PATTERN.finditer(text):
            name = match.group(1)
            if name in seen:
                continue
            seen.add(name)
            entities.append(
                Entity(
                    id=_name_to_id(name),
                    name=name,
                    type=_infer_type(name),
                )
            )

        return entities

    def extract_relations(self, text: str) -> List[Relation]:
        """Detect relations between named entities in *text*."""
        relations: List[Relation] = []
        seen_keys: Set[str] = set()

        for pattern, rel_type in _RELATION_PATTERNS:
            for match in pattern.finditer(text):
                source_name = match.group(1)
                target_name = match.group(2)
                source_id = _name_to_id(source_name)
                target_id = _name_to_id(target_name)
                key = f"{source_id}->{target_id}:{rel_type}"
                if key not in seen_keys:
                    seen_keys.add(key)
                    relations.append(
                        Relation(
                            source=source_id,
                            target=target_id,
                            type=rel_type,
                        )
                    )

        return relations
