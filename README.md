## 💖 Support This Project — Donations Keep It Free!

If you find this project useful, please consider supporting its development:

- **BTC**: `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`
- **SOL**: `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

---

# Knowledge Graph Agent

Gives AI agents the ability to build, query, and reason over knowledge graphs.

## Features

- **Entity & Relation Management** — Create and manage typed entities with custom properties, linked by weighted directional relations.
- **Text Extraction** — Extract entities and relations from unstructured text using built-in NLP pattern matching.
- **Graph Querying** — Find paths between entities, filter by type, traverse neighbors, and run aggregations.
- **Subgraph Extraction** — Pull focused subgraphs around entities of interest.
- **Visualization** — Export your graph to interactive HTML, JSON, or Mermaid diagram syntax.
- **Persistence** — Save and load graphs as JSON, or export to CSV for downstream analysis.

## Quick Start

```python
from knowledge_graph_agent import KnowledgeGraph, Entity, Relation

# Build a graph
kg = KnowledgeGraph()

kg.add_entity(Entity(id="alice", name="Alice", type="person", properties={"role": "engineer"}))
kg.add_entity(Entity(id="bob", name="Bob", type="person", properties={"role": "designer"}))
kg.add_entity(Entity(id="acme", name="Acme Corp", type="organization"))

kg.add_relation(Relation(source="alice", target="acme", type="works_at"))
kg.add_relation(Relation(source="bob", target="acme", type="works_at"))
kg.add_relation(Relation(source="alice", target="bob", type="collaborates_with", weight=0.9))

# Query
neighbors = kg.query.get_neighbors("alice")
path = kg.query.find_path("alice", "bob")
people = kg.query.filter_by_type("person")

# Visualize
print(kg.visualizer.to_mermaid())

# Persist
kg.store.save_to_json("my_graph.json")
```

## Text Extraction

```python
from knowledge_graph_agent import KnowledgeGraph, EntityExtractor

extractor = EntityExtractor()
text = "Alice works at Acme Corp. Bob manages the engineering team at Acme Corp."

entities = extractor.extract_entities_from_text(text)
relations = extractor.extract_relations(text)

kg = KnowledgeGraph()
for entity in entities:
    kg.add_entity(entity)
for relation in relations:
    kg.add_relation(relation)
```

## Installation

```bash
pip install -r requirements.txt
```

See [INSTALL.md](INSTALL.md) for detailed installation instructions.

## Examples

- [`examples/build_graph.py`](examples/build_graph.py) — Build and persist a knowledge graph
- [`examples/query_graph.py`](examples/query_graph.py) — Load and query an existing graph

## License

MIT — see [LICENSE](LICENSE) for details.
