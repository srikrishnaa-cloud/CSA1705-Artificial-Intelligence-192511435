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
    1: [2, 3],
    2: [5, 6],
    3: [7, 4],
    4: [8],
    5: [],
    6: [],
    7: [],
    8: []
}

print("DFS Output (1 to 8):", dfs(graph, 1))
