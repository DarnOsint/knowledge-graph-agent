"""Visualization utilities for knowledge graphs."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from knowledge_graph_agent.graph import KnowledgeGraph


class GraphVisualizer:
    """Export a :class:`KnowledgeGraph` to various visual/text formats.

    Accessed via ``kg.visualizer``.
    """

    def __init__(self, graph: "KnowledgeGraph") -> None:
        self._graph = graph

    # ------------------------------------------------------------------
    # JSON
    # ------------------------------------------------------------------

    def to_json(self, indent: int = 2) -> str:
        """Serialize the graph to a JSON string."""
        data = {
            "entities": [e.model_dump() for e in self._graph._entities.values()],
            "relations": [r.model_dump() for r in self._graph._relations],
        }
        return json.dumps(data, indent=indent, default=str)

    # ------------------------------------------------------------------
    # Mermaid
    # ------------------------------------------------------------------

    def to_mermaid(self) -> str:
        """Generate a Mermaid graph diagram."""
        lines = ["graph LR"]
        for entity in self._graph._entities.values():
            label = entity.name.replace('"', '\\"')
            lines.append(f'    {entity.id}["{label}"]')
        for rel in self._graph._relations:
            label = rel.type.replace('"', '\\"')
            lines.append(f'    {rel.source} -->|"{label}"| {rel.target}')
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # HTML (standalone interactive page using vis.js)
    # ------------------------------------------------------------------

    def to_html(self, title: str = "Knowledge Graph") -> str:
        """Return a self-contained HTML page with an interactive graph.

        Uses the vis-network CDN for rendering.
        """
        nodes_js = json.dumps(
            [
                {"id": e.id, "label": e.name, "title": f"{e.type}: {e.name}"}
                for e in self._graph._entities.values()
            ]
        )
        edges_js = json.dumps(
            [
                {
                    "from": r.source,
                    "to": r.target,
                    "label": r.type,
                    "arrows": "to",
                }
                for r in self._graph._relations
            ]
        )

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
  <style>
    body {{ margin: 0; overflow: hidden; }}
    #graph {{ width: 100vw; height: 100vh; }}
  </style>
</head>
<body>
  <div id="graph"></div>
  <script>
    var nodes = new vis.DataSet({nodes_js});
    var edges = new vis.DataSet({edges_js});
    var container = document.getElementById("graph");
    var data = {{ nodes: nodes, edges: edges }};
    var options = {{
      physics: {{ stabilization: true }},
      edges: {{ smooth: {{ type: "cubicBezier" }} }}
    }};
    new vis.Network(container, data, options);
  </script>
</body>
</html>"""
