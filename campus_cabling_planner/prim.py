"""Prim's minimum spanning tree, using a min-heap.

Same result as Kruskal, different greedy choice: grow one connected tree from
a starting building, and each time add the cheapest cable that leaves the tree.

Complexity: O(E log E) with this simple heap version.
"""

import heapq

from kruskal import NoSpanningTree


def prim(buildings, cables, start=None):
    """Return (chosen cables, total cost)."""
    if not buildings:
        return [], 0

    adjacency = {building: [] for building in buildings}
    for first, second, cost in cables:
        adjacency[first].append((cost, second))
        adjacency[second].append((cost, first))

    start = start or buildings[0]
    in_tree = {start}
    heap = [(cost, start, other) for cost, other in adjacency[start]]
    heapq.heapify(heap)

    chosen = []
    total = 0
    while heap and len(in_tree) < len(buildings):
        cost, source, target = heapq.heappop(heap)
        if target in in_tree:
            continue  # both ends already connected, this cable would close a loop
        in_tree.add(target)
        chosen.append((source, target, cost))
        total += cost
        for next_cost, neighbour in adjacency[target]:
            if neighbour not in in_tree:
                heapq.heappush(heap, (next_cost, target, neighbour))

    if len(in_tree) != len(buildings):
        raise NoSpanningTree("The campus is not fully connected with these routes.")
    return chosen, total
