"""Core knowledge graph implementation."""

from __future__ import annotations

from typing import Dict, List, Optional

import networkx as nx

from knowledge_graph_agent.entity import Entity
from knowledge_graph_agent.relation import Relation
from knowledge_graph_agent.query import GraphQuery
from knowledge_graph_agent.visualizer import GraphVisualizer
from knowledge_graph_agent.persistence import GraphStore


class KnowledgeGraph:
    """A directed knowledge graph backed by NetworkX.

    Provides a high-level API to add entities and relations, run queries,
    visualize the graph, and persist it to disk.

    Attributes:
        query: :class:`GraphQuery` helper for path-finding, filtering, etc.
        visualizer: :class:`GraphVisualizer` helper for export formats.
        store: :class:`GraphStore` helper for save/load operations.
    """

    def __init__(self) -> None:
        self._entities: Dict[str, Entity] = {}
        self._relations: List[Relation] = []
        self._nx: nx.DiGraph = nx.DiGraph()

        # Attach helper facades
        self.query = GraphQuery(self)
        self.visualizer = GraphVisualizer(self)
        self.store = GraphStore(self)

    # ------------------------------------------------------------------
    # Entity operations
    # ------------------------------------------------------------------

    def add_entity(self, entity: Entity) -> None:
        """Add or merge an entity into the graph."""
        if entity.id in self._entities:
            self._entities[entity.id] = self._entities[entity.id].merge(entity)
        else:
            self._entities[entity.id] = entity
        self._nx.add_node(entity.id, **entity.model_dump())

    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """Retrieve an entity by its ID, or ``None`` if not found."""
        return self._entities.get(entity_id)

    def remove_entity(self, entity_id: str) -> bool:
        """Remove an entity and all its connected relations.

        Returns ``True`` if the entity existed.
        """
        if entity_id not in self._entities:
            return False
        del self._entities[entity_id]
        self._relations = [
            r for r in self._relations if r.source != entity_id and r.target != entity_id
        ]
        self._nx.remove_node(entity_id)
        return True

    # ------------------------------------------------------------------
    # Relation operations
    # ------------------------------------------------------------------

    def add_relation(self, relation: Relation) -> None:
        """Add a relation (edge) to the graph.

        If either the source or target entity does not exist yet, a placeholder
        entity is created automatically.
        """
        for eid in (relation.source, relation.target):
            if eid not in self._entities:
                self.add_entity(Entity(id=eid, name=eid, type="unknown"))

        # Deduplicate by key
        if not any(r.key == relation.key for r in self._relations):
            self._relations.append(relation)
            self._nx.add_edge(
                relation.source,
                relation.target,
                type=relation.type,
                weight=relation.weight,
                **relation.properties,
            )

    def get_relations(
        self,
        entity_id: Optional[str] = None,
        relation_type: Optional[str] = None,
    ) -> List[Relation]:
        """Return relations, optionally filtered by entity or type."""
        results = self._relations
        if entity_id:
            results = [
                r for r in results if r.source == entity_id or r.target == entity_id
            ]
        if relation_type:
            results = [r for r in results if r.type == relation_type]
        return results

    # ------------------------------------------------------------------
    # Subgraph extraction
    # ------------------------------------------------------------------

    def subgraph(self, entity_ids: List[str]) -> "KnowledgeGraph":
        """Return a new :class:`KnowledgeGraph` containing only the specified entities
        and relations between them.
        """
        sub = KnowledgeGraph()
        id_set = set(entity_ids)

        for eid in entity_ids:
            entity = self.get_entity(eid)
            if entity:
                sub.add_entity(entity)

        for rel in self._relations:
            if rel.source in id_set and rel.target in id_set:
                sub.add_relation(rel)

        return sub

    # ------------------------------------------------------------------
    # High-level query shortcut
    # ------------------------------------------------------------------

    def query_graph(
        self,
        entity_type: Optional[str] = None,
        relation_type: Optional[str] = None,
    ) -> Dict[str, object]:
        """Convenience method combining entity and relation filters."""
        entities = (
            self.query.filter_by_type(entity_type)
            if entity_type
            else list(self._entities.values())
        )
        relations = (
            [r for r in self._relations if r.type == relation_type]
            if relation_type
            else list(self._relations)
        )
        return {"entities": entities, "relations": relations}

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self._entities)

    def __contains__(self, entity_id: str) -> bool:
        return entity_id in self._entities

    def __repr__(self) -> str:
        return (
            f"KnowledgeGraph(entities={len(self._entities)}, "
            f"relations={len(self._relations)})"
        )
