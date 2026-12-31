def dfs(graph, start):
    visited = []
    stack = [start]

    while stack:
        node = stack.pop()
        if node not in visited:
            visited.append(node)
            # Push neighbors in reverse so leftmost is popped first (LIFO)
            for neighbor in reversed(graph[node]):
                if neighbor not in visited:
                    stack.append(neighbor)
    return visited


# Question 1: Tree (A to G) - Stack (LIFO)
graph1 = {
    'A': ['B', 'C'],
    'B': ['D', 'E'],
    'C': ['F', 'G'],
    'D': [],
    'E': [],
    'F': [],
    'G': []
}

# Question 2: Graph (0 to 7)
graph2 = {
    0: [1, 4],
    1: [2, 3],
    2: [],
    3: [],
    4: [5, 6],
    5: [7],
    6: [7],
    7: []
}

# Question 3: Graph (1 to 8)
graph3 = {
    1: [2, 3],
    2: [5, 6],
    3: [7, 4],
    4: [8],
    5: [],
    6: [],
    7: [],
    8: []
}

print("DFS Output (Graph 1 - A to G):", " -> ".join(dfs(graph1, 'A')))
print("DFS Output (Graph 2 - 0 to 7):", dfs(graph2, 0))
print("DFS Output (Graph 3 - 1 to 8):", dfs(graph3, 1))
