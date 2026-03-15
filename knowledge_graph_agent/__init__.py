"""knowledge-graph-agent — Give AI agents the ability to build, query, and reason over knowledge graphs."""

from knowledge_graph_agent.entity import Entity
from knowledge_graph_agent.relation import Relation
from knowledge_graph_agent.graph import KnowledgeGraph
from knowledge_graph_agent.extractor import EntityExtractor
from knowledge_graph_agent.query import GraphQuery
from knowledge_graph_agent.visualizer import GraphVisualizer
from knowledge_graph_agent.persistence import GraphStore

__all__ = [
    "Entity",
    "Relation",
    "KnowledgeGraph",
    "EntityExtractor",
    "GraphQuery",
    "GraphVisualizer",
    "GraphStore",
]

__version__ = "0.1.0"
