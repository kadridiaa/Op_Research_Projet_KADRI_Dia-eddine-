"""
main.py
=======
Interactive CLI for all flow algorithms.

Usage:
    python main.py                  — interactive menu
    python main.py --file graph.json
    python main.py --demo           — run all demo examples
"""

import sys
import os
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.graph import ResidualGraph, build_graph_from_dict
from src.ford_fulkerson import ford_fulkerson
from src.ford_fulkerson import print_results as ff_print
from src.min_cost_flow import (
    min_cost_flow_bellman_ford,
    min_cost_flow_dijkstra,
    print_results as mcf_print,
)
from src.negative_cycle import detect_negative_cycle, print_cycle_report
from src.utils import (
    load_graph_from_json,
    print_banner,
    draw_graph_ascii,
)


# ─────────────────────────────────────────────────────────────────────
# Demo graphs
# ─────────────────────────────────────────────────────────────────────

def _graph_course_maxflow():
    """Classic 6-node max flow graph."""
    g = ResidualGraph()
    g.add_arc('s', '1', cap=10)
    g.add_arc('s', '2', cap=10)
    g.add_arc('1', '3', cap=10)
    g.add_arc('2', '4', cap=10)
    g.add_arc('1', '2', cap=4)
    g.add_arc('3', '4', cap=8)
    g.add_arc('3', 't', cap=10)
    g.add_arc('4', 't', cap=10)
    return g, 's', 't'


def _graph_assignment_costs():
    """Assignment with costs from course slides."""
    g = ResidualGraph()
    workers = ['Peter', 'Paul', 'Mary', 'John', 'Bob']
    jobs    = ['M', 'D', 'N', 'B', 'O']
    for w in workers:
        g.add_arc('s', w, cap=1, cost=0)
    g.add_arc('Peter', 'M', cap=1, cost=1)
    g.add_arc('Peter', 'D', cap=1, cost=4)
    g.add_arc('Paul',  'D', cap=1, cost=1)
    g.add_arc('Paul',  'N', cap=1, cost=3)
    g.add_arc('Mary',  'M', cap=1, cost=4)
    g.add_arc('Mary',  'B', cap=1, cost=1)
    g.add_arc('John',  'N', cap=1, cost=3)
    g.add_arc('John',  'O', cap=1, cost=1)
    g.add_arc('Bob',   'B', cap=1, cost=1)
    g.add_arc('Bob',   'O', cap=1, cost=1)
    for j in jobs:
        g.add_arc(j, 't', cap=1, cost=0)
    return g, 's', 't'


def _graph_negative_costs():
    """Graph with negative arc costs (requires Bellman-Ford init)."""
    g = ResidualGraph()
    g.add_arc('s', 'a', cap=10, cost=-2)
    g.add_arc('s', 'b', cap=10, cost= 3)
    g.add_arc('a', 't', cap=10, cost= 4)
    g.add_arc('b', 't', cap=10, cost= 1)
    g.add_arc('a', 'b', cap= 5, cost= 2)
    return g, 's', 't'


def _graph_negative_cycle():
    """Graph that contains a negative cycle."""
    g = ResidualGraph()
    g.add_arc(0, 1, cap=10, cost= 1)
    g.add_arc(1, 2, cap=10, cost=-4)
    g.add_arc(2, 0, cap=10, cost= 2)
    g.add_arc(0, 3, cap=10, cost= 5)
    return g, 0, 3


DEMOS = {
    '1': ('Max flow — 6-node graph',         _graph_course_maxflow,    'ff'),
    '2': ('Min cost flow — assignment',       _graph_assignment_costs,  'mcf'),
    '3': ('Min cost flow — negative costs',   _graph_negative_costs,    'mcf'),
    '4': ('Negative cycle detection',         _graph_negative_cycle,    'neg'),
}


# ─────────────────────────────────────────────────────────────────────
# Algorithm runners
# ─────────────────────────────────────────────────────────────────────

def run_ford_fulkerson(g: ResidualGraph, source, sink):
    print_banner(f"Ford-Fulkerson  (Edmonds-Karp)  |  {source} → {sink}")
    draw_graph_ascii(g)
    result = ford_fulkerson(g, source, sink)
    ff_print(result, source, sink)
    return result


def run_min_cost_flow(g: ResidualGraph, source, sink):
    print_banner(f"Min Cost Flow  |  {source} → {sink}")
    draw_graph_ascii(g)

    import copy
    g_bf = copy.deepcopy(g)
    g_dj = copy.deepcopy(g)

    print("\n  --- Method 1: Bellman-Ford ---")
    res_bf = min_cost_flow_bellman_ford(g_bf, source, sink)
    mcf_print(res_bf, source, sink)

    print("\n  --- Method 2: Dijkstra + potential renormalisation ---")
    res_dj = min_cost_flow_dijkstra(g_dj, source, sink)
    mcf_print(res_dj, source, sink)

    if res_bf['total_cost'] == res_dj['total_cost']:
        print(f"  ✓ Both methods agree: cost = {res_bf['total_cost']}, "
              f"flow = {res_bf['total_flow']}\n")
    else:
        print(f"  ✗ Methods disagree: BF cost={res_bf['total_cost']}  "
              f"DJ cost={res_dj['total_cost']}\n")

    return res_bf, res_dj


