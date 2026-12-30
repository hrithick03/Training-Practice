# NovaMart Returns Process – Graph Project

This project models an e-commerce returns workflow as a directed graph using Mermaid and Python.

## Workflow
Start → Return Request → Verify Order → Check Return Window → Inspect Product → Arrange Pickup → Process Refund → Notify Customer → End.

Invalid orders, expired return windows, and unacceptable product conditions are rejected.

## Files
- `returns_flow.mmd` – Mermaid flowchart source.
- `returns_graph.py` – Python representation and graph validation.
- `requirements.txt` – No third-party dependencies required.

## Run
```bash
python returns_graph.py
```

The script prints the nodes, edges, and Mermaid diagram. It uses only Python's standard library.

## Customize
Edit the `NODES` and `EDGES` definitions in `returns_graph.py` or the Mermaid source in `returns_flow.mmd`.
