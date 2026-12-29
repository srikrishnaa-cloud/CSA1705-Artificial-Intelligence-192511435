# Task 1 – Design the Agent and the Search Algorithms (5 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

## 1.1 PEAS Description & Environment Classification

| Component | Hospital Medicine-Delivery Robot Specification |
|---|---|
| **P (Performance Measure)** | Successful, timely medicine delivery to the requested ward; minimum total travel time (seconds); zero collisions; low onboard compute/memory usage. |
| **E (Environment)** | Multi-block hospital graph of junctions, corridors, lifts, and ward doors ($1,000 \to 1,000,000+$ locations) with positive travel-time edge weights. |
| **A (Actuators)** | Differential-drive wheel motors (move along corridor/junction edge), lift interface/door-open signal, medicine-bay lock/dispenser. |
| **S (Sensors)** | Localisation sensor (odometry/beacons/RFID), corridor obstacle/bumper sensors, ward-door barcode/RFID reader (intermittent fault introduced on Day 4). |

**Environment Classification (Baseline):**
1. **Fully Observable:** Under normal sensor operation, the robot knows its exact junction/node in the hospital map. *(Becomes Partially Observable on Day 4.)*
2. **Deterministic:** Selecting a valid corridor/lift transition from node $u$ to $v$ reliably moves the robot to $v$ with known travel-time cost $c(u, v)$.
3. **Sequential:** Current routing decisions affect future reachable junctions and total accumulated travel time.
4. **Static:** The hospital floor plan and corridor travel times do not change while the robot is planning its route.
5. **Discrete:** Locations are modeled as finite graph vertices $V$ and movements as discrete edge transitions $E$.
6. **Single-Agent:** Route planning treats only the delivery robot as an active decision-making agent.

---

## 1.2 AI View & Relation to Early History of AI Problem Solving

The robot follows the **Acting Rationally** view of AI (the *rational-agent approach*): given its percepts and map, it selects a sequence of actions that maximizes its expected performance measure (minimizing travel time to the target ward). Rather than mimicking human thought processes or human-like behavior, it is a **problem-solving agent** that formulates a goal, searches over an abstract state-space graph, and executes the resulting plan.

This connects directly to the early history of AI problem solving (Newell & Simon's *General Problem Solver* and state-space search in the late 1950s–1960s), which established that complex physical tasks can be solved systematically by separating **problem formulation** (states, operators, goal test) from **domain-independent search algorithms** (BFS, DFS, Dijkstra/UCS).

---

## 1.3 Formal Problem Formulation

- **States ($S$):** All navigable hospital locations $V = \{0, 1, \dots, N - 1\}$ (junctions, corridors, lifts, ward doors).
- **Initial State ($s_0$):** Node `0` (Central Pharmacy).
- **Actions ($\text{Actions}(s)$):** Traverse any outgoing edge $(s, v) \in E$ to an adjacent location $v$.
- **Transition Model ($\text{Result}(s, a)$):** Moving along edge $(s, v)$ deterministically transitions the robot from state $s$ to state $v$.
- **Goal Test ($\text{GoalTest}(s)$):** True if $s = s_{\text{goal}}$ (the requested ward).
- **Path Cost ($g(n)$):** Sum of positive travel-time weights along the path: $g(n) = \sum_{(u,v) \in \text{path}} c(u, v)$ with $c(u, v) \ge \epsilon > 0$.

---

## 1.4 Three Distinct Uninformed Search Strategies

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

### Pseudocode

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

- Implementation: [`../src/search_algorithms.py`](../src/search_algorithms.py)
