"""
graph.py - Residual Graph Data Structure
=========================================
Core data structure for all flow algorithms.

Design choice: Adjacency list with paired arc references.
Each arc (u->v) is stored alongside its reverse arc (v->u).
They reference each other via rev_index for O(1) updates.

Author: [NOM Prenom]
"""


class Arc:
    """
    Represents a directed arc in the residual graph.

    Attributes:
        to        : destination node
        cap       : residual capacity  (u(i,j) - f(i,j) for forward arcs)
        cost      : residual cost      (-c(i,j) for backward arcs)
        rev_index : index of the reverse arc in adj[to]
        is_real   : True if this is an original arc (not a residual backward arc)
    """
    __slots__ = ('to', 'cap', 'cost', 'rev_index', 'is_real')

    def __init__(self, to: int, cap: int, cost: int, rev_index: int, is_real: bool = True):
        self.to        = to
        self.cap       = cap
        self.cost      = cost
        self.rev_index = rev_index
        self.is_real   = is_real

    def __repr__(self):
        kind = "fwd" if self.is_real else "bwd"
        return f"Arc(to={self.to}, cap={self.cap}, cost={self.cost}, [{kind}])"


class ResidualGraph:
    """
    Residual graph represented as an adjacency list.

    Key design decisions (explained in rapport):
    --------------------------------------------
    1. Each original arc (u, v, cap, cost) generates TWO Arc objects:
         - forward arc  stored at adj[u][k]       : cap = upper_bound - lower_bound, cost = +c
         - backward arc stored at adj[v][rev_index]: cap = 0 (initially),            cost = -c
    2. Arc pairing: forward.rev_index points to the backward arc's position in adj[v],
       and vice versa. This allows O(1) residual update during augmentation:
           forward.cap  -= delta
           backward.cap += delta
    3. Lower bounds: handled via the transformation
           f'(i,j) = f(i,j) - l(i,j)
       so all effective capacities are non-negative from the start.
    4. Node indexing: nodes can be integers OR strings (mapped internally to ints).

    Complexity:
        Space  : O(n + m)
        AddArc : O(1)
        Augment along path: O(path_length)
    """

    def __init__(self, n: int = 0):
        """
        Args:
            n: number of nodes (nodes are labelled 0..n-1).
               Can be 0 if nodes are added dynamically via add_node().
        """
        self.n      = n
        self.adj    = [[] for _ in range(n)]   # adj[u] = list of Arc objects
        # For named nodes (string labels)
        self._name_to_id: dict = {}
        self._id_to_name: list = []

    # ------------------------------------------------------------------
    # Node management
    # ------------------------------------------------------------------

    def add_node(self, name=None) -> int:
        """Add a node and return its integer id."""
        node_id = self.n
        self.adj.append([])
        self.n += 1
        if name is not None:
            self._name_to_id[name] = node_id
            self._id_to_name.append(str(name))
        else:
            self._id_to_name.append(str(node_id))
        return node_id

    def get_node(self, name) -> int:
        """Return id for a named node, creating it if needed."""
        if isinstance(name, int):
            if name not in self._name_to_id:
                # ensure all nodes 0..name exist
                while self.n <= name:
                    self.add_node(self.n)
            return name
        if name not in self._name_to_id:
            return self.add_node(name)
        return self._name_to_id[name]

    def node_name(self, node_id: int) -> str:
        if node_id < len(self._id_to_name):
            return self._id_to_name[node_id]
        return str(node_id)

    # ------------------------------------------------------------------
    # Arc management
    # ------------------------------------------------------------------

    def add_arc(self, u, v, cap: int, cost: int = 0, lower: int = 0) -> tuple:
        """
        Add a directed arc u -> v with given capacity and cost.

        Args:
            u, v  : source / destination (int id or named node)
            cap   : upper bound capacity u(i,j)
            cost  : cost per unit of flow c(i,j)
            lower : lower bound l(i,j) — default 0

        Returns:
            (fwd_index, bwd_index) positions in adj[u] and adj[v]

        Residual logic:
            forward arc  cap = cap - lower  (remaining capacity)
            backward arc cap = lower        (flow already forced)
        """
        u = self.get_node(u)
        v = self.get_node(v)

        fwd_idx = len(self.adj[u])
        bwd_idx = len(self.adj[v])

        # Forward arc: u -> v
        self.adj[u].append(Arc(
            to=v,
            cap=cap - lower,
            cost=cost,
            rev_index=bwd_idx,
            is_real=True
        ))
        # Backward arc: v -> u  (residual, initially carries 'lower' units)
        self.adj[v].append(Arc(
            to=u,
            cap=lower,
            cost=-cost,
            rev_index=fwd_idx,
            is_real=False
        ))

        return fwd_idx, bwd_idx

    def add_undirected_arc(self, u, v, cap: int, cost: int = 0):
        """Add an undirected edge as two directed arcs."""
        self.add_arc(u, v, cap, cost)
        self.add_arc(v, u, cap, cost)

    # ------------------------------------------------------------------
    # Flow augmentation
    # ------------------------------------------------------------------

    def augment(self, path: list, delta: int = None) -> int:
        """
        Push flow along a path.

        Args:
            path  : list of (node, arc_index) pairs representing the path.
                    path[i] = (u, k) means we use adj[u][k].
            delta : flow to push. If None, use the bottleneck capacity.

        Returns:
            The amount of flow pushed (bottleneck).
        """
        if delta is None:
            delta = min(self.adj[u][k].cap for u, k in path)

        for u, k in path:
            arc     = self.adj[u][k]
            rev_arc = self.adj[arc.to][arc.rev_index]
            arc.cap     -= delta
            rev_arc.cap += delta

        return delta

    # ------------------------------------------------------------------
    # Utility / inspection
    # ------------------------------------------------------------------

    def get_flow_on_arc(self, u, arc_index: int) -> int:
        """
        Return the current flow on original arc adj[u][arc_index].
        Flow = initial_cap - remaining_cap, recovered via the backward arc.
        """
        arc     = self.adj[u][arc_index]
        rev_arc = self.adj[arc.to][arc.rev_index]
        # rev_arc.cap holds the flow that has been pushed (starts at lower=0)
        return rev_arc.cap

    def copy(self) -> 'ResidualGraph':
        """Return a deep copy of the graph (useful for running multiple algos)."""
        import copy
        return copy.deepcopy(self)

    def display(self, show_zero_cap: bool = False):
        """Pretty-print the residual graph."""
        print(f"\n{'='*50}")
        print(f"  Residual Graph  ({self.n} nodes)")
        print(f"{'='*50}")
        for u in range(self.n):
            name_u = self.node_name(u)
            for arc in self.adj[u]:
                if not show_zero_cap and arc.cap == 0:
                    continue
                name_v = self.node_name(arc.to)
                kind   = "→" if arc.is_real else "⤶"
                print(f"  {name_u} {kind} {name_v} | cap={arc.cap:4d} | cost={arc.cost:+4d}")
        print(f"{'='*50}\n")

    def __repr__(self):
        return f"ResidualGraph(n={self.n}, arcs={sum(len(a) for a in self.adj)})"


