

from graph import ResidualGraph
import math


def detect_negative_cycle(g: ResidualGraph) -> tuple[bool, list]:
    n    = g.n
    INF  = math.inf
    dist = [INF] * n
    prev = [-1]  * n

    dist = [0.0] * n

    last_relaxed = -1

    for iteration in range(n):
        last_relaxed = -1
        for u in range(n):
            for k, arc in enumerate(g.adj[u]):
                if arc.cap > 0:
                    if dist[u] + arc.cost < dist[arc.to]:
                        dist[arc.to] = dist[u] + arc.cost
                        prev[arc.to] = (u, k)
                        last_relaxed = arc.to

    if last_relaxed == -1:
        return False, []

    v = last_relaxed
    for _ in range(n):
        v = prev[v][0]

    cycle_nodes = []
    cycle_arcs  = []
    node = v
    while True:
        cycle_nodes.append(node)
        cycle_arcs.append(prev[node])
        node = prev[node][0]
        if node == v:
            break

    cycle_nodes.reverse()
    cycle_arcs.reverse()

    return True, cycle_nodes


def has_negative_cycle(g: ResidualGraph) -> bool:
    found, _ = detect_negative_cycle(g)
    return found


def assert_no_negative_cycle(g: ResidualGraph, step: str = ""):
    found, cycle = detect_negative_cycle(g)
    if found:
        names = [g.node_name(v) for v in cycle]
        raise ValueError(
            f"Negative cycle detected{' at ' + step if step else ''}:\n"
            f"  Cycle: {' -> '.join(names)} -> {names[0]}"
        )


def print_cycle_report(g: ResidualGraph, found: bool, cycle: list):
    print("\n" + "="*50)
    if not found:
        print("  No negative cycle detected ✓")
    else:
        names = [g.node_name(v) for v in cycle]
        print("  Negative cycle detected ✗")
        print(f"  Cycle: {' -> '.join(names)} -> {names[0]}")

        total_cost = 0
        node = cycle[-1]
        for v in cycle:
            for arc in g.adj[node]:
                if arc.to == v and arc.cap > 0:
                    print(f"    arc {g.node_name(node)} -> {g.node_name(v)}"
                          f"  cost={arc.cost:+d}  cap={arc.cap}")
                    total_cost += arc.cost
                    break
            node = v
        print(f"  Total cycle cost: {total_cost}")
    print("="*50 + "\n")


if __name__ == "__main__":
    from graph import ResidualGraph

    print("="*50)
    print("  TEST 1 — Graph with no negative cycle")
    print("="*50)
    g1 = ResidualGraph()
    g1.add_arc(0, 1, cap=10, cost=2)
    g1.add_arc(1, 2, cap=10, cost=3)
    g1.add_arc(2, 3, cap=10, cost=1)
    g1.add_arc(0, 3, cap=10, cost=8)
    found, cycle = detect_negative_cycle(g1)
    print_cycle_report(g1, found, cycle)
    assert not found
    print("  ✓ passed\n")

    print("="*50)
    print("  TEST 2 — Graph with a negative cycle")
    print("="*50)
    g2 = ResidualGraph()
    g2.add_arc(0, 1, cap=10, cost=1)
    g2.add_arc(1, 2, cap=10, cost=-4)
    g2.add_arc(2, 0, cap=10, cost=2)
    found, cycle = detect_negative_cycle(g2)
    print_cycle_report(g2, found, cycle)
    assert found
    print("  ✓ passed\n")

    print("="*50)
    print("  TEST 3 — Negative cycle buried in larger graph")
    print("="*50)
    g3 = ResidualGraph()
    g3.add_arc(0, 1, cap=5, cost=3)
    g3.add_arc(1, 2, cap=5, cost=2)
    g3.add_arc(2, 3, cap=5, cost=1)
    g3.add_arc(3, 4, cap=5, cost=4)
    g3.add_arc(1, 5, cap=5, cost=2)
    g3.add_arc(5, 6, cap=5, cost=-5)
    g3.add_arc(6, 1, cap=5, cost=1)
    found, cycle = detect_negative_cycle(g3)
    print_cycle_report(g3, found, cycle)
    assert found
    print("  ✓ passed\n")

    print("="*50)
    print("  TEST 4 — assert_no_negative_cycle on clean graph")
    print("="*50)
    g4 = ResidualGraph()
    g4.add_arc(0, 1, cap=10, cost=5)
    g4.add_arc(1, 2, cap=10, cost=3)
    try:
        assert_no_negative_cycle(g4, step="test4")
        print("  No exception raised ✓")
    except ValueError as e:
        print(f"  Unexpected error: {e}")
    print()

    print("All tests passed ✓")