# Task 7 – Solve the Recurrence Relation (4 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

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

## Interpretation & Extension to Iterative Deepening (IDDFS)

- As depth $\ell$ or branching factor $b$ increases, runtime grows exponentially as $\Theta(b^\ell)$.
- Extending to **Iterative Deepening** ($\ell = 0, 1, \dots, d$):
$$T_{\text{IDDFS}}(d) = \sum_{\ell=0}^{d} T(\ell) = \sum_{\ell=0}^{d} \Theta(b^\ell) = \Theta\left(\frac{b^{d+1} - 1}{b - 1}\right) = \Theta(b^d)$$
Because the geometric series is dominated by its final term $\ell = d$, repeating DLS from $0$ to $d$ adds only a constant overhead factor $\frac{b}{b-1}$ (for $b=3$, at most $1.5\times$ the work of a single depth-$d$ search) while preserving $\Theta(d)$ space.
