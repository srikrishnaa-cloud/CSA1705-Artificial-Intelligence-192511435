"""
Uninformed Search Algorithms for CSA1705 Assignment 1.

Implements three meaningfully different uninformed search strategies:
1. Breadth-First Search (BFS) - Iterative, FIFO queue-based graph search.
2. Uniform-Cost Search (UCS) - Iterative, min-heap priority-queue graph search.
3. Iterative Deepening Depth-First Search (IDDFS) - Recursive Depth-Limited Search (DLS)
   with path-based cycle checking.

Each algorithm records exact instrumentation metrics:
- nodes_generated
- nodes_expanded
- max_frontier_size
- solution_depth
- path_cost
- execution_time_sec
"""

from __future__ import annotations

import heapq
import sys
import time
from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from hospital_graph import HospitalGraph

# Ensure recursion limit accommodates deep searches if needed
sys.setrecursionlimit(max(sys.getrecursionlimit(), 10000))


@dataclass
class SearchResult:
    algorithm: str
    found: bool
    path: List[int]
    solution_depth: int
    path_cost: int
    nodes_generated: int
    nodes_expanded: int
    max_frontier_size: int
    execution_time_sec: float


def _reconstruct_path(parent: Dict[int, Optional[int]], goal: int) -> List[int]:
    path: List[int] = []
    cur: Optional[int] = goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


def _compute_path_cost(graph: HospitalGraph, path: List[int]) -> int:
    if len(path) <= 1:
        return 0
    total = 0
    for u, v in zip(path[:-1], path[1:]):
        # Pick minimum-weight edge if multiple existed (though generator prevents parallel edges)
        best_w = min(w for nbr, w in graph.adj[u] if nbr == v)
        total += best_w
    return total


def bfs_search(graph: HospitalGraph, start: int, goal: int) -> SearchResult:
    """
    Iterative Breadth-First Search (FIFO Queue, early goal test on generation).
    Optimal for minimum number of edges (unit step cost), not general weighted cost.
    """
    t0 = time.perf_counter()

    if start == goal:
        return SearchResult(
            algorithm="BFS",
            found=True,
            path=[start],
            solution_depth=0,
            path_cost=0,
            nodes_generated=1,
            nodes_expanded=0,
            max_frontier_size=1,
            execution_time_sec=time.perf_counter() - t0,
        )

    frontier: deque[int] = deque([start])
    explored: Set[int] = {start}
    parent: Dict[int, Optional[int]] = {start: None}

    nodes_generated = 1
    nodes_expanded = 0
    max_frontier_size = 1

    while frontier:
        if len(frontier) > max_frontier_size:
            max_frontier_size = len(frontier)

        current = frontier.popleft()
        nodes_expanded += 1

        for neighbor, _weight in graph.adj[current]:
            if neighbor not in explored:
                explored.add(neighbor)
                parent[neighbor] = current
                nodes_generated += 1
                if neighbor == goal:
                    path = _reconstruct_path(parent, goal)
                    cost = _compute_path_cost(graph, path)
                    return SearchResult(
                        algorithm="BFS",
                        found=True,
                        path=path,
                        solution_depth=len(path) - 1,
                        path_cost=cost,
                        nodes_generated=nodes_generated,
                        nodes_expanded=nodes_expanded,
                        max_frontier_size=max(max_frontier_size, len(frontier) + 1),
                        execution_time_sec=time.perf_counter() - t0,
                    )
                frontier.append(neighbor)

    return SearchResult(
        algorithm="BFS",
        found=False,
        path=[],
        solution_depth=-1,
        path_cost=-1,
        nodes_generated=nodes_generated,
        nodes_expanded=nodes_expanded,
        max_frontier_size=max_frontier_size,
        execution_time_sec=time.perf_counter() - t0,
    )


