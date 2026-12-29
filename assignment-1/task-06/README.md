# Task 6 – Formulate the Recurrence Relation (3 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

For `recursive_dls(u, limit)` in [`../src/search_algorithms.py`](../src/search_algorithms.py):

- **Original problem size:** remaining depth limit $\ell$ (where $\ell = d$ on the final IDDFS iteration).
- **Subproblem size:** $\ell - 1$ for each unvisited neighbor $v$.
- **Number of recursive calls:** at most $b$ (the branching factor / out-degree of $u$ excluding the parent on `on_path`).
- **Work outside recursive calls:** $O(1)$ for goal/limit checks plus $O(b)$ for iterating over `graph.adj[u]` and updating `path`/`on_path`.
- **Base case:** When $\ell = 0$ (or $u = \text{goal}$), no recursive calls are made: $T(0) = c_0 = \Theta(1)$.

Thus, the worst-case recurrence relation for a single DLS call of depth $\ell$ is:
$$T(\ell) = b \cdot T(\ell - 1) + c_1 b + c_0, \qquad T(0) = c_0$$
where $c_0, c_1 > 0$ are constants.
