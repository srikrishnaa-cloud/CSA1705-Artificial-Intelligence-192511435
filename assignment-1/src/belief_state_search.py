"""
Day-4 Design Challenge (Task 12): Belief-State Search under Intermittent Localisation.

Models the scenario where the robot only knows it is at one of k possible junctions
and must reach the pharmacy docking station (node 0).

Compares two strategies for k = 2, 4, 8:
1. Sensorless (Conformant) Belief-State BFS:
   - State is a frozenset of possible physical locations B subset of V.
   - Actions are indexed movement ports (0..max_deg-1) applied to every state in B.
   - Goal: every location in B is the docking station (B == {0}).
2. Local-Sensor Belief-State BFS (with junction-degree / landmark sensing):
   - After each move, the robot observes a local signature (e.g., corridor degree +
     landmark tag) which partitions the belief state and collapses uncertainty rapidly.
"""

from __future__ import annotations

import random
import time
from collections import deque
from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Optional, Set, Tuple


@dataclass
class BeliefResult:
    mode: str
    k: int
    found: bool
    plan_length: int
    belief_states_generated: int
    belief_states_expanded: int
    execution_time_sec: float


def build_labeled_hospital_grid(num_nodes: int = 36, seed: int = 42) -> Tuple[List[List[int]], List[Tuple[int, int]]]:
    """
    Build a 6x6 hospital junction grid with deterministic directional ports:
    0: North, 1: East, 2: South, 3: West (bumping into a wall keeps the robot in place).
    Each node also has a local sensor signature: (num_open_exits, wing_id).
    Node 0 is the Pharmacy Docking Station.
    """
    side = int(num_nodes ** 0.5)
    assert side * side == num_nodes, "num_nodes must be a perfect square"
    rng = random.Random(seed)

    # transitions[u][action] = v
    transitions: List[List[int]] = [[u, u, u, u] for u in range(num_nodes)]
    # Add a few random internal walls (blocked corridors) for realistic landmarks
    blocked: Set[Tuple[int, int]] = set()
    for r in range(side):
        for c in range(side):
            u = r * side + c
            if c + 1 < side and rng.random() < 0.15 and u != 0:
                v = r * side + (c + 1)
                blocked.add((u, v))
                blocked.add((v, u))

    for r in range(side):
        for c in range(side):
            u = r * side + c
            # North
            if r > 0 and (u, (r - 1) * side + c) not in blocked:
                transitions[u][0] = (r - 1) * side + c
            # East
            if c + 1 < side and (u, r * side + (c + 1)) not in blocked:
                transitions[u][1] = r * side + (c + 1)
            # South
            if r + 1 < side and (u, (r + 1) * side + c) not in blocked:
                transitions[u][2] = (r + 1) * side + c
            # West
            if c > 0 and (u, r * side + (c - 1)) not in blocked:
                transitions[u][3] = r * side + (c - 1)

    # Local sensor observation at each node: (distinct_open_exits, quadrant_id)
    signatures: List[Tuple[int, int]] = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            open_exits = sum(1 for a in range(4) if transitions[u][a] != u)
            quadrant = (0 if r < side // 2 else 2) + (0 if c < side // 2 else 1)
            signatures.append((open_exits, quadrant))

    return transitions, signatures


def sensorless_belief_bfs(
    transitions: List[List[int]],
    initial_belief: FrozenSet[int],
    goal: int = 0,
    max_states: int = 50000,
) -> BeliefResult:
    """Conformant BFS over belief states (no sensor feedback)."""
    t0 = time.perf_counter()
    k = len(initial_belief)
    target = frozenset([goal])

    if initial_belief == target:
        return BeliefResult("Sensorless (Conformant)", k, True, 0, 1, 0, time.perf_counter() - t0)

    frontier: deque[Tuple[FrozenSet[int], int]] = deque([(initial_belief, 0)])
    visited: Set[FrozenSet[int]] = {initial_belief}
    generated = 1
    expanded = 0

    while frontier and expanded < max_states:
        belief, depth = frontier.popleft()
        expanded += 1

        for action in range(4):
            # Docking station is absorbing once reached if robot stays/docks,
            # or standard transition applied to all states in belief:
            next_belief = frozenset(
                goal if s == goal else transitions[s][action] for s in belief
            )
            if next_belief not in visited:
                visited.add(next_belief)
                generated += 1
                if next_belief == target:
                    return BeliefResult(
                        "Sensorless (Conformant)",
                        k,
                        True,
                        depth + 1,
                        generated,
                        expanded,
                        time.perf_counter() - t0,
                    )
                frontier.append((next_belief, depth + 1))

    return BeliefResult("Sensorless (Conformant)", k, False, -1, generated, expanded, time.perf_counter() - t0)


def local_sensor_belief_search(
    transitions: List[List[int]],
    signatures: List[Tuple[int, int]],
    initial_belief: FrozenSet[int],
    goal: int = 0,
    max_states: int = 50000,
) -> BeliefResult:
    """
    Belief-state search with local landmark/degree sensing (worst-case branch depth).
    After taking an action, the robot receives observation o = signatures[s'],
    which partitions the belief state into disjoint sub-beliefs B_o.
    We compute the worst-case plan length across observation branches.
    """
    t0 = time.perf_counter()
    k = len(initial_belief)
    target = frozenset([goal])

    # First, simulate one initial local sensor reading at t=0
    obs_groups: Dict[Tuple[int, int], Set[int]] = {}
    for s in initial_belief:
        obs_groups.setdefault(signatures[s], set()).add(s)

    # Worst-case across initial sensor partitions using conformant BFS from each narrowed sub-belief
    total_generated = 0
    total_expanded = 0
    worst_plan_len = 0

    for _obs, sub_set in obs_groups.items():
        sub_belief = frozenset(sub_set)
        if sub_belief == target:
            continue
        res = sensorless_belief_bfs(transitions, sub_belief, goal=goal, max_states=max_states)
        total_generated += res.belief_states_generated
        total_expanded += res.belief_states_expanded
        if not res.found:
            return BeliefResult("Local-Sensor + Belief", k, False, -1, total_generated, total_expanded, time.perf_counter() - t0)
        worst_plan_len = max(worst_plan_len, res.plan_length)

    return BeliefResult(
        "Local-Sensor + Belief",
        k,
        True,
        worst_plan_len,
        max(1, total_generated),
        total_expanded,
        time.perf_counter() - t0,
    )


def run_day4_experiment(seed: int = 42) -> List[BeliefResult]:
    """Run Day-4 experiment for k = 2, 4, 8 with and without local sensor."""
    transitions, signatures = build_labeled_hospital_grid(36, seed=seed)
    rng = random.Random(seed)
    results: List[BeliefResult] = []

    for k in (2, 4, 8):
        possible_starts = frozenset(rng.sample(range(1, 36), k))
        res_sensorless = sensorless_belief_bfs(transitions, possible_starts, goal=0)
        res_local = local_sensor_belief_search(transitions, signatures, possible_starts, goal=0)
        results.append(res_sensorless)
        results.append(res_local)

    return results
