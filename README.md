# Op_Research_Projet

Implementation of flow algorithms: Ford-Fulkerson, Min Cost Flow (Bellman-Ford & Dijkstra), and negative cycle detection.

---

## Project structure

```
Op_Research_Projet/
├── main.py                        # Entry point — interactive CLI
├── src/
│   ├── graph.py                   # Residual graph data structure
│   ├── ford_fulkerson.py          # Max flow + min cut (Edmonds-Karp)
│   ├── min_cost_flow.py           # Min cost flow (BF + Dijkstra)
│   ├── negative_cycle.py          # Negative cycle detection
│   └── utils.py                   # JSON loader, display helpers
├── examples/
│   └── graphs/
│       └── assignment.json        # Example graph (course slides)
└── README.md
```

---

## Requirements

Python 3.10+. No external libraries required (no NetworkX, no scipy).

---

## How to run

There are three ways to test the project. The graphical interface is the recommended option.

---

### Option 1 — Graphical interface (recommended)

Simply open `gui.html` in any browser (Chrome, Firefox, Edge).

No installation needed. The interface lets you:
- choose an algorithm (Max Flow, Min Cost Flow, Negative Cycle)
- load a preset graph (classic 6-node, assignment, negative costs, negative cycle)
- define your own graph by adding arcs manually
- visualize the residual graph with highlighted flow arcs, min cut, and negative cycles
- compare Bellman-Ford vs Dijkstra results side by side

---

### Option 2 — Terminal: run all demos

```bash
python main.py --demo
```

Runs all four demo examples in sequence and prints results to the terminal.

### Interactive menu

```bash
python main.py
```

Choose an algorithm and a graph interactively from the terminal menu.

### Run on a JSON graph file

```bash
python main.py --file examples/graphs/assignment.json --algo mcf
```

`--algo` options: `ff` (Ford-Fulkerson), `mcf` (min cost flow), `neg` (negative cycle detection).

---

### Option 3 — Unit tests

Run each test file directly:

```bash
python tests/test_ford_fulkerson.py
python tests/test_min_cost_flow.py
python tests/test_negative_cycle.py
```

Or run individual modules (each contains its own built-in tests):

```bash
python src/ford_fulkerson.py
python src/min_cost_flow.py
python src/negative_cycle.py
```

---

## JSON graph format

```json
{
  "name":   "my graph",
  "source": "s",
  "sink":   "t",
  "edges": [
    {"from": "s", "to": "a", "cap": 10, "cost": 2, "lower": 0},
    {"from": "a", "to": "t", "cap":  8, "cost": 3}
  ]
}
```

`cost` and `lower` are optional (default 0).

---

## Algorithms

### 1. Ford-Fulkerson — Edmonds-Karp variant
- BFS to find augmenting paths → guaranteed O(VE²)
- Min cut extracted via final BFS reachability from source

### 2. Min Cost Flow

**2.1 Bellman-Ford**
Successive shortest augmenting paths. Bellman-Ford handles negative residual costs natively. O(n · m) per iteration.

**2.2 Dijkstra + potential renormalisation**
Johnson's technique: maintain a potential vector `h[]` so that all reduced costs stay ≥ 0 after each augmentation. Allows Dijkstra to replace Bellman-Ford for subsequent iterations.

Reduced cost: `c_r(u,v) = cost(u,v) + h[u] - h[v]`

### 3. Negative cycle detection
Modified Bellman-Ford: if relaxation is still possible after n−1 passes, a negative cycle exists. The cycle is extracted by backtracking predecessors n times from the last relaxed node.

Used as an optimality guard inside min cost flow after each augmentation.

---

## Residual graph data structure

Each original arc `(u → v, cap, cost)` generates two `Arc` objects:

```
adj[u][k]          : forward arc  — cap = upper - lower,  cost = +c
adj[v][rev_index]  : backward arc — cap = lower,          cost = -c
```

The two arcs reference each other via `rev_index`, enabling O(1) updates during augmentation:

```python
arc.cap     -= delta
reverse.cap += delta
```

Flow on an arc = capacity of its backward arc (accumulates pushed flow).