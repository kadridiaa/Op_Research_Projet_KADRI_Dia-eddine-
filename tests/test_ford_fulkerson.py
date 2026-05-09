import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.graph import ResidualGraph
from src.ford_fulkerson import ford_fulkerson


def build(arcs):
    g = ResidualGraph()
    for f, t, cap in arcs:
        g.add_arc(f, t, cap)
    return g


def test_basic():
    g = build([('s','1',10),('s','2',10),('1','3',10),('2','4',10),
               ('1','2',4),('3','4',8),('3','t',10),('4','t',10)])
    r = ford_fulkerson(g, 's', 't')
    assert r['max_flow'] == 20
    assert r['cut_capacity'] == 20
    assert r['max_flow'] == r['cut_capacity']

    
def test_linear():
    g = build([('s','a',5),('a','b',3),('b','t',8)])
    r = ford_fulkerson(g, 's', 't')
    assert r['max_flow'] == 3


def test_no_path():
    g = build([('s','a',10),('b','t',10)])
    r = ford_fulkerson(g, 's', 't')
    assert r['max_flow'] == 0
    assert r['min_cut'] == []


def test_single_arc():
    g = build([('s','t',7)])
    r = ford_fulkerson(g, 's', 't')
    assert r['max_flow'] == 7


def test_parallel_arcs():
    g = build([('s','t',3),('s','t',4)])
    r = ford_fulkerson(g, 's', 't')
    assert r['max_flow'] == 7


def test_mincut_is_bottleneck():
    g = build([('s','a',100),('s','b',100),('a','t',1),('b','t',1)])
    r = ford_fulkerson(g, 's', 't')
    assert r['max_flow'] == 2
    assert r['cut_capacity'] == 2
    assert set(r['min_cut']) == {('a','t'),('b','t')}


def test_assignment():
    g = ResidualGraph()
    for w in ['Peter','Paul','Mary']:
        g.add_arc('s', w, 1)
    g.add_arc('Peter','M',1); g.add_arc('Peter','D',1)
    g.add_arc('Paul', 'D',1); g.add_arc('Paul', 'N',1)
    g.add_arc('Mary', 'M',1); g.add_arc('Mary', 'B',1)
    for j in ['M','D','N','B']:
        g.add_arc(j,'t',1)
    r = ford_fulkerson(g, 's', 't')
    assert r['max_flow'] == 3


if __name__ == '__main__':
    tests = [test_basic, test_linear, test_no_path, test_single_arc,
             test_parallel_arcs, test_mincut_is_bottleneck, test_assignment]
    for t in tests:
        t()
        print(f'  ✓ {t.__name__}')
    print(f'\nAll {len(tests)} tests passed.')