"""Union-Find (disjoint set) with path compression and union by size.

Kruskal needs one question answered very fast: "are these two buildings
already connected by cables I picked earlier?" Union-Find answers it in
almost constant time.
"""


class UnionFind:
    def __init__(self, items):
        self.parent = {item: item for item in items}
        self.size = {item: 1 for item in items}
        self.groups = len(self.parent)

    def find(self, item):
        """Return the representative of the group holding `item`."""
        root = item
        while self.parent[root] != root:
            root = self.parent[root]
        # Path compression: point everything on the way straight at the root.
        while self.parent[item] != root:
            self.parent[item], item = root, self.parent[item]
        return root

    def union(self, first, second):
        """Join two groups. Returns False if they were already joined."""
        root_a, root_b = self.find(first), self.find(second)
        if root_a == root_b:
            return False
        if self.size[root_a] < self.size[root_b]:
            root_a, root_b = root_b, root_a
        self.parent[root_b] = root_a
        self.size[root_a] += self.size[root_b]
        self.groups -= 1
        return True

    def connected(self, first, second):
        return self.find(first) == self.find(second)
