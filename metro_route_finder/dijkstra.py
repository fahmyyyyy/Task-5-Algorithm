"""Dijkstra's shortest path, written with a min-heap (heapq).

Why this is greedy: at every step we take the unfinished station with the
smallest known cost so far and settle it. Because all costs are positive, no
later route can reach that station more cheaply, so the greedy choice is safe.

Complexity: O((V + E) log V) with a binary heap, where V is the number of
(station, line) nodes and E the number of edges.
"""

import heapq
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from graph import Edge, Node, build_graph

MODES = ("fastest", "fewest")


class UnknownStationError(ValueError):
    """Raised when a station name is not in the network."""


class NoRouteError(RuntimeError):
    """Raised when no path connects the two stations."""


@dataclass
class Segment:
    """A run of stations on one line, without changing trains."""

    line: str
    stations: List[str]
    minutes: int
    stops: int


@dataclass
class Route:
    start: str
    target: str
    mode: str
    segments: List[Segment] = field(default_factory=list)
    total_minutes: int = 0
    stops: int = 0
    transfers: int = 0

    @property
    def stations(self) -> List[str]:
        """The full station list, transfer stations included once."""
        path: List[str] = []
        for segment in self.segments:
            for station in segment.stations:
                if not path or path[-1] != station:
                    path.append(station)
        return path


def edge_cost(edge: Edge, mode: str) -> Tuple[int, int]:
    """Cost of an edge as (stops, minutes).

    Dijkstra compares tuples element by element, so:
      - "fastest" keeps 0 in the stops slot: only time matters.
      - "fewest" puts 1 for each ride and 0 for a transfer: stops dominate,
        and time only breaks ties.
    """
    if mode == "fewest":
        return (0 if edge.is_transfer else 1, edge.minutes)
    return (0, edge.minutes)


def shortest_path(
    graph: Dict[Node, List[Edge]],
    start: str,
    target: str,
    mode: str = "fastest",
) -> Route:
    """Find the best route between two stations."""
    if mode not in MODES:
        raise ValueError("mode must be one of: " + ", ".join(MODES))

    start_nodes = [node for node in graph if node[0] == start]
    target_nodes = [node for node in graph if node[0] == target]
    if not start_nodes:
        raise UnknownStationError(start)
    if not target_nodes:
        raise UnknownStationError(target)

    # Same station: nothing to do.
    if start == target:
        line = start_nodes[0][1]
        return Route(start=start, target=target, mode=mode,
                     segments=[Segment(line, [start], 0, 0)])

    best: Dict[Node, Tuple[int, int]] = {node: (0, 0) for node in start_nodes}
    came_from: Dict[Node, Node] = {}
    heap: List[Tuple[Tuple[int, int], Node]] = [((0, 0), node) for node in start_nodes]
    heapq.heapify(heap)

    end: Optional[Node] = None
    while heap:
        cost, node = heapq.heappop(heap)
        if cost > best.get(node, cost):
            continue  # stale entry, a cheaper way to this node was found
        if node[0] == target:
            end = node
            break
        for edge in graph[node]:
            new_cost = (
                cost[0] + edge_cost(edge, mode)[0],
                cost[1] + edge.minutes,
            )
            if edge.target not in best or new_cost < best[edge.target]:
                best[edge.target] = new_cost
                came_from[edge.target] = node
                heapq.heappush(heap, (new_cost, edge.target))

    if end is None:
        raise NoRouteError(f"No route between {start} and {target}")

    # Walk the parent pointers back to a start node.
    node_path: List[Node] = [end]
    while node_path[-1] in came_from:
        node_path.append(came_from[node_path[-1]])
    node_path.reverse()

    return _build_route(node_path, graph, start, target, mode)


def _build_route(
    node_path: List[Node],
    graph: Dict[Node, List[Edge]],
    start: str,
    target: str,
    mode: str,
) -> Route:
    """Turn a list of (station, line) nodes into readable segments."""
    edge_lookup: Dict[Tuple[Node, Node], Edge] = {}
    for node, edges in graph.items():
        for edge in edges:
            edge_lookup[(node, edge.target)] = edge

    route = Route(start=start, target=target, mode=mode)
    current: Optional[Segment] = None

    for first, second in zip(node_path, node_path[1:]):
        edge = edge_lookup[(first, second)]
        route.total_minutes += edge.minutes
        if edge.is_transfer:
            route.transfers += 1
            current = None  # next ride starts a new segment
            continue
        route.stops += 1
        if current is None:
            current = Segment(edge.line, [first[0], second[0]], edge.minutes, 1)
            route.segments.append(current)
        else:
            current.stations.append(second[0])
            current.minutes += edge.minutes
            current.stops += 1

    if not route.segments:
        route.segments.append(Segment(node_path[0][1], [start], 0, 0))
    return route
