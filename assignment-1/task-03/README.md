# Task 3 – Derive the Time- and Space-Complexity Functions Mathematically (6 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

Let:
- $b$ = branching factor (in our hospital backbone, $b \approx 3$, slightly higher with cross-corridors),
- $d$ = shallowest-goal depth (number of edges),
- $m$ = maximum path depth in the search space,
- $C^*$ = optimal path cost, $\epsilon > 0$ = minimum edge travel-time cost ($\epsilon = 5\text{ s}$).

## 3.1 Preprocessing Cost
Building the adjacency list from $|V|$ locations and $|E|$ corridors takes:
$$T_{\text{prep}}(|V|, |E|) = \Theta(|V| + |E|), \qquad S_{\text{prep}}(|V|, |E|) = \Theta(|V| + |E|)$$

## 3.2 Breadth-First Search (BFS)
At depth $i$, BFS generates $b^i$ nodes. With early goal testing at depth $d$, in the worst case it generates all nodes up to depth $d$:
$$N_{\text{BFS}}(b, d) = 1 + b + b^2 + \dots + b^d = \frac{b^{d+1} - 1}{b - 1} = \Theta(b^d)$$
In a finite graph with an `explored` set, at most $|V|$ nodes and $2|E|$ edge checks occur, so:
$$T_{\text{BFS}} = \Theta(\min(b^d, |V| + |E|)), \qquad S_{\text{BFS}} = \Theta(\min(b^d, |V|))$$
Including preprocessing: $T_{\text{total, BFS}} = \Theta(|V| + |E| + \min(b^d, |V| + |E|)) = \Theta(|V| + |E|)$ when $b^d \ge |V|$.

## 3.3 Uniform-Cost Search (UCS)
UCS expands all nodes whose path cost $g(n) < C^*$, and up to depth $\lfloor C^* / \epsilon \rfloor + 1$:
$$N_{\text{UCS}} \le 1 + b + b^2 + \dots + b^{\lfloor C^*/\epsilon \rfloor} = O\left(b^{1 + \lfloor C^*/\epsilon \rfloor}\right)$$
Each heap push/pop on a frontier of size $F \le |V|$ costs $O(\log F)$, giving:
$$T_{\text{UCS}} = O\left(\min\left(b^{1 + \lfloor C^*/\epsilon \rfloor},\; (|V| + |E|)\log |V|\right)\right), \qquad S_{\text{UCS}} = O\left(\min\left(b^{1 + \lfloor C^*/\epsilon \rfloor},\; |V|\right)\right)$$

## 3.4 Iterative Deepening Depth-First Search (IDDFS)
For a single DLS call of depth limit $\ell$, the number of nodes generated is $\sum_{i=0}^{\ell} b^i = \frac{b^{\ell+1} - 1}{b - 1}$. Summing over $\ell = 0, 1, \dots, d$:
$$N_{\text{IDDFS}}(b, d) = \sum_{\ell=0}^{d} (d + 1 - \ell) b^\ell = (d+1)\cdot 1 + d\cdot b + (d-1)\cdot b^2 + \dots + 1\cdot b^d$$
Factoring out $b^d$:
$$N_{\text{IDDFS}}(b, d) = b^d \sum_{k=0}^{d} (k+1) b^{-k} \le b^d \left(\frac{b}{b - 1}\right)^2 = \Theta(b^d)$$
Space complexity only stores the current recursion stack and active path (`on_path`) of length at most $d + 1$:
$$S_{\text{IDDFS}} = \Theta(d) \quad (\text{or } O(b \cdot d) \text{ if sibling lists are materialized per frame})$$
Including preprocessing: $T_{\text{total, IDDFS}} = \Theta(|V| + |E| + b^d)$, $S_{\text{total, IDDFS}} = \Theta(|V| + |E|)$ for the graph plus $\Theta(d)$ search overhead.