def run_negative_cycle(g: ResidualGraph, *_):
    print_banner("Negative Cycle Detection")
    draw_graph_ascii(g, show_zero=True)
    found, cycle = detect_negative_cycle(g)
    print_cycle_report(g, found, cycle)
    return found, cycle


# ─────────────────────────────────────────────────────────────────────
# Interactive menu
# ─────────────────────────────────────────────────────────────────────

def interactive_menu():
    print_banner("Operations Research — Flow Algorithms")
    print("  Choose an option:\n")
    print("  [1] Run all demo examples")
    print("  [2] Ford-Fulkerson (max flow + min cut)")
    print("  [3] Min cost flow (Bellman-Ford vs Dijkstra)")
    print("  [4] Negative cycle detection")
    print("  [5] Load graph from JSON file")
    print("  [q] Quit\n")

    choice = input("  → ").strip().lower()

    if choice == '1':
        run_all_demos()

    elif choice == '2':
        g, s, t = _graph_course_maxflow()
        run_ford_fulkerson(g, s, t)

    elif choice == '3':
        print("\n  Choose demo graph:")
        print("  [1] Assignment with costs")
        print("  [2] Graph with negative arc costs")
        sub = input("  → ").strip()
        if sub == '1':
            g, s, t = _graph_assignment_costs()
        else:
            g, s, t = _graph_negative_costs()
        run_min_cost_flow(g, s, t)

    elif choice == '4':
        print("\n  [1] Clean graph (no cycle)")
        print("  [2] Graph with negative cycle")
        sub = input("  → ").strip()
        if sub == '2':
            g, s, t = _graph_negative_cycle()
        else:
            g = ResidualGraph()
            g.add_arc(0, 1, cap=5, cost=2)
            g.add_arc(1, 2, cap=5, cost=3)
            g.add_arc(2, 3, cap=5, cost=1)
            s, t = 0, 3
        run_negative_cycle(g, s, t)

    elif choice == '5':
        path = input("  JSON file path: ").strip()
        if not os.path.exists(path):
            print(f"  File not found: {path}")
            return
        g, meta = load_graph_from_json(path)
        s, t = meta['source'], meta['sink']
        print(f"\n  Loaded: {meta['name']}  ({g.n} nodes)")
        print("  [1] Ford-Fulkerson   [2] Min cost flow   [3] Neg cycle")
        sub = input("  → ").strip()
        if sub == '1':
            run_ford_fulkerson(g, s, t)
        elif sub == '2':
            run_min_cost_flow(g, s, t)
        elif sub == '3':
            run_negative_cycle(g, s, t)

    elif choice == 'q':
        print("  Bye.\n")
        sys.exit(0)

    else:
        print("  Invalid choice.")


def run_all_demos():
    print_banner("Running all demo examples")
    for key, (label, builder, kind) in DEMOS.items():
        print(f"\n{'─'*55}")
        print(f"  Demo {key}: {label}")
        print(f"{'─'*55}")
        g, s, t = builder()
        if kind == 'ff':
            run_ford_fulkerson(g, s, t)
        elif kind == 'mcf':
            run_min_cost_flow(g, s, t)
        elif kind == 'neg':
            run_negative_cycle(g, s, t)


# ─────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────

def parse_args():
    parser = argparse.ArgumentParser(
        description='Flow algorithms: Ford-Fulkerson, Min Cost Flow, Neg Cycle'
    )
    parser.add_argument('--demo',  action='store_true',
                        help='Run all demo examples and exit')
    parser.add_argument('--file',  type=str,
                        help='Path to a JSON graph file')
    parser.add_argument('--algo',  type=str,
                        choices=['ff', 'mcf', 'neg'],
                        help='Algorithm to run with --file')
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if args.demo:
        run_all_demos()
        sys.exit(0)

    if args.file:
        if not os.path.exists(args.file):
            print(f"File not found: {args.file}")
            sys.exit(1)
        g, meta = load_graph_from_json(args.file)
        s, t = meta['source'], meta['sink']
        algo = args.algo or 'ff'
        if algo == 'ff':
            run_ford_fulkerson(g, s, t)
        elif algo == 'mcf':
            run_min_cost_flow(g, s, t)
        elif algo == 'neg':
            run_negative_cycle(g, s, t)
        sys.exit(0)

    while True:
        interactive_menu()
        print()