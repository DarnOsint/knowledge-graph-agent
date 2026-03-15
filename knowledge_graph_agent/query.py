"""Query engine for knowledge graphs."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, TYPE_CHECKING

import networkx as nx

if TYPE_CHECKING:
    from knowledge_graph_agent.graph import KnowledgeGraph

from knowledge_graph_agent.entity import Entity
from knowledge_graph_agent.relation import Relation


class GraphQuery:
    """Provides query operations over a :class:`KnowledgeGraph`.

    An instance is normally accessed via ``kg.query`` rather than constructed
    directly.
    """

    def __init__(self, graph: "KnowledgeGraph") -> None:
        self._graph = graph

    # ------------------------------------------------------------------
    # Path finding
    # ------------------------------------------------------------------

    def find_path(
        self,
        source_id: str,
        target_id: str,
        max_depth: Optional[int] = None,
    ) -> List[str]:
        """Return the shortest path (list of entity IDs) between two nodes.

        Returns an empty list when no path exists.
        """
        try:
            if max_depth is not None:
                return nx.shortest_path(
                    self._graph._nx, source_id, target_id, weight=None
                )
            return nx.shortest_path(self._graph._nx, source_id, target_id)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []

    # ------------------------------------------------------------------
    # Neighborhood
    # ------------------------------------------------------------------

    def get_neighbors(
        self,
        entity_id: str,
        direction: str = "both",
    ) -> List[Entity]:
        """Return entities directly connected to *entity_id*.

        Args:
            entity_id: The node to inspect.
            direction: ``"out"`` for successors, ``"in"`` for predecessors,
                       ``"both"`` for the union.
        """
        g = self._graph._nx
        if entity_id not in g:
            return []

        ids: set[str] = set()
        if direction in ("out", "both"):
            ids.update(g.successors(entity_id))
        if direction in ("in", "both"):
            ids.update(g.predecessors(entity_id))

        return [self._graph.get_entity(eid) for eid in ids if self._graph.get_entity(eid) is not None]

    # ------------------------------------------------------------------
    # Filtering
    # ------------------------------------------------------------------

    def filter_by_type(self, entity_type: str) -> List[Entity]:
        """Return all entities whose *type* matches *entity_type*."""
        return [e for e in self._graph._entities.values() if e.type == entity_type]

    def filter_entities(self, predicate: Callable[[Entity], bool]) -> List[Entity]:
        """Return all entities satisfying an arbitrary predicate."""
        return [e for e in self._graph._entities.values() if predicate(e)]

    def filter_relations(self, predicate: Callable[[Relation], bool]) -> List[Relation]:
        """Return all relations satisfying an arbitrary predicate."""
        return [r for r in self._graph._relations if predicate(r)]

    # ------------------------------------------------------------------
    # Aggregation
    # ------------------------------------------------------------------

    def aggregate(
        self,
        entity_type: Optional[str] = None,
        group_by: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Compute aggregate statistics over the graph.

        Returns a dictionary with counts and optional grouping.

        Args:
            entity_type: If provided, restrict to entities of this type.
            group_by: A property key to group entities by.
        """
        entities = (
            self.filter_by_type(entity_type)
            if entity_type
            else list(self._graph._entities.values())
        )

        result: Dict[str, Any] = {
            "total_entities": len(entities),
            "total_relations": len(self._graph._relations),
        }

        if group_by:
            groups: Dict[str, int] = {}
            for e in entities:
                key = str(e.properties.get(group_by, "unknown"))
                groups[key] = groups.get(key, 0) + 1
            result["groups"] = groups

        return result
