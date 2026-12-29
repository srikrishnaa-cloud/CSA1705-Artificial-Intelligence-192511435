# Task 12 – Re-evaluate and Adapt the Design: Day-4 Design Challenge (8 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

## A. Impact Analysis (2 Marks)
- **Violated Assumptions:** The environment is **no longer fully observable** and the initial state is **no longer a single known node** $s_0$. Instead, after a power restart/sensor fault, the robot only knows it is at one of $k$ possible junctions $B_0 = \{s_1, \dots, s_k\} \subseteq V$.
- **Why Knowledge Forms Part of the State:** In a partially observable environment, the agent cannot condition its actions on the true physical state $s$ (which is hidden); it must track and act upon its **belief state** $B \subseteq V$ — the set of all physical locations consistent with its action and observation history.

## B. Evaluation of Original Design (2 Marks)
- **Can Original BFS/UCS/IDDFS Be Applied Directly?** No — standard single-state search assumes a deterministic starting node $s_0$ and produces an open-loop path from $s_0$. Executing a single-state path from the wrong actual location causes collisions or delivery failure.
- **What a "State" Becomes & Search-Space Size:** A state becomes a belief state $B \in 2^V$ (non-empty subset of $V$). Even restricted to $k$ possible starting locations, a sensorless action sequence can map $k$ locations onto up to $\binom{|V|}{k}$ or $O(|V|^k)$ distinct belief subsets (and up to $2^{|V|} - 1$ in general). Thus, running the original single-state design unmodified is **unacceptable**.

## C. Adaptation / Redesign (2 Marks)
We **REDESIGN** the planner to **Belief-State Search**, comparing two variants in [`../src/belief_state_search.py`](../src/belief_state_search.py):
1. **Sensorless (Conformant) Belief-State BFS:** Searches over belief sets $B \subseteq V$ using deterministic port actions until $B = \{\text{docking\_station}\}$.
2. **Local-Sensor + Belief-State Search (Recommended Adaptation):** Uses intact local sensors (corridor degree / landmark quadrant) to partition the initial belief $B_0$ into disjoint sub-beliefs $B_o$ before/during motion, collapsing uncertainty immediately.

## D. Evidence-Based Defence (2 Marks)

Experimental results on a 36-junction hospital grid (`seed = 42`, docking station = node `0`) for $k \in \{2, 4, 8\}$ (raw data: [`../results/day4_results.json`](../results/day4_results.json)):

| $k$ | Strategy | Found | Plan Length | Belief States Generated | Belief States Expanded | Time (s) |
|---|---|---|---|---|---|---|
| **2** | Sensorless (Conformant) | `True` | 5 | 85 | 44 | 0.00098 |
| **2** | Local-Sensor + Belief | `True` | 4 | **37** | **13** | 0.00055 |
| **4** | Sensorless (Conformant) | `True` | 9 | 1,574 | 629 | 0.63906 |
| **4** | Local-Sensor + Belief | `True` | 8 | **233** | **82** | 0.00224 |
| **8** | Sensorless (Conformant) | `True` | 11 | 35,144 | 10,879 | 0.54812 |
| **8** | Local-Sensor + Belief | `True` | 10 | **170** | **55** | 0.00205 |

![Day-4 Belief-State Comparison](../results/day4_belief_comparison.png)

**Defence:** Pure sensorless conformant search suffers exponential belief-space blowup (`85 -> 1,574 -> 35,144` belief states as $k$ grows from $2 \to 8$). By redesigning the agent to fuse **local landmark/degree sensing with belief-state search**, belief-state generation drops by **$206\times$** at $k = 8$ (`170` vs. `35,144`) and runtime stays under `2.3 ms`, making the adapted design practical and safe for hospital deployment.
