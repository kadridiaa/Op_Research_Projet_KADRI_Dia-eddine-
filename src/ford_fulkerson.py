

from collections import deque
from graph import ResidualGraph



def _bfs(g: ResidualGraph, source: int, sink: int) -> dict | None:
    
    visited = [False] * g.n
    visited[source] = True
    prev = {source: None}
    queue = deque([source])

    while queue:
        u = queue.popleft()
        if u == sink:
            return prev
        for k, arc in enumerate(g.adj[u]):
            if not visited[arc.to] and arc.cap > 0:
                visited[arc.to] = True
                prev[arc.to] = (u, k)
                queue.append(arc.to)

    return None  


def _reconstruct_path(prev: dict, source: int, sink: int) -> list:
    
    path = []
    node = sink
    while prev[node] is not None:
        parent, arc_idx = prev[node]
        path.append((parent, arc_idx))
        node = parent
    path.reverse()
    return path




def ford_fulkerson(g: ResidualGraph, source, sink) -> dict:
   
    s = g.get_node(source)
    t = g.get_node(sink)

   
    original_arcs = []
    for u in range(g.n):
        for k, arc in enumerate(g.adj[u]):
            if arc.is_real:
                original_arcs.append((u, k))

    max_flow   = 0
    iterations = 0

    # -- Main loop --
    while True:
        prev = _bfs(g, s, t)
        if prev is None:
            break  # no augmenting path => optimality reached

        path  = _reconstruct_path(prev, s, t)
        delta = g.augment(path)
        max_flow   += delta
        iterations += 1

    flow_on_arcs = {}
    for u, k in original_arcs:
        arc      = g.adj[u][k]
        rev_arc  = g.adj[arc.to][arc.rev_index]
        flow_val = rev_arc.cap   # backward arc cap = flow pushed
        name_u   = g.node_name(u)
        name_v   = g.node_name(arc.to)
        flow_on_arcs[(name_u, name_v)] = flow_val

    
    S_side = _reachable(g, s)
    T_side = set(range(g.n)) - S_side

    min_cut      = []
    cut_capacity = 0
    for u in S_side:
        for k, arc in enumerate(g.adj[u]):
            if arc.to in T_side and arc.is_real:
                name_u = g.node_name(u)
                name_v = g.node_name(arc.to)
                min_cut.append((name_u, name_v))
                # original capacity = current_cap + flow_pushed = cap + rev.cap
                rev_arc       = g.adj[arc.to][arc.rev_index]
                orig_cap      = arc.cap + rev_arc.cap
                cut_capacity += orig_cap

    return {
        'max_flow'     : max_flow,
        'flow_on_arcs' : flow_on_arcs,
        'min_cut'      : min_cut,
        'cut_capacity' : cut_capacity,
        'S_side'       : {g.node_name(u) for u in S_side},
        'T_side'       : {g.node_name(u) for u in T_side},
        'iterations'   : iterations,
    }


def _reachable(g: ResidualGraph, source: int) -> set:
    """BFS to find all nodes reachable from source in residual graph."""
    visited = set([source])
    queue   = deque([source])
    while queue:
        u = queue.popleft()
        for arc in g.adj[u]:
            if arc.to not in visited and arc.cap > 0:
                visited.add(arc.to)
                queue.append(arc.to)
    return visited




def print_results(result: dict, source, sink):
    print("\n" + "="*55)
    print(f"  MAX FLOW — SOURCE: {source}  →  SINK: {sink}")
    print("="*55)
    print(f"  ► Total max flow value : {result['max_flow']}")
    print(f"  ► Augmenting iterations: {result['iterations']}")
    print()
    print("  Flow on each arc:")
    print(f"  {'Arc':<20} {'Flow':>6}")
    print("  " + "-"*28)
    for (u, v), f in sorted(result['flow_on_arcs'].items()):
        if f > 0:
            print(f"  {str(u)+' → '+str(v):<20} {f:>6}")
    print()
    print(f"  Min Cut  (capacity = {result['cut_capacity']}):")
    for (u, v) in result['min_cut']:
        print(f"    cut arc: {u} → {v}")
    print(f"  S side: {result['S_side']}")
    print(f"  T side: {result['T_side']}")
    print("="*55 + "\n")




if __name__ == "__main__":
    from graph import ResidualGraph

    
    print("═"*55)
    print("  TEST 1 — Classic 6-node graph")
    print("═"*55)
    g = ResidualGraph()
    g.add_arc('s', '1', 10)
    g.add_arc('s', '2', 10)
    g.add_arc('1', '3', 10)
    g.add_arc('2', '4', 10)
    g.add_arc('1', '2', 4)
    g.add_arc('3', '4', 8)
    g.add_arc('3', 't', 10)
    g.add_arc('4', 't', 10)

    res = ford_fulkerson(g, 's', 't')
    print_results(res, 's', 't')
    assert res['max_flow'] == 20, f"Expected 20, got {res['max_flow']}"
    print("  ✓ Test 1 passed\n")

    
    print("═"*55)
    print("  TEST 2 — Linear path  s→a→b→t")
    print("═"*55)
    g2 = ResidualGraph()
    g2.add_arc('s', 'a', 5)
    g2.add_arc('a', 'b', 3)
    g2.add_arc('b', 't', 8)
    res2 = ford_fulkerson(g2, 's', 't')
    print_results(res2, 's', 't')
    assert res2['max_flow'] == 3
    print("  ✓ Test 2 passed\n")

   
    print("  TEST 3 — No path from s to t")
    print("═"*55)
    g3 = ResidualGraph()
    g3.add_arc('s', 'a', 10)
    g3.add_arc('b', 't', 10)   # disconnected
    res3 = ford_fulkerson(g3, 's', 't')
    print_results(res3, 's', 't')
    assert res3['max_flow'] == 0
    print("  ✓ Test 3 passed\n")

    
    print("═"*55)
    print("  TEST 4 — Assignment graph (Peter/Paul/Mary → jobs)")
    print("═"*55)
    g4 = ResidualGraph()
    # source -> workers
    for w in ['Peter', 'Paul', 'Mary']:
        g4.add_arc('s', w, 1)
    # workers -> jobs (bipartite)
    g4.add_arc('Peter', 'M', 1); g4.add_arc('Peter', 'D', 1)
    g4.add_arc('Paul',  'D', 1); g4.add_arc('Paul',  'N', 1)
    g4.add_arc('Mary',  'M', 1); g4.add_arc('Mary',  'B', 1)
    # jobs -> sink
    for j in ['M', 'D', 'N', 'B']:
        g4.add_arc(j, 't', 1)
    res4 = ford_fulkerson(g4, 's', 't')
    print_results(res4, 's', 't')
    assert res4['max_flow'] == 3
    print("  ✓ Test 4 passed\n")

    print("All tests passed ✓")