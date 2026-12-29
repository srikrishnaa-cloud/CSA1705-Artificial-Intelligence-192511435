# Task 11 – Recommend and Defend the Final Design (4 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

**Recommendation:** Use **Uniform-Cost Search (UCS)** for normal hospital operations up to $1,000,000$ states when **travel-time optimality** is required and sufficient RAM ($\sim 450\text{ MB}$ in Python, $<100\text{ MB}$ in C++/Rust) is available; pair it with **IDDFS** as a **low-memory fallback** on resource-constrained embedded robot controllers.

**Justification from Our Evidence:**
- **Cost Optimality:** Hospital corridors ($5\text{–}25\text{ s}$) and lifts ($15\text{–}40\text{ s}$) have non-uniform weights; only UCS guarantees the minimum travel-time route $C^*$.
- **Runtime vs. Memory Trade-off:** At $N = 100,000$, UCS was the fastest algorithm (`0.05152 s`). At $N = 1,000,000$, UCS took `20.66 s` in pure Python for a high-$C^*$ goal, while BFS took `0.69 s` and IDDFS took `1.90 s` with only **13 stack frames** of search memory.
- **Practicality at Scale:** Preprocessing ($O(|V| + |E|)$, `8.20 s` once at startup for $10^6$ states) is amortized over thousands of deliveries.
