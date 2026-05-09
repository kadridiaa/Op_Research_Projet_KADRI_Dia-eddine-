import math
from collections import deque
from graph import ResidualGraph
from negative_cycle import assert_no_negative_cycle


INF = math.inf


def _reconstruct(prev: list, source: int, sink: int) -> list:
    if prev[sink] is None:
        return []
    path = []
    node = sink
    while node != source:
        u, k = prev[node]
        path.append((u, k))
        node = u
    path.reverse()
    return path


def _bellman_ford(g: ResidualGraph, source: int, sink: int) -> tuple[list, list]:
    n    = g.n
    dist = [INF] * n
    prev = [None] * n
    dist[source] = 0

    for _ in range(n - 1):
        updated = False
        for u in range(n):
            if dist[u] == INF:
                continue
            for k, arc in enumerate(g.adj[u]):
                if arc.cap > 0 and dist[u] + arc.cost < dist[arc.to]:
                    dist[arc.to] = dist[u] + arc.cost
                    prev[arc.to] = (u, k)
                    updated = True
        if not updated:
            break

    return dist, prev


def min_cost_flow_bellman_ford(g: ResidualGraph, source, sink,
                                max_flow: int = INF) -> dict:
    s = g.get_node(source)
    t = g.get_node(sink)

    original_arcs = [(u, k)
                     for u in range(g.n)
                     for k, arc in enumerate(g.adj[u])
                     if arc.is_real]

    total_flow = 0
    total_cost = 0
    iterations = 0

    while total_flow < max_flow:
        dist, prev = _bellman_ford(g, s, t)

        if dist[t] == INF:
            break

        path = _reconstruct(prev, s, t)
        if not path:
            break

        bottleneck = min(g.adj[u][k].cap for u, k in path)
        bottleneck = min(bottleneck, max_flow - total_flow)

        g.augment(path, bottleneck)
        total_flow += bottleneck
        total_cost += bottleneck * dist[t]
        iterations += 1

        assert_no_negative_cycle(g, step=f"iteration {iterations}")

    flow_on_arcs = _extract_flows(g, original_arcs)

    return {
        'total_flow'   : total_flow,
        'total_cost'   : total_cost,
        'flow_on_arcs' : flow_on_arcs,
        'iterations'   : iterations,
        'method'       : 'Bellman-Ford',
    }


def _dijkstra(g: ResidualGraph, source: int,
              potential: list) -> tuple[list, list]:
    n             = g.n
    dist_reduced  = [INF] * n
    prev          = [None] * n
    visited       = [False] * n
    dist_reduced[source] = 0

    for _ in range(n):
        u = -1
        for v in range(n):
            if not visited[v] and dist_reduced[v] < INF:
                if u == -1 or dist_reduced[v] < dist_reduced[u]:
                    u = v
        if u == -1:
            break

        visited[u] = True
        for k, arc in enumerate(g.adj[u]):
            if arc.cap > 0:
                reduced = arc.cost + potential[u] - potential[arc.to]
                if dist_reduced[u] + reduced < dist_reduced[arc.to]:
                    dist_reduced[arc.to] = dist_reduced[u] + reduced
                    prev[arc.to] = (u, k)

    return dist_reduced, prev


def _init_potentials(g: ResidualGraph, source: int) -> list:
    dist, _ = _bellman_ford(g, source, -1)
    return [0 if d == INF else d for d in dist]


def min_cost_flow_dijkstra(g: ResidualGraph, source, sink,
                            max_flow: int = INF) -> dict:
    s = g.get_node(source)
    t = g.get_node(sink)

    original_arcs = [(u, k)
                     for u in range(g.n)
                     for k, arc in enumerate(g.adj[u])
                     if arc.is_real]

    potential = _init_potentials(g, s)

    total_flow = 0
    total_cost = 0
    iterations = 0

    while total_flow < max_flow:
        dist_reduced, prev = _dijkstra(g, s, potential)

        if dist_reduced[t] == INF:
            break

        path = _reconstruct(prev, s, t)
        if not path:
            break

        bottleneck = min(g.adj[u][k].cap for u, k in path)
        bottleneck = min(bottleneck, max_flow - total_flow)

        true_cost_path = dist_reduced[t] + potential[t] - potential[s]

        g.augment(path, bottleneck)
        total_flow += bottleneck
        total_cost += bottleneck * true_cost_path
        iterations += 1

        for v in range(g.n):
            if dist_reduced[v] < INF:
                potential[v] += dist_reduced[v]

        assert_no_negative_cycle(g, step=f"iteration {iterations}")

    flow_on_arcs = _extract_flows(g, original_arcs)

    return {
        'total_flow'   : total_flow,
        'total_cost'   : total_cost,
        'flow_on_arcs' : flow_on_arcs,
        'iterations'   : iterations,
        'method'       : 'Dijkstra + potentials',
    }


