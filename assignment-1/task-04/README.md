# Task 4 – Analyse Best, Average and Worst-Case Behaviour (4 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

| Algorithm | Best Case | Average Case | Worst Case |
|---|---|---|---|
| **BFS** | **Start == Goal** ($d = 0$): $1$ node generated, $\Theta(1)$ search time. Or goal is the very first neighbor at depth $1$: $\Theta(b)$. | Goal at depth $d$ halfway through level $d$: generates $\approx \frac{b^{d+1}-1}{b-1} - \frac{b^d}{2} = \Theta(b^d)$ nodes. | **Goal unreachable** or last node at depth $d$: explores entire reachable component $\Theta(|V| + |E|)$ (or $\Theta(b^d)$). |
| **UCS** | **Start == Goal** ($C^* = 0$): $\Theta(1)$. Or direct cheap edge to goal while alternatives are expensive: $O(b \log b)$. | Goal reached after expanding roughly half of nodes with $g(n) \le C^*$: $O((|V|+|E|)\log |V|)$ bounded by $b^{1+\lfloor C^*/\epsilon \rfloor}$. | **Cheap-edge detours / unreachable goal**: many low-cost edges outside the goal path force UCS to expand almost all $|V|$ vertices before popping goal, costing $\Theta((|V|+|E|)\log |V|)$. |
| **IDDFS** | **Start == Goal**: $\Theta(1)$. Or goal on the leftmost branch at depth $d$ (minimal work at $\ell = d$, though $\ell < d$ still runs): $\Theta(b^{d-1})$. | Goal midway across depth $d$: $\Theta(b^d)$ nodes generated, $\Theta(d)$ space. | **Goal unreachable** or rightmost leaf at depth $d$ in a cyclic graph: re-explores prefixes up to `max_depth`, $\Theta(b^{\text{max\_depth}})$ time, still only $\Theta(\text{max\_depth})$ search memory. |
