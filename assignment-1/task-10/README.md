# Task 10 – Compare Theory with Experimental Behaviour (4 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

1. **Agreement with Theoretical Growth:**
   - **BFS** and **IDDFS** follow the predicted $\Theta(b^d)$ node-generation curve closely on the log-log plot: as $N$ grows $10\times$ per step ($10^3 \to 10^6$) and $d$ increases by $2$ ($6 \to 12$), `nodes_generated` increases by roughly $b^2 \approx 9\text{–}15\times$ per step.
   - **IDDFS** exhibits the exact $\Theta(d)$ memory bound predicted: `max_frontier_size` grows linearly as `7 -> 9 -> 11 -> 13` ($d + 1$), whereas **BFS** and **UCS** grow exponentially to `259,297` and `256,734` at $N = 1,000,000$.

2. **Why UCS Fluctuated Between $N = 100,000$ and $N = 1,000,000$:**
   - At $N = 100,000$, the goal (`71429`) happened to have a low optimal travel time ($C^* = 97\text{ s}$), so UCS expanded only `1,986` nodes (`0.05152 s`) — **faster than BFS** (`0.13405 s`).
   - At $N = 1,000,000$, the goal (`382459`) had $C^* = 237\text{ s}$, forcing UCS to expand `959,026` nodes (`20.65779 s`) because many shorter/cheaper paths in the graph had $g(n) < 237$! This directly confirms the theoretical bound $O(b^{1 + \lfloor C^*/\epsilon \rfloor})$ and shows the $O(\log |V|)$ heap overhead in Python.

3. **Why IDDFS Generated More Nodes Than BFS:**
   - At $N = 1,000,000$, IDDFS generated `980,519` nodes vs. BFS's `389,167` ($\sim 2.5\times$ more) due to (a) iterative re-expansion of levels $0 \dots d-1$ and (b) $8\%$ cross-corridor cycles causing the same node to be reached via multiple simple paths without a global `closed` set.
