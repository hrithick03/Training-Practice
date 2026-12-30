"""NovaMart returns process represented as a directed graph."""

NODES = {
    "A": "Start",
    "B": "Customer Return Request",
    "C": "Verify Order",
    "D": "Valid Order?",
    "E": "Reject Request",
    "F": "Within Return Window?",
    "G": "Inspect Product",
    "H": "Product Acceptable?",
    "I": "Arrange Pickup",
    "J": "Process Refund",
    "K": "Notify Customer",
    "L": "End",
}

# (source, destination, condition)
EDGES = [
    ("A", "B", "start"),
    ("B", "C", "request submitted"),
    ("C", "D", "order details checked"),
    ("D", "E", "No"),
    ("D", "F", "Yes"),
    ("F", "E", "No"),
    ("F", "G", "Yes"),
    ("G", "H", "inspection completed"),
    ("H", "E", "No"),
    ("H", "I", "Yes"),
    ("I", "J", "pickup arranged"),
    ("J", "K", "refund processed"),
    ("E", "L", "customer notified of rejection"),
    ("K", "L", "customer notified of completion"),
]

def print_graph():
    print("NOVAMART RETURNS PROCESS – GRAPH")
    print("=" * 42)

    print("\nNODES")
    for node_id, label in NODES.items():
        print(f"{node_id}: {label}")

    print("\nEDGES")
    for source, destination, condition in EDGES:
        print(f"{source} --[{condition}]--> {destination}")

def validate_graph():
    """Basic checks that all edges refer to declared nodes."""
    for source, destination, _ in EDGES:
        if source not in NODES or destination not in NODES:
            raise ValueError(f"Unknown node in edge: {source} -> {destination}")
    print("\nGraph validation: PASSED")

def print_mermaid():
    print("\nMERMAID FLOWCHART")
    print("```mermaid")
    print("flowchart TD")
    print("    A([Start]) --> B[Customer Return Request]")
    print("    B --> C[Verify Order]")
    print("    C --> D{Valid Order?}")
    print("    D -->|No| E[Reject Request]")
    print("    D -->|Yes| F{Within Return Window?}")
    print("    F -->|No| E")
    print("    F -->|Yes| G[Inspect Product]")
    print("    G --> H{Product Acceptable?}")
    print("    H -->|No| E")
    print("    H -->|Yes| I[Arrange Pickup]")
    print("    I --> J[Process Refund]")
    print("    J --> K[Notify Customer]")
    print("    E --> L([End])")
    print("    K --> L")
    print("```")

if __name__ == "__main__":
    print_graph()
    validate_graph()
    print_mermaid()
