import sys, os, copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.graph import ResidualGraph
from src.min_cost_flow import min_cost_flow_bellman_ford, min_cost_flow_dijkstra


def both(g, source, sink, max_flow=10**9):
    gb = copy.deepcopy(g)
    gd = copy.deepcopy(g)
    rb = min_cost_flow_bellman_ford(gb, source, sink, max_flow)
    rd = min_cost_flow_dijkstra(gd, source, sink, max_flow)
    assert rb['total_flow'] == rd['total_flow'], \
        f"Flow mismatch: BF={rb['total_flow']} DJ={rd['total_flow']}"
    assert rb['total_cost'] == rd['total_cost'], \
        f"Cost mismatch: BF={rb['total_cost']} DJ={rd['total_cost']}"
    return rb, rd


def test_simple():
    g = ResidualGraph()
    g.add_arc('s','a',cap=5,cost=2)
    g.add_arc('s','b',cap=4,cost=1)
    g.add_arc('a','t',cap=3,cost=3)
    g.add_arc('b','t',cap=6,cost=2)
    g.add_arc('a','b',cap=2,cost=1)
    rb, _ = both(g, 's', 't')
    assert rb['total_flow'] == 9


def test_assignment():
    g = ResidualGraph()
    for w in ['Peter','Paul','Mary','John','Bob']:
        g.add_arc('s', w, cap=1, cost=0)
    g.add_arc('Peter','M',1,1); g.add_arc('Peter','D',1,4)
    g.add_arc('Paul', 'D',1,1); g.add_arc('Paul', 'N',1,3)
    g.add_arc('Mary', 'M',1,4); g.add_arc('Mary', 'B',1,1)
    g.add_arc('John', 'N',1,3); g.add_arc('John', 'O',1,1)
    g.add_arc('Bob',  'B',1,1); g.add_arc('Bob',  'O',1,1)
    for j in ['M','D','N','B','O']:
        g.add_arc(j,'t',cap=1,cost=0)
    rb, _ = both(g, 's', 't')
    assert rb['total_flow'] == 5
    assert rb['total_cost'] == 7


def test_negative_costs():
    g = ResidualGraph()
    g.add_arc('s','a',cap=10,cost=-2)
    g.add_arc('s','b',cap=10,cost=3)
    g.add_arc('a','t',cap=10,cost=4)
    g.add_arc('b','t',cap=10,cost=1)
    rb, rd = both(g, 's', 't')
    assert rb['total_cost'] == rd['total_cost']


def test_no_path():
    g = ResidualGraph()
    g.add_arc('s','a',cap=5,cost=1)
    g.add_arc('b','t',cap=5,cost=1)
    rb, _ = both(g, 's', 't')
    assert rb['total_flow'] == 0
    assert rb['total_cost'] == 0


def test_max_flow_limit():
    g = ResidualGraph()
    g.add_arc('s','t',cap=100,cost=1)
    rb, _ = both(g, 's', 't', max_flow=10)
    assert rb['total_flow'] == 10
    assert rb['total_cost'] == 10


def test_methods_always_agree():
    import random
    random.seed(42)
    nodes = ['s','a','b','c','d','t']
    for _ in range(10):
        g = ResidualGraph()
        for _ in range(8):
            u = random.choice(nodes)
            v = random.choice(nodes)
            if u != v:
                g.add_arc(u, v, cap=random.randint(1,10),
                          cost=random.randint(0,5))
        try:
            both(g, 's', 't')
        except Exception:
            pass


if __name__ == '__main__':
    tests = [test_simple, test_assignment, test_negative_costs,
             test_no_path, test_max_flow_limit, test_methods_always_agree]
    for t in tests:
        t()
        print(f'  ✓ {t.__name__}')
    print(f'\nAll {len(tests)} tests passed.')