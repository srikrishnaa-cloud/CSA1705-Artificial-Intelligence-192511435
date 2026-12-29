# Task 5 – Perform Asymptotic Analysis (3 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

## Asymptotic Bounds

- **BFS:** $T(N) = O(|V| + |E|)$ on finite graphs ($O(b^d)$ in tree form), $\Omega(1)$ (when $s_0 = g$), $\Theta(b^d)$ for fixed branching depth $d \le \log_b N$. Space: $O(|V|)$ / $\Theta(b^d)$.
- **UCS:** $T(N) = O((|V| + |E|)\log |V|)$, $\Omega(1)$, $\Theta(b^{1 + \lfloor C^*/\epsilon \rfloor})$ when $C^*$ is small. Space: $O(|V|)$.
- **IDDFS:** $T(N) = O(b^d)$, $\Omega(1)$, $\Theta(b^d)$ for depth $d$. Space: $\Theta(d)$ search memory ($O(1)$ relative to $|V|$).

## Limiting Factor from 1,000 to 1,000,000+ States

- For **BFS and UCS**, **memory** becomes the primary limiting factor as the hospital grows past $1,000,000+$ states: the frontier and `explored`/`closed` tables must hold $O(|V|)$ entries in RAM (at $N = 10^6$, frontier size alone reached $\sim 259,000$ entries, alongside $10^6$ closed/parent entries).
- For **IDDFS**, **time** is the limiting factor: search memory stays negligible ($O(d) \approx 13$ stack frames at $N = 10^6$), but without a global visited table, cycles in the hospital graph cause exponential path re-exploration if $d$ grows large.
