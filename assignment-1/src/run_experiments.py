"""
Reproducible Experiment Runner for CSA1705 Assignment 1.

Runs:
1. Scaling benchmarks across 1,000 -> 10,000 -> 100,000 -> 1,000,000 states
   for BFS, UCS, and IDDFS (averaged over 5 runs per configuration).
2. Edge-case validation: reachable goal, unreachable goal, start == goal.
3. Day-4 Design Challenge: belief-state search for k = 2, 4, 8 (with and without local sensor).
4. Saves JSON results and generates log-scale comparison plots in ../results/.
"""

from __future__ import annotations

import json
import os
import statistics
from pathlib import Path
from typing import Any, Dict, List

import matplotlib.pyplot as plt

from belief_state_search import run_day4_experiment
from hospital_graph import generate_hospital_graph, pick_goal_at_depth
from search_algorithms import bfs_search, iddfs_search, ucs_search

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
SEED = 42
NUM_RUNS = 5

# State-space sizes and target goal depths (~ log_3(N) - 1 so IDDFS stays tractable in Python)
BENCHMARK_CONFIGS = [
    (1_000, 6),
    (10_000, 8),
    (100_000, 10),
    (1_000_000, 12),
]


def run_scaling_benchmarks() -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []

    for num_states, target_depth in BENCHMARK_CONFIGS:
        print(f"\n[Benchmark] Generating hospital graph with N = {num_states:,} states (seed={SEED})...")
        graph = generate_hospital_graph(num_states=num_states, branching_factor=3, seed=SEED)
        goal = pick_goal_at_depth(graph, target_depth=target_depth, seed=SEED)
        start = 0
        print(
            f"  Graph built in {graph.build_time_sec:.3f}s | start={start}, goal={goal} "
            f"(tree depth={graph.depths[goal]})"
        )

        # Compute reference optimal cost via UCS once for optimality check
        ref_ucs = ucs_search(graph, start, goal)
        optimal_cost = ref_ucs.path_cost

        for name, fn in [
            ("BFS", lambda g, s, t: bfs_search(g, s, t)),
            ("UCS", lambda g, s, t: ucs_search(g, s, t)),
            ("IDDFS", lambda g, s, t: iddfs_search(g, s, t, max_depth=target_depth + 2)),
        ]:
            times: List[float] = []
            last_res = None
            for _ in range(NUM_RUNS):
                res = fn(graph, start, goal)
                times.append(res.execution_time_sec)
                last_res = res

            assert last_res is not None
            mean_time = statistics.mean(times)
            std_time = statistics.stdev(times) if len(times) > 1 else 0.0
            is_optimal = last_res.found and (last_res.path_cost == optimal_cost)

            record = {
                "num_states": num_states,
                "target_depth": target_depth,
                "goal_node": goal,
                "build_time_sec": round(graph.build_time_sec, 4),
                "algorithm": name,
                "found": last_res.found,
                "solution_depth": last_res.solution_depth,
                "path_cost": last_res.path_cost,
                "optimal_cost": optimal_cost,
                "is_optimal_cost": is_optimal,
                "nodes_generated": last_res.nodes_generated,
                "nodes_expanded": last_res.nodes_expanded,
                "max_frontier_size": last_res.max_frontier_size,
                "mean_time_sec": round(mean_time, 6),
                "std_time_sec": round(std_time, 6),
            }
            records.append(record)
            print(
                f"  {name:5s} | depth={last_res.solution_depth:2d} | cost={last_res.path_cost:4d} "
                f"(opt={is_optimal}) | gen={last_res.nodes_generated:9,d} | "
                f"exp={last_res.nodes_expanded:9,d} | frontier={last_res.max_frontier_size:7,d} | "
                f"time={mean_time:.5f}s"
            )

    return records


def run_edge_cases() -> List[Dict[str, Any]]:
    print("\n[Edge Cases] Testing on N = 1,000 states (seed=42)...")
    graph = generate_hospital_graph(num_states=1_000, branching_factor=3, seed=SEED)
    reachable_goal = pick_goal_at_depth(graph, target_depth=6, seed=SEED)

    cases = [
        ("Reachable Goal", 0, reachable_goal),
        ("Unreachable Goal", 0, graph.unreachable_node),
        ("Start == Goal", 0, 0),
    ]

    edge_records: List[Dict[str, Any]] = []
    for case_name, s, t in cases:
        for name, fn in [
            ("BFS", lambda g, a, b: bfs_search(g, a, b)),
            ("UCS", lambda g, a, b: ucs_search(g, a, b)),
            ("IDDFS", lambda g, a, b: iddfs_search(g, a, b, max_depth=8)),
        ]:
            res = fn(graph, s, t)
            edge_records.append(
                {
                    "case": case_name,
                    "algorithm": name,
                    "found": res.found,
                    "solution_depth": res.solution_depth,
                    "path_cost": res.path_cost,
                    "nodes_generated": res.nodes_generated,
                    "nodes_expanded": res.nodes_expanded,
                    "max_frontier_size": res.max_frontier_size,
                    "time_sec": round(res.execution_time_sec, 6),
                }
            )
            print(
                f"  [{case_name:16s}] {name:5s} -> found={str(res.found):5s}, "
                f"depth={res.solution_depth:2d}, cost={res.path_cost:4d}, "
                f"gen={res.nodes_generated:6,d}"
            )
    return edge_records


