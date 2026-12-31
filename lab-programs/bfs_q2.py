from collections import deque

def bfs(graph, start):
    visited = []
    queue = deque([start])

    while queue:
        node = queue.popleft()
        if node not in visited:
            visited.append(node)
            for neighbor in graph[node]:
                if neighbor not in visited:
                    queue.append(neighbor)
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

print("BFS Output (0 to 7):", bfs(graph, 0))
