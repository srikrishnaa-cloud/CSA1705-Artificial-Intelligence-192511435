# Task 8 – Implement and Test the Algorithms (4 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

## Implementation Files

- Graph generator: [`../src/hospital_graph.py`](../src/hospital_graph.py)
- Search algorithms (BFS, UCS, IDDFS): [`../src/search_algorithms.py`](../src/search_algorithms.py)
- Experiment runner: [`../src/run_experiments.py`](../src/run_experiments.py)
- Automated test suite: [`../tests/test_search.py`](../tests/test_search.py)

All algorithms are implemented in Python 3.14 and tested on deterministic seeded graphs (`seed = 42`, branching factor $b = 3$, $8\%$ cross-corridor edges, travel times $5\text{–}40\text{ s}$) across $1,000 \to 10,000 \to 100,000 \to 1,000,000$ states.

## Unit Test Verification (`pytest tests/test_search.py -v`)

`4 passed in 1.36s`:
- `test_start_equals_goal` — PASSED
- `test_reachable_goal_and_optimality` — PASSED
- `test_unreachable_goal` — PASSED
- `test_day4_belief_search` — PASSED

## Edge-Case Validation ($N = 1,000$, `seed = 42`)

| Test Case | Algorithm | Found | Depth | Path Cost (s) | Nodes Generated |
|---|---|---|---|---|---|
| **Reachable Goal** (`goal = 478`) | BFS | `True` | 6 | 94 | 498 |
| **Reachable Goal** (`goal = 478`) | UCS | `True` | 6 | 94 | 957 |
| **Reachable Goal** (`goal = 478`) | IDDFS | `True` | 6 | 94 | 899 |
| **Unreachable Goal** (`goal = 999`) | BFS | `False` | -1 | -1 | 999 |
| **Unreachable Goal** (`goal = 999`) | UCS | `False` | -1 | -1 | 1,020 |
| **Unreachable Goal** (`goal = 999`) | IDDFS | `False` | -1 | -1 | 6,287 |
| **Start == Goal** (`goal = 0`) | BFS / UCS / IDDFS | `True` | 0 | 0 | 1 |
