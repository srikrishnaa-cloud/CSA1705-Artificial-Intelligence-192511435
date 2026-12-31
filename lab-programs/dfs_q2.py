def dfs(graph, start):
    visited = []
    stack = [start]

    while stack:
        node = stack.pop()
        if node not in visited:
            visited.append(node)
            for neighbor in reversed(graph[node]):
                if neighbor not in visited:
                    stack.append(neighbor)
    return visited


graph = {
    0: [1, 4],
    1: [2, 3],
    2: [],
    3: [],
    4: [5, 6],
    5: [7],
    6: [7],
    7: []
}

print("DFS Output (0 to 7):", dfs(graph, 0))