# ------------------------------------------------------------------
# Factory helpers — build common test graphs quickly
# ------------------------------------------------------------------

def build_graph_from_dict(edges: list, n: int = None) -> 'ResidualGraph':
    """
    Build a ResidualGraph from a list of edge dicts.

    Each edge dict:
        {'from': u, 'to': v, 'cap': c, 'cost': w, 'lower': l}
        'cost' and 'lower' are optional (default 0).

    Example:
        edges = [
            {'from': 'A', 'to': 'B', 'cap': 10, 'cost': 2},
            {'from': 'A', 'to': 'C', 'cap': 5},
        ]
    """
    g = ResidualGraph(n=0 if n is None else n)
    for e in edges:
        g.add_arc(
            u=e['from'],
            v=e['to'],
            cap=e['cap'],
            cost=e.get('cost', 0),
            lower=e.get('lower', 0)
        )
    return g


def build_graph_from_matrix(cap_matrix: list, cost_matrix: list = None) -> 'ResidualGraph':
    """
    Build from adjacency matrices.
    cap_matrix[i][j] > 0 means arc i->j exists with that capacity.
    """
    n = len(cap_matrix)
    g = ResidualGraph(n=n)
    for i in range(n):
        for j in range(n):
            if cap_matrix[i][j] > 0:
                cost = cost_matrix[i][j] if cost_matrix else 0
                g.add_arc(i, j, cap_matrix[i][j], cost)
    return g


# ------------------------------------------------------------------
# Quick self-test
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("=== Test 1: Simple graph with named nodes ===")
    g = ResidualGraph()
    g.add_arc('A', 'B', cap=10, cost=2)
    g.add_arc('A', 'C', cap=5,  cost=3)
    g.add_arc('B', 'C', cap=7,  cost=1)
    g.add_arc('C', 'D', cap=8,  cost=4)
    g.display(show_zero_cap=True)

    print("=== Test 2: Graph from dict ===")
    edges = [
        {'from': 0, 'to': 1, 'cap': 15, 'cost': 1},
        {'from': 0, 'to': 2, 'cap': 10, 'cost': 2},
        {'from': 1, 'to': 3, 'cap': 12, 'cost': 3},
        {'from': 2, 'to': 3, 'cap': 10, 'cost': 1},
    ]
    g2 = build_graph_from_dict(edges)
    g2.display(show_zero_cap=True)
    print("Graph repr:", g2)