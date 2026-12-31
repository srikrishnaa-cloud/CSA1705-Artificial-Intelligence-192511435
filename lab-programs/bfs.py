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


# Question 1: Tree (A to G) - Queue (FIFO)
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

print("BFS Output (Graph 1 - A to G):", " -> ".join(bfs(graph1, 'A')))
print("BFS Output (Graph 2 - 0 to 7):", bfs(graph2, 0))
print("BFS Output (Graph 3 - 1 to 8):", bfs(graph3, 1))