def _extract_flows(g: ResidualGraph, original_arcs: list) -> dict:
    flows = {}
    for u, k in original_arcs:
        arc  = g.adj[u][k]
        flow = g.adj[arc.to][arc.rev_index].cap
        if flow > 0:
            flows[(g.node_name(u), g.node_name(arc.to))] = flow
    return flows


def print_results(result: dict, source, sink):
    print("\n" + "="*55)
    print(f"  MIN COST FLOW  [{result['method']}]")
    print(f"  SOURCE: {source}  →  SINK: {sink}")
    print("="*55)
    print(f"  ► Total flow      : {result['total_flow']}")
    print(f"  ► Total cost      : {result['total_cost']}")
    print(f"  ► Iterations      : {result['iterations']}")
    print()
    print(f"  {'Arc':<25} {'Flow':>6}")
    print("  " + "-"*33)
    for (u, v), f in sorted(result['flow_on_arcs'].items()):
        print(f"  {str(u)+' → '+str(v):<25} {f:>6}")
    print("="*55 + "\n")


if __name__ == "__main__":
    from graph import ResidualGraph

    def _build_assignment():
        g = ResidualGraph()
        for w in ['Peter', 'Paul', 'Mary', 'John', 'Bob']:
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
        for j in ['M', 'D', 'N', 'B', 'O']:
            g.add_arc(j, 't', cap=1, cost=0)
        return g

    print("="*55)
    print("  TEST 1 — Simple graph, both methods")
    print("="*55)
    
    def _build_simple():
        g = ResidualGraph()
        g.add_arc('s', 'a', cap=5, cost=2)
        g.add_arc('s', 'b', cap=4, cost=1)
        g.add_arc('a', 't', cap=3, cost=3)
        g.add_arc('b', 't', cap=6, cost=2)
        g.add_arc('a', 'b', cap=2, cost=1)
        return g

    g_bf = _build_simple()
    g_dj = _build_simple()

    res_bf = min_cost_flow_bellman_ford(g_bf, 's', 't')
    res_dj = min_cost_flow_dijkstra(g_dj, 's', 't')

    print_results(res_bf, 's', 't')
    print_results(res_dj, 's', 't')

    assert res_bf['total_flow'] == res_dj['total_flow'], "Flow mismatch"
    assert res_bf['total_cost'] == res_dj['total_cost'], "Cost mismatch"
    print("  ✓ Both methods agree on flow and cost\n")

    print("="*55)
    print("  TEST 2 — Assignment graph from course")
    print("="*55)

    g_bf2 = _build_assignment()
    g_dj2 = _build_assignment()

    res_bf2 = min_cost_flow_bellman_ford(g_bf2, 's', 't')
    res_dj2 = min_cost_flow_dijkstra(g_dj2, 's', 't')

    print_results(res_bf2, 's', 't')
    print_results(res_dj2, 's', 't')

    assert res_bf2['total_flow'] == 5
    assert res_bf2['total_cost'] == res_dj2['total_cost']
    print("  ✓ Test 2 passed\n")

    print("="*55)
    print("  TEST 3 — Negative initial arc costs")
    print("="*55)

    def _build_negative_costs():
        g = ResidualGraph()
        g.add_arc(0, 1, cap=10, cost=-2)
        g.add_arc(0, 2, cap=10, cost= 3)
        g.add_arc(1, 3, cap=10, cost= 4)
        g.add_arc(2, 3, cap=10, cost= 1)
        return g

    g_bf3 = _build_negative_costs()
    g_dj3 = _build_negative_costs()

    res_bf3 = min_cost_flow_bellman_ford(g_bf3, 0, 3)
    res_dj3 = min_cost_flow_dijkstra(g_dj3, 0, 3)

    print_results(res_bf3, 0, 3)
    print_results(res_dj3, 0, 3)

    assert res_bf3['total_cost'] == res_dj3['total_cost'], \
        f"Cost mismatch: {res_bf3['total_cost']} vs {res_dj3['total_cost']}"
    print("  ✓ Test 3 passed\n")

    print("All tests passed ✓")