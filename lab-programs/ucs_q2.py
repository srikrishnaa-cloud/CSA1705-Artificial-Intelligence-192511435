import heapq

def ucs(graph, start, goal):
    pq = [(0, start, [start])]
    visited = set()

    while pq:
        cost, node, path = heapq.heappop(pq)

        if node == goal:
            return path, cost

        if node in visited:
            continue
        visited.add(node)

        for neighbor, weight in graph[node]:
            if neighbor not in visited:
                heapq.heappush(pq, (cost + weight, neighbor, path + [neighbor]))

    return None, float("inf")


graph = {
    'V1': [('V2', 8), ('V3', 4)],
    'V2': [('V1', 8), ('V3', 2), ('V4', 7), ('V5', 3)],
    'V3': [('V1', 4), ('V2', 2), ('V4', 1), ('V5', 6)],
    'V4': [('V2', 7), ('V3', 1), ('V5', 4), ('V6', 8)],
    'V5': [('V2', 3), ('V3', 6), ('V4', 4), ('V6', 2)],
    'V6': [('V4', 8), ('V5', 2)]
}

path, cost = ucs(graph, 'V1', 'V6')
print("UCS Output (V1 to V6):")
print("  Path:", " -> ".join(path))
print("  Total Cost:", cost)
