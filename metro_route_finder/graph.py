"""Build the metro graph that Dijkstra will search.

A node is a (station, line) pair, not just a station, so the search knows
which line you are standing on. That is what lets us charge a transfer time
when you switch lines at Sadat, Attaba, Nasser, Al-Shohadaa or Cairo
University.

Edges are undirected: a ride works in both directions.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple

from metro_data import (
    DEFAULT_HOP_MINUTES,
    HOP_MINUTES,
    LINES,
    TRANSFER_MINUTES,
)

Node = Tuple[str, str]  # (station, line)


@dataclass(frozen=True)
class Edge:
    """One move: ride to the next station, or walk to another line."""

    target: Node
    minutes: int
    line: str
    is_transfer: bool = False


def build_graph() -> Dict[Node, List[Edge]]:
    """Return an adjacency list for the whole network."""
    graph: Dict[Node, List[Edge]] = {}

    # 1. Ride edges along each line, in both directions.
    for line in LINES:
        name = line["name"]
        stations = line["stations"]
        for station in stations:
            graph.setdefault((station, name), [])
        for first, second in zip(stations, stations[1:]):
            minutes = HOP_MINUTES.get(frozenset((first, second)), DEFAULT_HOP_MINUTES)
            graph[(first, name)].append(Edge((second, name), minutes, name))
            graph[(second, name)].append(Edge((first, name), minutes, name))

    # 2. Transfer edges between the lines that call at the same station.
    lines_at_station: Dict[str, List[str]] = {}
    for station, name in graph:
        lines_at_station.setdefault(station, []).append(name)

    for station, names in lines_at_station.items():
        for name in names:
            for other in names:
                if name != other:
                    graph[(station, name)].append(
                        Edge((station, other), TRANSFER_MINUTES, other, is_transfer=True)
                    )

    return graph


def station_names() -> List[str]:
    """Every station in the graph, in a stable order."""
    names: List[str] = []
    for station, _line in build_graph():
        if station not in names:
            names.append(station)
    return names
