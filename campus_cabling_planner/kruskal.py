"""Kruskal's minimum spanning tree, using Union-Find.

Greedy idea: sort every candidate cable by cost, then walk down the list and
keep a cable whenever it joins two buildings that are not connected yet.
Cheap cables are always taken first, and a cable that would close a loop is
skipped because every building is already reachable without it.

Complexity: O(E log E) for the sort plus O(E * a(V)) for the Union-Find work.
"""

from union_find import UnionFind


class NoSpanningTree(ValueError):
    """Raised when the buildings cannot all be connected with the given cables."""


def kruskal(buildings, cables, trace=False):
    """Return (chosen cables, total cost, trace lines)."""
    forest = UnionFind(buildings)
    chosen = []
    total = 0
    log = []

    for first, second, cost in sorted(cables, key=lambda cable: cable[2]):
        label = f"{first} - {second}"
        unit = "unit" if cost == 1 else "units"
        if forest.union(first, second):
            chosen.append((first, second, cost))
            total += cost
            if trace:
                log.append(f"take   {label:<30} ({cost} {unit})")
            if len(chosen) == len(buildings) - 1:
                if trace:
                    log.append(f"done   all {len(buildings)} buildings connected "
                               f"with {len(chosen)} cables")
                break
        elif trace:
            log.append(f"skip   {label:<30} ({cost} {unit}, would close a loop)")

    if len(chosen) != len(buildings) - 1:
        raise NoSpanningTree(
            f"Only {len(chosen)} of {len(buildings) - 1} cables could be laid; "
            "the campus is not fully connected with these routes."
        )
    return chosen, total, log
