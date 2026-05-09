"""
utils.py
========
Graph loading from JSON and visual display helpers.
"""

import json
import os
from graph import ResidualGraph, build_graph_from_dict


def load_graph_from_json(filepath: str) -> tuple[ResidualGraph, dict]:
    """
    Load a graph from a JSON file.

    Expected format:
    {
        "nodes": ["s", "a", "b", "t"],
        "edges": [
            {"from": "s", "to": "a", "cap": 10, "cost": 2, "lower": 0},
            ...
        ],
        "source": "s",
        "sink":   "t"
    }
    """
    with open(filepath, 'r') as f:
        data = json.load(f)

    g = build_graph_from_dict(data['edges'])

    meta = {
        'source' : data.get('source', 0),
        'sink'   : data.get('sink',   1),
        'name'   : data.get('name',   os.path.basename(filepath)),
    }
    return g, meta


def save_graph_to_json(g: ResidualGraph, source, sink,
                       filepath: str, name: str = ""):
    """
    Serialize a ResidualGraph back to JSON (original arcs only).
    """
    edges = []
    for u in range(g.n):
        for k, arc in enumerate(g.adj[u]):
            if arc.is_real:
                rev = g.adj[arc.to][arc.rev_index]
                edges.append({
                    'from'  : g.node_name(u),
                    'to'    : g.node_name(arc.to),
                    'cap'   : arc.cap + rev.cap,
                    'cost'  : arc.cost,
                    'lower' : 0,
                })

    data = {
        'name'   : name or filepath,
        'source' : g.node_name(g.get_node(source)),
        'sink'   : g.node_name(g.get_node(sink)),
        'edges'  : edges,
    }
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Graph saved to {filepath}")


def print_flow_table(flow_on_arcs: dict, title: str = "Flow on arcs"):
    col = 30
    print(f"\n  {title}")
    print("  " + "─" * (col + 12))
    print(f"  {'Arc':<{col}} {'Flow':>6}")
    print("  " + "─" * (col + 12))
    for (u, v), f in sorted(flow_on_arcs.items()):
        label = f"{u} → {v}"
        print(f"  {label:<{col}} {f:>6}")
    print("  " + "─" * (col + 12))


def print_banner(title: str):
    w = max(len(title) + 4, 50)
    print("\n" + "═" * w)
    print(f"  {title}")
    print("═" * w)


def draw_graph_ascii(g: ResidualGraph, show_zero: bool = False):
    """
    Minimal ASCII representation of the residual graph.
    One line per arc with residual capacity > 0.
    """
    print_banner("Residual Graph")
    for u in range(g.n):
        name_u = g.node_name(u)
        arcs = [(arc, g.node_name(arc.to))
                for arc in g.adj[u]
                if show_zero or arc.cap > 0]
        if not arcs:
            continue
        for arc, name_v in arcs:
            direction = "→" if arc.is_real else "⤶"
            cost_str  = f"cost={arc.cost:+d}" if arc.cost != 0 else "cost= 0"
            print(f"  {name_u:>8} {direction} {name_v:<8}  "
                  f"cap={arc.cap:4d}  {cost_str}")
    print()