def generate_plots(records: List[Dict[str, Any]], day4_records: List[Dict[str, Any]]) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    algos = ["BFS", "UCS", "IDDFS"]
    colors = {"BFS": "#1f77b4", "UCS": "#ff7f0e", "IDDFS": "#2ca02c"}
    markers = {"BFS": "o", "UCS": "s", "IDDFS": "^"}

    # 1. Execution Time (log-log)
    plt.figure(figsize=(8, 5))
    for algo in algos:
        sub = [r for r in records if r["algorithm"] == algo]
        xs = [r["num_states"] for r in sub]
        ys = [max(r["mean_time_sec"], 1e-6) for r in sub]
        plt.plot(xs, ys, marker=markers[algo], color=colors[algo], linewidth=2, label=algo)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("State-Space Size (N)")
    plt.ylabel("Mean Execution Time (seconds, log scale)")
    plt.title("Execution Time Scaling Across Hospital State-Space Sizes")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "runtime_comparison.png", dpi=180)
    plt.close()

    # 2. Nodes Generated (log-log)
    plt.figure(figsize=(8, 5))
    for algo in algos:
        sub = [r for r in records if r["algorithm"] == algo]
        xs = [r["num_states"] for r in sub]
        ys = [r["nodes_generated"] for r in sub]
        plt.plot(xs, ys, marker=markers[algo], color=colors[algo], linewidth=2, label=algo)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("State-Space Size (N)")
    plt.ylabel("Nodes Generated (log scale)")
    plt.title("Nodes Generated vs. Hospital State-Space Size")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "nodes_comparison.png", dpi=180)
    plt.close()

    # 3. Max Frontier Size / Memory Proxy (log-log)
    plt.figure(figsize=(8, 5))
    for algo in algos:
        sub = [r for r in records if r["algorithm"] == algo]
        xs = [r["num_states"] for r in sub]
        ys = [r["max_frontier_size"] for r in sub]
        plt.plot(xs, ys, marker=markers[algo], color=colors[algo], linewidth=2, label=algo)
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("State-Space Size (N)")
    plt.ylabel("Max Frontier / Stack Size (log scale)")
    plt.title("Memory Proxy (Max Frontier Size) vs. State-Space Size")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "memory_comparison.png", dpi=180)
    plt.close()

    # 4. Day-4 Belief-State Comparison
    ks = [2, 4, 8]
    sensorless_gen = [
        next(r["belief_states_generated"] for r in day4_records if r["k"] == k and "Sensorless" in r["mode"])
        for k in ks
    ]
    local_gen = [
        next(r["belief_states_generated"] for r in day4_records if r["k"] == k and "Local-Sensor" in r["mode"])
        for k in ks
    ]

    x_idx = range(len(ks))
    width = 0.35
    plt.figure(figsize=(8, 5))
    plt.bar([x - width / 2 for x in x_idx], sensorless_gen, width=width, label="Sensorless (Conformant)", color="#d62728")
    plt.bar([x + width / 2 for x in x_idx], local_gen, width=width, label="Local-Sensor + Belief", color="#2ca02c")
    plt.yscale("log")
    plt.xticks(list(x_idx), [f"k = {k}" for k in ks])
    plt.ylabel("Belief States Generated (log scale)")
    plt.title("Day-4 Design Challenge: Belief States Generated (k = 2, 4, 8)")
    plt.grid(True, axis="y", linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "day4_belief_comparison.png", dpi=180)
    plt.close()


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    scaling_records = run_scaling_benchmarks()
    edge_records = run_edge_cases()

    print("\n[Day-4 Challenge] Running Belief-State experiments for k = 2, 4, 8...")
    day4_raw = run_day4_experiment(seed=SEED)
    day4_records = [
        {
            "mode": r.mode,
            "k": r.k,
            "found": r.found,
            "plan_length": r.plan_length,
            "belief_states_generated": r.belief_states_generated,
            "belief_states_expanded": r.belief_states_expanded,
            "execution_time_sec": round(r.execution_time_sec, 6),
        }
        for r in day4_raw
    ]
    for r in day4_records:
        print(
            f"  k={r['k']} | {r['mode']:24s} | found={r['found']} | "
            f"plan_len={r['plan_length']:2d} | gen={r['belief_states_generated']:5,d} | "
            f"time={r['execution_time_sec']:.5f}s"
        )

    with open(RESULTS_DIR / "benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(
            {"seed": SEED, "num_runs": NUM_RUNS, "scaling": scaling_records, "edge_cases": edge_records},
            f,
            indent=2,
        )

    with open(RESULTS_DIR / "day4_results.json", "w", encoding="utf-8") as f:
        json.dump({"seed": SEED, "day4": day4_records}, f, indent=2)

    generate_plots(scaling_records, day4_records)
    print(f"\nSaved JSON results and PNG plots to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
