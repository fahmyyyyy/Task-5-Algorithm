#!/usr/bin/env python3
"""Cairo Metro route finder: CS314 Greedy Algorithms, project 4.

Usage:
    python main.py                        # asks for the two stations
    python main.py Dokki "Ain Shams"      # fastest route
    python main.py Dokki Helwan --mode fewest
    python main.py --list                 # print the lines and stations

Times are approximate sample data, not an official timetable.
"""

import argparse
import sys
from difflib import get_close_matches
from typing import List, Optional

from dijkstra import NoRouteError, Route, UnknownStationError, shortest_path
from graph import build_graph
from metro_data import ALIASES, LINES, all_station_names, line_names_for_station, normalise_name


def resolve_station(text: str, stations: List[str]) -> str:
    """Turn what the user typed into a station name, or explain why we cannot."""
    wanted = normalise_name(text)
    if not wanted:
        raise UnknownStationError("empty station name")

    exact = {normalise_name(s): s for s in stations}
    if wanted in exact:
        return exact[wanted]
    if wanted in ALIASES and ALIASES[wanted] in stations:
        return ALIASES[wanted]

    partial = [s for s in stations if wanted in normalise_name(s)]
    if len(partial) == 1:
        return partial[0]
    if len(partial) > 1:
        raise UnknownStationError(
            f"'{text}' matches more than one station: " + ", ".join(sorted(partial))
        )

    close = get_close_matches(wanted, [normalise_name(s) for s in stations], n=3, cutoff=0.6)
    by_normal = {normalise_name(s): s for s in stations}
    hint = ", ".join(by_normal[c] for c in close if c in by_normal)
    message = f"Unknown station: {text}"
    if hint:
        message += f". Did you mean: {hint}?"
    raise UnknownStationError(message)


def format_route(route: Route) -> str:
    """Plain-text report of a route."""
    lines = []
    label = "fastest (least travel time)" if route.mode == "fastest" else "fewest stops"
    lines.append("From : " + route.start)
    lines.append("To   : " + route.target)
    lines.append("Mode : " + label)
    lines.append("")

    if len(route.segments) == 1 and route.stops == 0:
        lines.append("Same station, nothing to ride.")
        return "\n".join(lines)

    for index, segment in enumerate(route.segments):
        first, last = segment.stations[0], segment.stations[-1]
        lines.append(
            f"{segment.line}: {first} -> {last}"
            f"  ({segment.stops} stops, ~{segment.minutes} min)"
        )
        lines.append("  " + " -> ".join(segment.stations))
        if index < len(route.segments) - 1:
            next_line = route.segments[index + 1].line
            lines.append(f"  Transfer at {last} to {next_line}")
        lines.append("")

    total_stops = f"{route.stops} stops"
    transfers = f"{route.transfers} transfer" + ("" if route.transfers == 1 else "s")
    lines.append(f"Total: {total_stops}, {transfers}, ~{route.total_minutes} min")
    lines.append(f"Path: {len(route.stations)} stations from {route.start} to {route.target}")
    return "\n".join(lines)


def print_lines() -> None:
    print("Cairo Metro, as loaded in this project (approximate data)\n")
    for line in LINES:
        stations = line["stations"]
        print(f"{line['name']} ({len(stations)} stations): {stations[0]} -> {stations[-1]}")
        print("  " + ", ".join(stations))
        print()
    interchanges = [s for s in all_station_names() if len(line_names_for_station(s)) > 1]
    print("Interchanges: " + ", ".join(interchanges))


def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except EOFError:
        return ""


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Find a Cairo Metro route with Dijkstra.")
    parser.add_argument("start", nargs="?", help="station you are at")
    parser.add_argument("target", nargs="?", help="station you want to reach")
    parser.add_argument("--mode", choices=("fastest", "fewest"), default="fastest",
                        help="fastest = least time (default), fewest = fewest stops")
    parser.add_argument("--list", action="store_true", help="print all lines and stations")
    args = parser.parse_args(argv)

    if args.list:
        print_lines()
        return 0

    stations = all_station_names()
    start_text = args.start or ask("From station: ")
    target_text = args.target or ask("To station:   ")

    try:
        start = resolve_station(start_text, stations)
        target = resolve_station(target_text, stations)
    except UnknownStationError as error:
        print(error)
        return 2

    graph = build_graph()
    try:
        route = shortest_path(graph, start, target, args.mode)
    except (UnknownStationError, NoRouteError) as error:
        print(error)
        return 2

    print()
    print(format_route(route))
    print()
    print("Times are approximate sample data, not an official timetable.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
