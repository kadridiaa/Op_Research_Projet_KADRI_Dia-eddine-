import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.graph import ResidualGraph
from src.negative_cycle import detect_negative_cycle, has_negative_cycle, assert_no_negative_cycle


def test_no_cycle_linear():
    g = ResidualGraph()
    g.add_arc(0,1,cap=5,cost=2)
    g.add_arc(1,2,cap=5,cost=3)
    g.add_arc(2,3,cap=5,cost=1)
    found, _ = detect_negative_cycle(g)
    assert not found


def test_no_cycle_positive_loop():
    g = ResidualGraph()
    g.add_arc('A','B',cap=5,cost=1)
    g.add_arc('B','C',cap=5,cost=2)
    g.add_arc('C','A',cap=5,cost=3)   # cycle cost = 6 > 0
    found, _ = detect_negative_cycle(g)
    assert not found


def test_simple_negative_cycle():
    g = ResidualGraph()
    g.add_arc('A','B',cap=10,cost=1)
    g.add_arc('B','C',cap=10,cost=-4)
    g.add_arc('C','A',cap=10,cost=2)   # total = -1
    found, cycle = detect_negative_cycle(g)
    assert found
    assert len(cycle) > 0


def test_cycle_buried_in_larger_graph():
    g = ResidualGraph()
    g.add_arc(0,1,cap=5,cost=3)
    g.add_arc(1,2,cap=5,cost=2)
    g.add_arc(2,3,cap=5,cost=1)
    g.add_arc(1,4,cap=5,cost=2)
    g.add_arc(4,5,cap=5,cost=-5)
    g.add_arc(5,1,cap=5,cost=1)   # cycle 1->4->5->1 cost = -2
    found, cycle = detect_negative_cycle(g)
    assert found


def test_zero_capacity_arcs_ignored():
    g = ResidualGraph()
    g.add_arc('s','a',cap=0,cost=1)
    g.add_arc('a','b',cap=0,cost=-5)
    g.add_arc('b','s',cap=0,cost=2)
    found, _ = detect_negative_cycle(g)
    assert not found


def test_assert_raises_on_negative_cycle():
    g = ResidualGraph()
    g.add_arc(0,1,cap=5,cost=1)
    g.add_arc(1,2,cap=5,cost=-4)
    g.add_arc(2,0,cap=5,cost=2)
    raised = False
    try:
        assert_no_negative_cycle(g)
    except ValueError:
        raised = True
    assert raised


def test_assert_passes_on_clean_graph():
    g = ResidualGraph()
    g.add_arc(0,1,cap=10,cost=5)
    g.add_arc(1,2,cap=10,cost=3)
    assert_no_negative_cycle(g)


def test_has_negative_cycle_helper():
    g1 = ResidualGraph()
    g1.add_arc('x','y',cap=5,cost=1)
    g1.add_arc('y','z',cap=5,cost=-3)
    g1.add_arc('z','x',cap=5,cost=1)
    assert has_negative_cycle(g1)

    g2 = ResidualGraph()
    g2.add_arc('x','y',cap=5,cost=2)
    g2.add_arc('y','z',cap=5,cost=1)
    assert not has_negative_cycle(g2)


if __name__ == '__main__':
    tests = [
        test_no_cycle_linear,
        test_no_cycle_positive_loop,
        test_simple_negative_cycle,
        test_cycle_buried_in_larger_graph,
        test_zero_capacity_arcs_ignored,
        test_assert_raises_on_negative_cycle,
        test_assert_passes_on_clean_graph,
        test_has_negative_cycle_helper,
    ]
    for t in tests:
        t()
        print(f'  ✓ {t.__name__}')
    print(f'\nAll {len(tests)} tests passed.')