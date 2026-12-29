# Task 9 – Record Experimental Performance (3 Marks)

**Course:** CSA1705 – Artificial Intelligence | **Student:** Srikrishna P (`192511435`)

---

Execution times are averaged over **5 runs** per configuration (`seed = 42`). Raw data: [`../results/benchmark_results.json`](../results/benchmark_results.json).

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

## Log-Scale Performance Plots

![Execution Time Scaling](../results/runtime_comparison.png)
![Nodes Generated Scaling](../results/nodes_comparison.png)
![Memory Proxy Scaling](../results/memory_comparison.png)
