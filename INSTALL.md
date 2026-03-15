# Installation

## Prerequisites

- Python 3.9 or higher
- pip

## Install Dependencies

```bash
cd knowledge-graph-agent
pip install -r requirements.txt
```

## Verify Installation

```bash
python -c "from knowledge_graph_agent import KnowledgeGraph; print('Installation successful')"
```

## Development Setup

For development, it is recommended to use a virtual environment:

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows

pip install -r requirements.txt
```

## Running Examples

```bash
python examples/build_graph.py
python examples/query_graph.py
```
