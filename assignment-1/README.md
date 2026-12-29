# CSA1705 – Artificial Intelligence | Assignment 1 (CO1)

**SIMATS Engineering**  
**Course Code & Title:** CSA1705 – Artificial Intelligence  
**Assignment Title:** Design, Analyse and Validate an Efficient Search Strategy for a Hospital Medicine-Delivery Robot  
**Student Name:** Srikrishna P  
**Register Number:** 192511435  
**Academic Year / Semester:** 2026–2027  
**Nature of Assignment:** Individual | **Total Marks:** 50 | **Date of Submission:** 2-11-2026  

---

## Individual Task Submissions (Tasks 1–12)

Each task is organized in its own folder for individual session submission:

| Task | Title | Marks | Link |
|---|---|---|---|
| **Task 1** | Design the Agent and the Search Algorithms | 5 | [task-01/README.md](task-01/README.md) |
| **Task 2** | Identify the Basic Operation | 2 | [task-02/README.md](task-02/README.md) |
| **Task 3** | Derive Time and Space Complexity Functions | 6 | [task-03/README.md](task-03/README.md) |
| **Task 4** | Best, Average and Worst-Case Analysis | 4 | [task-04/README.md](task-04/README.md) |
| **Task 5** | Asymptotic Analysis | 3 | [task-05/README.md](task-05/README.md) |
| **Task 6** | Formulate the Recurrence Relation | 3 | [task-06/README.md](task-06/README.md) |
| **Task 7** | Solve the Recurrence Relation | 4 | [task-07/README.md](task-07/README.md) |
| **Task 8** | Implement and Test the Algorithms | 4 | [task-08/README.md](task-08/README.md) |
| **Task 9** | Record Experimental Performance | 3 | [task-09/README.md](task-09/README.md) |
| **Task 10** | Compare Theory with Experiments | 4 | [task-10/README.md](task-10/README.md) |
| **Task 11** | Recommend and Defend the Final Design | 4 | [task-11/README.md](task-11/README.md) |
| **Task 12** | Re-evaluate and Adapt the Design (Day 4) | 8 | [task-12/README.md](task-12/README.md) |

---

## Repository Contents

- [`src/hospital_graph.py`](src/hospital_graph.py) — Deterministic seeded hospital graph generator ($1,000 \to 1,000,000$ states) with travel-time edge weights and an isolated unreachable ward.
- [`src/search_algorithms.py`](src/search_algorithms.py) — Implementations of **BFS** (iterative FIFO), **UCS** (iterative min-heap), and **IDDFS / Recursive DLS** (recursive) with full instrumentation.
- [`src/belief_state_search.py`](src/belief_state_search.py) — Day-4 Design Challenge: Sensorless (Conformant) vs. Local-Sensor Belief-State BFS for $k \in \{2, 4, 8\}$.
- [`src/run_experiments.py`](src/run_experiments.py) — Reproducible experiment runner (5 runs per config, edge cases, JSON export, and log-scale plots).
- [`tests/test_search.py`](tests/test_search.py) — Automated `pytest` verification suite.
- [`results/`](results/) — Raw JSON benchmarks and generated plots.

---

## TASK 1 – Design the Agent and the Search Algorithms (5 Marks)

### 1.1 PEAS Description & Environment Classification

| Component | Hospital Medicine-Delivery Robot Specification |
|---|---|
| **P (Performance Measure)** | Successful, timely medicine delivery to the requested ward; minimum total travel time (seconds); zero collisions; low onboard compute/memory usage. |
| **E (Environment)** | Multi-block hospital graph of junctions, corridors, lifts, and ward doors ($1,000 \to 1,000,000+$ locations) with positive travel-time edge weights. |
| **A (Actuators)** | Differential-drive wheel motors (move along corridor/junction edge), lift interface/door-open signal, medicine-bay lock/dispenser. |
| **S (Sensors)** | Localisation sensor (odometry/beacons/RFID), corridor obstacle/bumper sensors, ward-door barcode/RFID reader (intermittent fault introduced on Day 4). |

