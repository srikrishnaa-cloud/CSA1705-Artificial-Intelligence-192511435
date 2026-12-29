"""
Unit tests for CSA1705 Assignment 1 search algorithms and Day-4 belief-state search.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from belief_state_search import run_day4_experiment
from hospital_graph import generate_hospital_graph, pick_goal_at_depth
from search_algorithms import bfs_search, iddfs_search, ucs_search


def test_start_equals_goal():
    g = generate_hospital_graph(100, branching_factor=3, seed=42)
    for fn in (bfs_search, ucs_search, lambda gr, s, t: iddfs_search(gr, s, t, max_depth=5)):
        res = fn(g, 0, 0)
        assert res.found is True
        assert res.path == [0]
        assert res.solution_depth == 0
        assert res.path_cost == 0


def test_reachable_goal_and_optimality():
    g = generate_hospital_graph(1000, branching_factor=3, seed=42)
    goal = pick_goal_at_depth(g, target_depth=6, seed=42)

    res_bfs = bfs_search(g, 0, goal)
    res_ucs = ucs_search(g, 0, goal)
    res_iddfs = iddfs_search(g, 0, goal, max_depth=8)

    for res in (res_bfs, res_ucs, res_iddfs):
        assert res.found is True
        assert res.path[0] == 0
        assert res.path[-1] == goal

    # UCS must achieve <= cost of BFS and IDDFS
    assert res_ucs.path_cost <= res_bfs.path_cost
    assert res_ucs.path_cost <= res_iddfs.path_cost
    # BFS and IDDFS both find minimum-edge-count paths
    assert res_bfs.solution_depth == res_iddfs.solution_depth


def test_unreachable_goal():
    g = generate_hospital_graph(1000, branching_factor=3, seed=42)
    for fn in (bfs_search, ucs_search, lambda gr, s, t: iddfs_search(gr, s, t, max_depth=6)):
        res = fn(g, 0, g.unreachable_node)
        assert res.found is False
        assert res.path == []
        assert res.solution_depth == -1


def test_day4_belief_search():
    results = run_day4_experiment(seed=42)
    assert len(results) == 6
    for r in results:
        assert r.found is True
        assert r.plan_length >= 0
