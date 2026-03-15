"""Persistence layer for knowledge graphs."""

from __future__ import annotations

import csv
import json
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from knowledge_graph_agent.graph import KnowledgeGraph

from knowledge_graph_agent.entity import Entity
from knowledge_graph_agent.relation import Relation


class GraphStore:
    """Save and load a :class:`KnowledgeGraph` to/from disk.

    Accessed via ``kg.store``.
    """

    def __init__(self, graph: "KnowledgeGraph") -> None:
        self._graph = graph

    # ------------------------------------------------------------------
    # JSON
    # ------------------------------------------------------------------

    def save_to_json(self, path: str) -> None:
        """Persist the graph as a JSON file."""
        data = {
            "entities": [e.model_dump() for e in self._graph._entities.values()],
            "relations": [r.model_dump() for r in self._graph._relations],
        }
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, default=str)

    def load_from_json(self, path: str) -> None:
        """Load entities and relations from a JSON file into the graph.

        Existing data in the graph is **not** cleared — new data is merged in.
        """
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        for raw in data.get("entities", []):
            self._graph.add_entity(Entity(**raw))

        for raw in data.get("relations", []):
            self._graph.add_relation(Relation(**raw))

    # ------------------------------------------------------------------
    # CSV export
    # ------------------------------------------------------------------

    def export_csv(self, directory: str) -> None:
        """Export entities and relations as two CSV files.

        Creates ``entities.csv`` and ``relations.csv`` inside *directory*.
        """
        os.makedirs(directory, exist_ok=True)

        # Entities
        entities_path = os.path.join(directory, "entities.csv")
        with open(entities_path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["id", "name", "type", "properties"])
            for e in self._graph._entities.values():
                writer.writerow([e.id, e.name, e.type, json.dumps(e.properties)])

        # Relations
        relations_path = os.path.join(directory, "relations.csv")
        with open(relations_path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["source", "target", "type", "properties", "weight"])
            for r in self._graph._relations:
                writer.writerow([r.source, r.target, r.type, json.dumps(r.properties), r.weight])
