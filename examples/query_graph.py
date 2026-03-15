#!/usr/bin/env python3
"""Example: Load a knowledge graph from disk and run queries."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from knowledge_graph_agent import KnowledgeGraph


def main() -> None:
    kg = KnowledgeGraph()

    # Load the graph persisted by build_graph.py
    graph_path = os.path.join(os.path.dirname(__file__), "output", "graph.json")
    if not os.path.exists(graph_path):
        print(f"Graph file not found at {graph_path}.")
        print("Run build_graph.py first to generate it.")
        return

    kg.store.load_from_json(graph_path)
    print(f"Loaded: {kg}\n")

    # ------------------------------------------------------------------
    # 1. Find shortest path
    # ------------------------------------------------------------------
    path = kg.query.find_path("alice", "bob")
    print(f"Shortest path Alice -> Bob: {' -> '.join(path)}")

    # ------------------------------------------------------------------
    # 2. Get neighbors
    # ------------------------------------------------------------------
    neighbors = kg.query.get_neighbors("alice")
    print(f"Alice's neighbors: {[n.name for n in neighbors]}")

    # ------------------------------------------------------------------
    # 3. Filter by type
    # ------------------------------------------------------------------
    people = kg.query.filter_by_type("person")
    print(f"People: {[p.name for p in people]}")

    organizations = kg.query.filter_by_type("organization")
    print(f"Organizations: {[o.name for o in organizations]}")

    # ------------------------------------------------------------------
    # 4. Aggregate
    # ------------------------------------------------------------------
    stats = kg.query.aggregate()
    print(f"\nGraph stats: {stats}")

    role_stats = kg.query.aggregate(entity_type="person", group_by="role")
    print(f"People by role: {role_stats}")

    # ------------------------------------------------------------------
    # 5. Subgraph
    # ------------------------------------------------------------------
    sub = kg.subgraph(["alice", "bob", "acme"])
    print(f"\nSubgraph (alice, bob, acme): {sub}")
    print(f"  Relations: {[(r.source, r.type, r.target) for r in sub.get_relations()]}")

    # ------------------------------------------------------------------
    # 6. Mermaid output
    # ------------------------------------------------------------------
    print(f"\nMermaid diagram:\n{kg.visualizer.to_mermaid()}")


if __name__ == "__main__":
    main()