def ucs_search(graph: HospitalGraph, start: int, goal: int) -> SearchResult:
    """
    Iterative Uniform-Cost Search (Min-Heap Priority Queue ordered by g(n)).
    Guaranteed optimal for any positive edge weights c(u, v) >= epsilon > 0.
    """
    t0 = time.perf_counter()

    if start == goal:
        return SearchResult(
            algorithm="UCS",
            found=True,
            path=[start],
            solution_depth=0,
            path_cost=0,
            nodes_generated=1,
            nodes_expanded=0,
            max_frontier_size=1,
            execution_time_sec=time.perf_counter() - t0,
        )

    # Heap entries: (g_cost, node)
    frontier: List[Tuple[int, int]] = [(0, start)]
    best_cost: Dict[int, int] = {start: 0}
    parent: Dict[int, Optional[int]] = {start: None}
    closed: Set[int] = set()

    nodes_generated = 1
    nodes_expanded = 0
    max_frontier_size = 1

    while frontier:
        if len(frontier) > max_frontier_size:
            max_frontier_size = len(frontier)

        g_curr, current = heapq.heappop(frontier)

        if current in closed:
            continue
        closed.add(current)

        # Goal test at expansion (pop) is required for optimality in UCS
        if current == goal:
            path = _reconstruct_path(parent, goal)
            return SearchResult(
                algorithm="UCS",
                found=True,
                path=path,
                solution_depth=len(path) - 1,
                path_cost=g_curr,
                nodes_generated=nodes_generated,
                nodes_expanded=nodes_expanded,
                max_frontier_size=max_frontier_size,
                execution_time_sec=time.perf_counter() - t0,
            )

        nodes_expanded += 1

        for neighbor, weight in graph.adj[current]:
            if neighbor in closed:
                continue
            new_cost = g_curr + weight
            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                parent[neighbor] = current
                heapq.heappush(frontier, (new_cost, neighbor))
                nodes_generated += 1

    return SearchResult(
        algorithm="UCS",
        found=False,
        path=[],
        solution_depth=-1,
        path_cost=-1,
        nodes_generated=nodes_generated,
        nodes_expanded=nodes_expanded,
        max_frontier_size=max_frontier_size,
        execution_time_sec=time.perf_counter() - t0,
    )


def iddfs_search(
    graph: HospitalGraph,
    start: int,
    goal: int,
    max_depth: int = 20,
) -> SearchResult:
    """
    Recursive Iterative Deepening Depth-First Search (IDDFS).
    Calls recursive Depth-Limited Search (DLS) for limits l = 0, 1, ..., max_depth.
    Uses O(b * d) memory (active recursion stack + current path set).
    """
    t0 = time.perf_counter()

    if start == goal:
        return SearchResult(
            algorithm="IDDFS",
            found=True,
            path=[start],
            solution_depth=0,
            path_cost=0,
            nodes_generated=1,
            nodes_expanded=0,
            max_frontier_size=1,
            execution_time_sec=time.perf_counter() - t0,
        )

    total_generated = 0
    total_expanded = 0
    max_stack_depth = 1

    def recursive_dls(
        node: int,
        limit: int,
        depth: int,
        path: List[int],
        on_path: Set[int],
    ) -> Tuple[Optional[List[int]], bool]:
        """
        Recursive Depth-Limited Search.
        Returns (solution_path_or_None, cutoff_occurred).
        """
        nonlocal total_generated, total_expanded, max_stack_depth

        if depth + 1 > max_stack_depth:
            max_stack_depth = depth + 1

        if node == goal:
            return list(path), False

        if limit == 0:
            return None, True

        total_expanded += 1
        cutoff_occurred = False

        for neighbor, _weight in graph.adj[node]:
            if neighbor not in on_path:
                total_generated += 1
                path.append(neighbor)
                on_path.add(neighbor)

                sol, child_cutoff = recursive_dls(
                    neighbor, limit - 1, depth + 1, path, on_path
                )
                if sol is not None:
                    return sol, False
                if child_cutoff:
                    cutoff_occurred = True

                on_path.remove(neighbor)
                path.pop()

        return None, cutoff_occurred

    for limit in range(max_depth + 1):
        total_generated += 1  # root generation for this iteration
        path = [start]
        on_path = {start}
        sol, cutoff = recursive_dls(start, limit, 0, path, on_path)
        if sol is not None:
            cost = _compute_path_cost(graph, sol)
            return SearchResult(
                algorithm="IDDFS",
                found=True,
                path=sol,
                solution_depth=len(sol) - 1,
                path_cost=cost,
                nodes_generated=total_generated,
                nodes_expanded=total_expanded,
                max_frontier_size=max_stack_depth,
                execution_time_sec=time.perf_counter() - t0,
            )
        if not cutoff:
            # Exhausted entire reachable component without hitting depth limit
            break

    return SearchResult(
        algorithm="IDDFS",
        found=False,
        path=[],
        solution_depth=-1,
        path_cost=-1,
        nodes_generated=total_generated,
        nodes_expanded=total_expanded,
        max_frontier_size=max_stack_depth,
        execution_time_sec=time.perf_counter() - t0,
    )
