"""
Hospital Graph Generator for CSA1705 Assignment 1.

Models a multi-block hospital as a weighted directed/undirected graph of locations
(junctions, corridors, lifts, ward doors) with positive integer travel-time costs.
Supports deterministic seeded generation from 1,000 to 1,000,000+ states.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass
class HospitalGraph:
    """Adjacency-list representation of the hospital floor/block network."""

    num_states: int
    adj: List[List[Tuple[int, int]]]  # node -> [(neighbor, travel_time_sec), ...]
    depths: List[int]                 # BFS/tree depth from pharmacy (node 0)
    seed: int
    build_time_sec: float
    unreachable_node: int


def generate_hospital_graph(
    num_states: int,
    branching_factor: int = 3,
    extra_edge_ratio: float = 0.08,
    seed: int = 42,
) -> HospitalGraph:
    """
    Generate a connected hospital graph of `num_states - 1` reachable locations
    rooted at node 0 (Central Pharmacy), plus 1 isolated node (`num_states - 1`)
    representing a quarantined/locked ward for unreachable-goal testing.

    Args:
        num_states: Total number of states/locations (must be >= 10).
        branching_factor: Primary tree branching factor (default 3).
        extra_edge_ratio: Fraction of nodes that receive an extra corridor/lift edge.
        seed: Random seed for reproducibility.

    Returns:
        HospitalGraph with adjacency list, node depths, and build timing.
    """
    if num_states < 10:
        raise ValueError("num_states must be at least 10")

    t0 = time.perf_counter()
    rng = random.Random(seed)

    reachable_count = num_states - 1
    unreachable_node = num_states - 1

    adj: List[List[Tuple[int, int]]] = [[] for _ in range(num_states)]
    depths: List[int] = [-1] * num_states
    depths[0] = 0

    # 1. Build a deterministic b-ary spanning tree rooted at 0 (Central Pharmacy)
    #    Node i's parent is (i - 1) // branching_factor, giving predictable depth ~ log_b(N).
    for child in range(1, reachable_count):
        parent = (child - 1) // branching_factor
        depths[child] = depths[parent] + 1
        # Travel time in seconds: corridors (5-20s), lifts/ramps (15-40s)
        weight = rng.randint(5, 25) if (child % 7 != 0) else rng.randint(15, 40)
        adj[parent].append((child, weight))
        adj[child].append((parent, weight))

    # 2. Add cross-corridor / lift shortcut edges to introduce cycles
    num_extra = int(reachable_count * extra_edge_ratio)
    for _ in range(num_extra):
        u = rng.randrange(0, reachable_count)
        # Connect to a nearby or same-depth location to mimic hospital wing corridors
        offset = rng.randint(1, min(50, reachable_count - 1))
        v = (u + offset) % reachable_count
        if u != v:
            weight = rng.randint(8, 35)
            # Avoid parallel duplicate edges to the exact same neighbor
            if not any(nbr == v for nbr, _ in adj[u]):
                adj[u].append((v, weight))
                adj[v].append((u, weight))

    build_time = time.perf_counter() - t0
    return HospitalGraph(
        num_states=num_states,
        adj=adj,
        depths=depths,
        seed=seed,
        build_time_sec=build_time,
        unreachable_node=unreachable_node,
    )


def pick_goal_at_depth(graph: HospitalGraph, target_depth: int, seed: int = 42) -> int:
    """Select a deterministic node at or closest to `target_depth`."""
    candidates = [i for i, d in enumerate(graph.depths[:-1]) if d == target_depth]
    if not candidates:
        max_d = max(d for d in graph.depths[:-1] if d >= 0)
        candidates = [i for i, d in enumerate(graph.depths[:-1]) if d == max_d]
    rng = random.Random(seed)
    return rng.choice(candidates)
