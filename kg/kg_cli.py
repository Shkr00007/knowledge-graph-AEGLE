import json
from kg.subgraph_builder import build_subgraph

entity_id = input("Enter patient / encounter / claim ID: ").strip()
kg = build_subgraph(entity_id, depth=3)

print("\nGenerated Knowledge Graph:\n")
print(json.dumps(kg, indent=2))
