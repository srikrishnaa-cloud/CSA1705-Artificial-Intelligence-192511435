# Task 2 – Identify the Basic Operation (2 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

| Algorithm | Basic Operation | Where It Occurs | Why Appropriate & Scaling with State-Space Size |
|---|---|---|---|
| **BFS** | Neighbor check & `explored` lookup (`if v not in explored`) + queue enqueue | Inside the inner `for (v, w) in graph.adj[u]` loop | Every generated edge/node transition executes this $O(1)$ hash check once per explored vertex's edges; total executions scale with $\sum_{k=0}^{d-1} b^k \cdot b = O(b^d)$ up to $2|E|$. |
| **UCS** | Min-heap `heappop` / `heappush` relaxation (`heapq.heappush`) | Heap pop at loop start & relaxation inside `for (v, w)` | Priority-queue maintenance costs $O(\log |\text{frontier}|)$ per operation and dominates runtime as the frontier grows toward $|V|$. |
| **IDDFS (Recursive DLS)** | Recursive call `recursive_dls(v, limit - 1, ...)` (with `on_path` check) | Inside `for (v, w) in graph.adj[u]` | Each visited tree node at depth $\le \ell$ triggers one recursive frame; total calls across limits $0 \dots d$ scale as $\sum_{\ell=0}^{d} \sum_{i=0}^{\ell} b^i = O(b^d)$. |
