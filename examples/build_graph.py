#!/usr/bin/env python3
"""Example: Build a knowledge graph and persist it to disk."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from knowledge_graph_agent import KnowledgeGraph, Entity, Relation, EntityExtractor


def main() -> None:
    kg = KnowledgeGraph()

    # ------------------------------------------------------------------
    # 1. Add entities manually
    # ------------------------------------------------------------------
    kg.add_entity(Entity(id="alice", name="Alice", type="person", properties={"role": "engineer"}))
    kg.add_entity(Entity(id="bob", name="Bob", type="person", properties={"role": "designer"}))
    kg.add_entity(Entity(id="carol", name="Carol", type="person", properties={"role": "manager"}))
    kg.add_entity(Entity(id="acme", name="Acme Corp", type="organization", properties={"industry": "tech"}))
    kg.add_entity(Entity(id="proj_alpha", name="Project Alpha", type="project"))

    # ------------------------------------------------------------------
    # 2. Add relations
    # ------------------------------------------------------------------
    kg.add_relation(Relation(source="alice", target="acme", type="works_at"))
    kg.add_relation(Relation(source="bob", target="acme", type="works_at"))
    kg.add_relation(Relation(source="carol", target="acme", type="works_at"))
    kg.add_relation(Relation(source="carol", target="proj_alpha", type="manages"))
    kg.add_relation(Relation(source="alice", target="proj_alpha", type="contributes_to", weight=0.8))
    kg.add_relation(Relation(source="bob", target="proj_alpha", type="contributes_to", weight=0.6))
    kg.add_relation(Relation(source="alice", target="bob", type="collaborates_with", weight=0.9))

    print(kg)

    # ------------------------------------------------------------------
    # 3. Extract entities from text and add them
    # ------------------------------------------------------------------
    extractor = EntityExtractor()
    text = "David works at Nova Inc. Emily manages David."
    for entity in extractor.extract_entities_from_text(text):
        kg.add_entity(entity)
    for relation in extractor.extract_relations(text):
        kg.add_relation(relation)

    print(f"After extraction: {kg}")

    # ------------------------------------------------------------------
    # 4. Persist
    # ------------------------------------------------------------------
    output_dir = os.path.join(os.path.dirname(__file__), "output")
    kg.store.save_to_json(os.path.join(output_dir, "graph.json"))
    kg.store.export_csv(output_dir)

    # Save an interactive HTML visualization
    html = kg.visualizer.to_html(title="Example Knowledge Graph")
    html_path = os.path.join(output_dir, "graph.html")
    os.makedirs(output_dir, exist_ok=True)
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(html)

    print(f"Graph saved to {output_dir}/")
    print(f"Open {html_path} in a browser to explore interactively.")


if __name__ == "__main__":
    main()