**Environment Classification (Tasks 1–11 baseline):**
1. **Fully Observable:** Under normal sensor operation, the robot knows its exact junction/node in the hospital map. *(Becomes Partially Observable on Day 4.)*
2. **Deterministic:** Selecting a valid corridor/lift transition from node $u$ to $v$ reliably moves the robot to $v$ with known travel-time cost $c(u, v)$.
3. **Sequential:** Current routing decisions affect future reachable junctions and total accumulated travel time.
4. **Static:** The hospital floor plan and corridor travel times do not change while the robot is planning its route.
5. **Discrete:** Locations are modeled as finite graph vertices $V$ and movements as discrete edge transitions $E$.
6. **Single-Agent:** Route planning treats only the delivery robot as an active decision-making agent.

### 1.2 AI View & Relation to Early History of AI Problem Solving

The robot follows the **Acting Rationally** view of AI (the *rational-agent approach*): given its percepts and map, it selects a sequence of actions that maximizes its expected performance measure (minimizing travel time to the target ward). Rather than mimicking human thought processes or human-like behavior, it is a **problem-solving agent** that formulates a goal, searches over an abstract state-space graph, and executes the resulting plan.

This connects directly to the early history of AI problem solving (Newell & Simon's *General Problem Solver* and state-space search in the late 1950s–1960s), which established that complex physical tasks can be solved systematically by separating **problem formulation** (states, operators, goal test) from **domain-independent search algorithms** (BFS, DFS, Dijkstra/UCS).

### 1.3 Formal Problem Formulation

- **States ($S$):** All navigable hospital locations $V = \{0, 1, \dots, N - 1\}$ (junctions, corridors, lifts, ward doors).
- **Initial State ($s_0$):** Node `0` (Central Pharmacy).
- **Actions ($\text{Actions}(s)$):** Traverse any outgoing edge $(s, v) \in E$ to an adjacent location $v$.
- **Transition Model ($\text{Result}(s, a)$):** Moving along edge $(s, v)$ deterministically transitions the robot from state $s$ to state $v$.
- **Goal Test ($\text{GoalTest}(s)$):** True if $s = s_{\text{goal}}$ (the requested ward).
- **Path Cost ($g(n)$):** Sum of positive travel-time weights along the path: $g(n) = \sum_{(u,v) \in \text{path}} c(u, v)$ with $c(u, v) \ge \epsilon > 0$.

### 1.4 Three Distinct Uninformed Search Strategies

We design three meaningfully different uninformed strategies:

1. **Breadth-First Search (BFS) — Iterative FIFO Queue Graph Search:**
   - *Idea:* Explores all locations at depth $0, 1, 2, \dots$ level-by-level using a FIFO queue and an `explored` set, performing an early goal test upon node generation.
   - *Justification:* Guarantees minimum-hop routes and serves as the canonical level-order baseline, while exposing the $O(b^d)$ memory bottleneck at $1,000,000+$ states.
   - *Preprocessing:* Adjacency list construction $O(|V| + |E|)$ and an `explored` hash set ($O(1)$ average lookup).

2. **Uniform-Cost Search (UCS) — Iterative Min-Heap Priority Queue Graph Search:**
   - *Idea:* Expands the unexpanded node with the smallest cumulative travel-time cost $g(n)$ from a binary min-heap, performing the goal test upon **expansion** (pop) to guarantee cost-optimality.
   - *Justification:* Hospital corridors and lifts have non-uniform travel times ($5\text{–}40\text{ s}$); BFS is not cost-optimal on weighted graphs, whereas UCS guarantees the minimum-time route $C^*$.
   - *Preprocessing:* Adjacency list $O(|V| + |E|)$, `best_cost` dictionary, and `closed` set.

3. **Iterative Deepening Depth-First Search (IDDFS) — Recursive Depth-Limited Search (DLS):**
   - *Idea:* Repeatedly invokes a **recursive** Depth-Limited Search (`recursive_dls`) for depth limits $\ell = 0, 1, 2, \dots$, using an active-path set (`on_path`) to prevent cycles without storing a global `explored` set.
   - *Justification:* Eliminates the $O(b^d)$ memory bottleneck of BFS/UCS by using only $O(b \cdot d)$ stack memory, while still finding the shallowest-depth path like BFS.
   - *Preprocessing:* Adjacency list $O(|V| + |E|)$; no global closed set required (only current path set of size $\le d + 1$).

#### Pseudocode

```text
ALGORITHM BFS(graph, start, goal):
  if start == goal: return [start]
  frontier <- FIFOQueue([start])
  explored <- {start}; parent[start] <- None
  while frontier not empty:
    u <- frontier.pop_left()
    for (v, w) in graph.adj[u]:
      if v not in explored:
        explored.add(v); parent[v] <- u
        if v == goal: return reconstruct(parent, goal)
        frontier.push_back(v)
  return NOT_FOUND
```

```text
ALGORITHM UCS(graph, start, goal):
  frontier <- MinHeap([(0, start)])
  best_cost[start] <- 0; parent[start] <- None; closed <- {}
  while frontier not empty:
    (g, u) <- frontier.pop_min()
    if u in closed: continue
    closed.add(u)
    if u == goal: return reconstruct(parent, goal)
    for (v, w) in graph.adj[u]:
      if v not in closed and g + w < best_cost.get(v, inf):
        best_cost[v] <- g + w; parent[v] <- u
        frontier.push((g + w, v))
  return NOT_FOUND
```

```text
ALGORITHM RECURSIVE_DLS(graph, u, goal, limit, path, on_path):
  if u == goal: return (copy(path), False)
  if limit == 0: return (None, True)   // cutoff
  cutoff_occurred <- False
  for (v, w) in graph.adj[u]:
    if v not in on_path:
      path.append(v); on_path.add(v)
      (sol, child_cutoff) <- RECURSIVE_DLS(graph, v, goal, limit - 1, path, on_path)
      if sol is not None: return (sol, False)
      if child_cutoff: cutoff_occurred <- True
      on_path.remove(v); path.pop()
  return (None, cutoff_occurred)

ALGORITHM IDDFS(graph, start, goal, max_depth):
  for limit = 0 to max_depth:
    (sol, cutoff) <- RECURSIVE_DLS(graph, start, goal, limit, [start], {start})
    if sol is not None: return sol
    if not cutoff: break
  return NOT_FOUND
```

---

## TASK 2 – Identify the Basic Operation (2 Marks)

| Algorithm | Basic Operation | Where It Occurs | Why Appropriate & Scaling |
|---|---|---|---|
| **BFS** | Neighbor check & `explored` lookup (`if v not in explored`) + queue enqueue | Inside the inner `for (v, w) in graph.adj[u]` loop | Every generated edge/node transition executes this $O(1)$ hash check once per explored vertex's edges; total executions scale with $\sum_{k=0}^{d-1} b^k \cdot b = O(b^d)$. |
| **UCS** | Min-heap `heappop` / `heappush` relaxation (`heapq.heappush`) | Heap pop at loop start & relaxation inside `for (v, w)` | Priority-queue maintenance costs $O(\log |\text{frontier}|)$ per operation and dominates runtime as frontier grows toward $|V|$. |
| **IDDFS (Recursive DLS)** | Recursive call `recursive_dls(v, limit - 1, ...)` (with `on_path` check) | Inside `for (v, w) in graph.adj[u]` | Each visited tree node at depth $\le \ell$ triggers one recursive frame; total calls across limits $0 \dots d$ scale as $\sum_{\ell=0}^{d} \sum_{i=0}^{\ell} b^i = O(b^d)$. |

---

## TASK 3 – Derive the Time- and Space-Complexity Functions Mathematically (6 Marks)

Let:
- $b$ = branching factor (in our hospital backbone, $b \approx 3$, slightly higher with cross-corridors),
- $d$ = shallowest-goal depth (number of edges),
- $m$ = maximum path depth in the search space,
- $C^*$ = optimal path cost, $\epsilon > 0$ = minimum edge travel-time cost ($\epsilon = 5\text{ s}$).

### 3.1 Preprocessing Cost
Building the adjacency list from $|V|$ locations and $|E|$ corridors takes:
$$T_{\text{prep}}(|V|, |E|) = \Theta(|V| + |E|), \qquad S_{\text{prep}}(|V|, |E|) = \Theta(|V| + |E|)$$

### 3.2 Breadth-First Search (BFS)
At depth $i$, BFS generates $b^i$ nodes. With early goal testing at depth $d$, in the worst case it generates all nodes up to depth $d$:
$$N_{\text{BFS}}(b, d) = 1 + b + b^2 + \dots + b^d = \frac{b^{d+1} - 1}{b - 1} = \Theta(b^d)$$
In a finite graph with `explored` set, at most $|V|$ nodes and $2|E|$ edge checks occur, so:
$$T_{\text{BFS}} = \Theta(\min(b^d, |V| + |E|)), \qquad S_{\text{BFS}} = \Theta(\min(b^d, |V|))$$
Including preprocessing: $T_{\text{total, BFS}} = \Theta(|V| + |E| + \min(b^d, |V| + |E|)) = \Theta(|V| + |E|)$ when $b^d \ge |V|$.

### 3.3 Uniform-Cost Search (UCS)
UCS expands all nodes whose path cost $g(n) < C^*$, and up to depth $\lfloor C^* / \epsilon \rfloor + 1$:
$$N_{\text{UCS}} \le 1 + b + b^2 + \dots + b^{\lfloor C^*/\epsilon \rfloor} = O\left(b^{1 + \lfloor C^*/\epsilon \rfloor}\right)$$
Each heap push/pop on a frontier of size $F \le |V|$ costs $O(\log F)$, giving:
$$T_{\text{UCS}} = O\left(\min\left(b^{1 + \lfloor C^*/\epsilon \rfloor},\; (|V| + |E|)\log |V|\right)\right), \qquad S_{\text{UCS}} = O\left(\min\left(b^{1 + \lfloor C^*/\epsilon \rfloor},\; |V|\right)\right)$$

### 3.4 Iterative Deepening Depth-First Search (IDDFS)
For a single DLS call of depth limit $\ell$, the number of nodes generated is $\sum_{i=0}^{\ell} b^i = \frac{b^{\ell+1} - 1}{b - 1}$. Summing over $\ell = 0, 1, \dots, d$:
$$N_{\text{IDDFS}}(b, d) = \sum_{\ell=0}^{d} (d + 1 - \ell) b^\ell = (d+1)\cdot 1 + d\cdot b + (d-1)\cdot b^2 + \dots + 1\cdot b^d$$
Factoring out $b^d$:
$$N_{\text{IDDFS}}(b, d) = b^d \sum_{k=0}^{d} (k+1) b^{-k} \le b^d \left(\frac{b}{b - 1}\right)^2 = \Theta(b^d)$$
Space complexity only stores the current recursion stack and active path (`on_path`) of length at most $d + 1$:
$$S_{\text{IDDFS}} = \Theta(d) \quad (\text{or } O(b \cdot d) \text{ if sibling lists are materialized per frame})$$
Including preprocessing: $T_{\text{total, IDDFS}} = \Theta(|V| + |E| + b^d)$, $S_{\text{total, IDDFS}} = \Theta(|V| + |E|)$ for the graph plus $\Theta(d)$ search overhead.

---

## TASK 4 – Analyse Best, Average and Worst-Case Behaviour (4 Marks)

| Algorithm | Best Case | Average Case | Worst Case |
|---|---|---|---|
| **BFS** | **Start == Goal** ($d = 0$): $1$ node generated, $\Theta(1)$ search time. Or goal is the very first neighbor at depth $1$: $\Theta(b)$. | Goal at depth $d$ halfway through level $d$: generates $\approx \frac{b^{d+1}-1}{b-1} - \frac{b^d}{2} = \Theta(b^d)$ nodes. | **Goal unreachable** or last node at depth $d$: explores entire reachable component $\Theta(|V| + |E|)$ (or $\Theta(b^d)$). |
| **UCS** | **Start == Goal** ($C^* = 0$): $\Theta(1)$. Or direct cheap edge to goal while alternatives are expensive: $O(b \log b)$. | Goal reached after expanding roughly half of nodes with $g(n) \le C^*$: $O((|V|+|E|)\log |V|)$ bounded by $b^{1+\lfloor C^*/\epsilon \rfloor}$. | **Cheap-edge detours / unreachable goal**: many low-cost edges outside the goal path force UCS to expand almost all $|V|$ vertices before popping goal, costing $\Theta((|V|+|E|)\log |V|)$. |
| **IDDFS** | **Start == Goal**: $\Theta(1)$. Or goal on the leftmost branch at depth $d$ (minimal work at $\ell = d$, though $\ell < d$ still runs): $\Theta(b^{d-1})$. | Goal midway across depth $d$: $\Theta(b^d)$ nodes generated, $\Theta(d)$ space. | **Goal unreachable** or rightmost leaf at depth $d$ in a cyclic graph: re-explores prefixes up to `max_depth`, $\Theta(b^{\text{max\_depth}})$ time, still only $\Theta(\text{max\_depth})$ search memory. |

---

## TASK 5 – Perform Asymptotic Analysis (3 Marks)

- **BFS:** $T(N) = O(|V| + |E|)$ on finite graphs ($O(b^d)$ in tree form), $\Omega(1)$ (when $s_0 = g$), $\Theta(b^d)$ for fixed branching depth $d \le \log_b N$. Space: $O(|V|)$ / $\Theta(b^d)$.
- **UCS:** $T(N) = O((|V| + |E|)\log |V|)$, $\Omega(1)$, $\Theta(b^{1 + \lfloor C^*/\epsilon \rfloor})$ when $C^*$ is small. Space: $O(|V|)$.
- **IDDFS:** $T(N) = O(b^d)$, $\Omega(1)$, $\Theta(b^d)$ for depth $d$. Space: $\Theta(d)$ search memory ($O(1)$ relative to $|V|$).

**Limiting Factor from 1,000 to 1,000,000+ States:**
- For **BFS and UCS**, **memory** becomes the primary limiting factor as the hospital grows past $1,000,000+$ states: the frontier and `explored`/`closed` tables must hold $O(|V|)$ entries in RAM (at $N = 10^6$, frontier size alone reached $\sim 259,000$ entries, alongside $10^6$ closed/parent entries).
- For **IDDFS**, **time** is the limiting factor: search memory stays negligible ($O(d) \approx 13$ stack frames at $N = 10^6$), but without a global visited table, cycles in the hospital graph cause exponential path re-exploration if $d$ grows large.

---

## TASK 6 – Formulate the Recurrence Relation (3 Marks)

For `recursive_dls(u, limit)` in `src/search_algorithms.py`:
- **Original problem size:** remaining depth limit $\ell$ (where $\ell = d$ on the final IDDFS iteration).
- **Subproblem size:** $\ell - 1$ for each unvisited neighbor $v$.
- **Number of recursive calls:** at most $b$ (the branching factor / out-degree of $u$ excluding the parent on `on_path`).
- **Work outside recursive calls:** $O(1)$ for goal/limit checks plus $O(b)$ for iterating over `graph.adj[u]` and updating `path`/`on_path`.
- **Base case:** When $\ell = 0$ (or $u = \text{goal}$), no recursive calls are made: $T(0) = c_0 = \Theta(1)$.

Thus, the worst-case recurrence relation for a single DLS call of depth $\ell$ is:
$$T(\ell) = b \cdot T(\ell - 1) + c_1 b + c_0, \qquad T(0) = c_0$$
where $c_0, c_1 > 0$ are constants.

---

## TASK 7 – Solve the Recurrence Relation (4 Marks)

We solve $T(\ell) = b \cdot T(\ell - 1) + c \cdot b$ (with $T(0) = c_0$, $c = c_1 + c_0/b$) using the **Iteration (Expansion) Method**, which is directly applicable because each step reduces $\ell$ by $1$ with a uniform branching factor $b > 1$:

$$\begin{aligned}
T(\ell) &= b \cdot T(\ell - 1) + c b \\
        &= b \big(b \cdot T(\ell - 2) + c b\big) + c b = b^2 T(\ell - 2) + c(b^2 + b) \\
        &= b^3 T(\ell - 3) + c(b^3 + b^2 + b) \\
        &\;\;\vdots \\
        &= b^\ell T(0) + c \sum_{i=1}^{\ell} b^i \\
        &= c_0 b^\ell + c b \frac{b^\ell - 1}{b - 1} \\
        &= \Theta(b^\ell)
\end{aligned}$$

**Interpretation & Extension to IDDFS:**
- As depth $\ell$ or branching factor $b$ increases, runtime grows exponentially as $\Theta(b^\ell)$.
- Extending to **Iterative Deepening** ($\ell = 0, 1, \dots, d$):
$$T_{\text{IDDFS}}(d) = \sum_{\ell=0}^{d} T(\ell) = \sum_{\ell=0}^{d} \Theta(b^\ell) = \Theta\left(\frac{b^{d+1} - 1}{b - 1}\right) = \Theta(b^d)$$
Because the geometric series is dominated by its final term $\ell = d$, repeating DLS from $0$ to $d$ adds only a constant overhead factor $\frac{b}{b-1}$ (for $b=3$, at most $1.5\times$ the work of a single depth-$d$ search) while preserving $\Theta(d)$ space.

---

## TASK 8 – Implement and Test the Algorithms (4 Marks)

All algorithms are implemented in Python 3.14 in [`src/search_algorithms.py`](src/search_algorithms.py) and tested on deterministic seeded graphs (`seed = 42`, branching factor $b = 3$, $8\%$ cross-corridor edges, travel times $5\text{–}40\text{ s}$) via [`src/run_experiments.py`](src/run_experiments.py) and [`tests/test_search.py`](tests/test_search.py).

**Unit Test Verification (`pytest tests/test_search.py -v`):** `4 passed in 1.36s` (`test_start_equals_goal`, `test_reachable_goal_and_optimality`, `test_unreachable_goal`, `test_day4_belief_search`).

**Edge-Case Validation ($N = 1,000$, `seed = 42`):**

| Test Case | Algorithm | Found | Depth | Path Cost (s) | Nodes Generated |
|---|---|---|---|---|---|
| **Reachable Goal** (`goal = 478`) | BFS | `True` | 6 | 94 | 498 |
| **Reachable Goal** (`goal = 478`) | UCS | `True` | 6 | 94 | 957 |
| **Reachable Goal** (`goal = 478`) | IDDFS | `True` | 6 | 94 | 899 |
| **Unreachable Goal** (`goal = 999`) | BFS | `False` | -1 | -1 | 999 |
| **Unreachable Goal** (`goal = 999`) | UCS | `False` | -1 | -1 | 1,020 |
| **Unreachable Goal** (`goal = 999`) | IDDFS | `False` | -1 | -1 | 6,287 |
| **Start == Goal** (`goal = 0`) | BFS / UCS / IDDFS | `True` | 0 | 0 | 1 |

---

## TASK 9 – Record Experimental Performance (3 Marks)

Execution times are averaged over **5 runs** per configuration (`seed = 42`).

| States ($N$) | Goal Depth ($d$) | Algorithm | Depth | Cost (s) | Optimal? | Nodes Generated | Nodes Expanded | Max Frontier | Mean Time (s) |
|---|---|---|---|---|---|---|---|---|---|
| **1,000** | 6 | BFS | 6 | 94 | Yes | 498 | 181 | 317 | 0.00161 |
| **1,000** | 6 | UCS | 6 | 94 | Yes | 957 | 672 | 356 | 0.00563 |
| **1,000** | 6 | IDDFS | 6 | 94 | Yes | 899 | 297 | **7** | 0.00228 |
| **10,000** | 8 | BFS | 8 | 153 | Yes | 8,537 | 3,101 | 5,436 | 0.01548 |
| **10,000** | 8 | UCS | 8 | 153 | Yes | 10,113 | 9,507 | 3,388 | 0.11095 |
| **10,000** | 8 | IDDFS | 8 | 153 | Yes | 17,917 | 5,822 | **9** | 0.05220 |
| **100,000** | 10 | BFS | 10 | 97 | Yes | 71,430 | 23,810 | 47,620 | 0.13405 |
| **100,000** | 10 | UCS | 10 | 97 | Yes | **5,930** | **1,986** | 3,935 | **0.05152** |
| **100,000** | 10 | IDDFS | 10 | 97 | Yes | 146,572 | 45,834 | **11** | 0.42311 |
| **1,000,000** | 12 | BFS | 12 | 237 | Yes | 389,167 | 129,870 | 259,297 | **0.69241** |
| **1,000,000** | 12 | UCS | 12 | 237 | Yes | 1,010,751 | 959,026 | 256,734 | 20.65779 |
| **1,000,000** | 12 | IDDFS | 12 | 237 | Yes | 980,519 | 306,294 | **13** | 1.89736 |

### Log-Scale Performance Plots

![Execution Time Scaling](results/runtime_comparison.png)
![Nodes Generated Scaling](results/nodes_comparison.png)
![Memory Proxy Scaling](results/memory_comparison.png)

---

## TASK 10 – Compare Theory with Experimental Behaviour (4 Marks)

1. **Agreement with Theoretical Growth:**
   - **BFS** and **IDDFS** follow the predicted $\Theta(b^d)$ node-generation curve closely on the log-log plot: as $N$ grows $10\times$ per step ($10^3 \to 10^6$) and $d$ increases by $2$ ($6 \to 12$), `nodes_generated` increases by roughly $b^2 \approx 9\text{–}15\times$ per step.
   - **IDDFS** exhibits the exact $\Theta(d)$ memory bound predicted: `max_frontier_size` grows linearly as `7 -> 9 -> 11 -> 13` ($d + 1$), whereas **BFS** and **UCS** grow exponentially to `259,297` and `256,734` at $N = 1,000,000$.
2. **Why UCS Fluctuated Between $N = 100,000$ and $N = 1,000,000$:**
   - At $N = 100,000$, the goal (`71429`) happened to have a low optimal travel time ($C^* = 97\text{ s}$), so UCS expanded only `1,986` nodes (`0.05152 s`) — **faster than BFS** (`0.13405 s`).
   - At $N = 1,000,000$, the goal (`382459`) had $C^* = 237\text{ s}$, forcing UCS to expand `959,026` nodes (`20.65779 s`) because many shorter/cheaper paths in the graph had $g(n) < 237$! This directly confirms the theoretical bound $O(b^{1 + \lfloor C^*/\epsilon \rfloor})$ and shows the $O(\log |V|)$ heap overhead in Python.
3. **Why IDDFS Generated More Nodes Than BFS:**
   - At $N = 1,000,000$, IDDFS generated `980,519` nodes vs. BFS's `389,167` ($\sim 2.5\times$ more) due to (a) iterative re-expansion of levels $0 \dots d-1$ and (b) $8\%$ cross-corridor cycles causing the same node to be reached via multiple simple paths without a global `closed` set.

---

## TASK 11 – Recommend and Defend the Final Design (4 Marks)

**Recommendation:** Use **Uniform-Cost Search (UCS)** for normal hospital operations up to $1,000,000$ states when **travel-time optimality** is required and sufficient RAM ($\sim 450\text{ MB}$ in Python, $<100\text{ MB}$ in C++/Rust) is available; pair it with **IDDFS** as a **low-memory fallback** on resource-constrained embedded robot controllers.

**Justification from Our Evidence:**
- **Cost Optimality:** Hospital corridors ($5\text{–}25\text{ s}$) and lifts ($15\text{–}40\text{ s}$) have non-uniform weights; only UCS guarantees the minimum travel-time route $C^*$.
- **Runtime vs. Memory Trade-off:** At $N = 100,000$, UCS was the fastest algorithm (`0.05152 s`). At $N = 1,000,000$, UCS took `20.66 s` in pure Python for a high-$C^*$ goal, while BFS took `0.69 s` and IDDFS took `1.90 s` with only **13 stack frames** of search memory.
- **Practicality at Scale:** Preprocessing ($O(|V| + |E|)$, `8.20 s` once at startup for $10^6$ states) is amortized over thousands of deliveries.

---

## TASK 12 – Re-evaluate and Adapt the Design (Day-4 Design Challenge, 8 Marks)

### A. Impact Analysis (2 Marks)
- **Violated Assumptions:** The environment is **no longer fully observable** and the initial state is **no longer a single known node** $s_0$. Instead, after a power restart/sensor fault, the robot only knows it is at one of $k$ possible junctions $B_0 = \{s_1, \dots, s_k\} \subseteq V$.
- **Why Knowledge Forms Part of the State:** In a partially observable environment, the agent cannot condition its actions on the true physical state $s$ (which is hidden); it must track and act upon its **belief state** $B \subseteq V$ — the set of all physical locations consistent with its action and observation history.

### B. Evaluation of Original Design (2 Marks)
- **Can Original BFS/UCS/IDDFS Be Applied Directly?** No — standard single-state search assumes a deterministic starting node $s_0$ and produces an open-loop path from $s_0$. Executing a single-state path from the wrong actual location causes collisions or delivery failure.
- **What a "State" Becomes & Search-Space Size:** A state becomes a belief state $B \in 2^V$ (non-empty subset of $V$). Even restricted to $k$ possible starting locations, a sensorless action sequence can map $k$ locations onto up to $\binom{|V|}{k}$ or $O(|V|^k)$ distinct belief subsets (and up to $2^{|V|} - 1$ in general). Thus, running the original single-state design unmodified is **unacceptable**.

### C. Adaptation / Redesign (2 Marks)
We **REDESIGN** the planner to **Belief-State Search**, comparing two variants in [`src/belief_state_search.py`](src/belief_state_search.py):
1. **Sensorless (Conformant) Belief-State BFS:** Searches over belief sets $B \subseteq V$ using deterministic port actions until $B = \{\text{docking\_station}\}$.
2. **Local-Sensor + Belief-State Search (Recommended Adaptation):** Uses intact local sensors (corridor degree / landmark quadrant) to partition the initial belief $B_0$ into disjoint sub-beliefs $B_o$ before/during motion, collapsing uncertainty immediately.

### D. Evidence-Based Defence (2 Marks)

Experimental results on a 36-junction hospital grid (`seed = 42`, docking station = node `0`) for $k \in \{2, 4, 8\}$:

| $k$ | Strategy | Found | Plan Length | Belief States Generated | Belief States Expanded | Time (s) |
|---|---|---|---|---|---|---|
| **2** | Sensorless (Conformant) | `True` | 5 | 85 | 44 | 0.00098 |
| **2** | Local-Sensor + Belief | `True` | 4 | **37** | **13** | 0.00055 |
| **4** | Sensorless (Conformant) | `True` | 9 | 1,574 | 629 | 0.63906 |
| **4** | Local-Sensor + Belief | `True` | 8 | **233** | **82** | 0.00224 |
| **8** | Sensorless (Conformant) | `True` | 11 | 35,144 | 10,879 | 0.54812 |
| **8** | Local-Sensor + Belief | `True` | 10 | **170** | **55** | 0.00205 |

![Day-4 Belief-State Comparison](results/day4_belief_comparison.png)

**Defence:** Pure sensorless conformant search suffers exponential belief-space blowup (`85 -> 1,574 -> 35,144` belief states as $k$ grows from $2 \to 8$). By redesigning the agent to fuse **local landmark/degree sensing with belief-state search**, belief-state generation drops by **$206\times$** at $k = 8$ (`170` vs. `35,144`) and runtime stays under `2.3 ms`, making the adapted design practical and safe for hospital deployment.
