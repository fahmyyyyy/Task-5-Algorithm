#!/usr/bin/env python3
"""Campus Cabling Planner: CS314 Greedy Algorithms, project 1.

Builds the cheapest set of cables that connects all campus buildings.

Usage:
    python main.py            # Kruskal, with the full greedy trace
    python main.py --quiet    # just the result
    python main.py --prim     # also run Prim and compare
"""

import argparse
import sys
from typing import List, Optional

from campus_data import BUILDINGS, CANDIDATE_CABLES, metres
from kruskal import NoSpanningTree, kruskal
from prim import prim


def unit_word(cost: int) -> str:
    return "unit" if cost == 1 else "units"


def print_candidates() -> None:
    print(f"Buildings ({len(BUILDINGS)}): " + ", ".join(BUILDINGS))
    print()
    print(f"Possible cable routes ({len(CANDIDATE_CABLES)}), cheapest first:")
    for index, (first, second, cost) in enumerate(
        sorted(CANDIDATE_CABLES, key=lambda cable: cable[2]), start=1
    ):
        label = f"{first} - {second}"
        print(f"  {index}. {label:<32} {cost} {unit_word(cost)}")
    print()


def print_plan(chosen: List[tuple], total: int) -> None:
    print(f"Cables to lay ({len(chosen)}), total {total} units "
          f"(about {metres(total)} m):")
    for index, (first, second, cost) in enumerate(chosen, start=1):
        label = f"{first} - {second}"
        print(f"  {index}. {label:<32} {cost} {unit_word(cost)}")
    print()


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Cheapest campus cabling plan (Kruskal).")
    parser.add_argument("--quiet", action="store_true", help="hide the step by step trace")
    parser.add_argument("--prim", action="store_true", help="also run Prim and compare")
    args = parser.parse_args(argv)

    print("Campus Cabling Planner (Kruskal + Union-Find)")
    print()

    try:
        chosen, total, log = kruskal(BUILDINGS, CANDIDATE_CABLES, trace=not args.quiet)
    except NoSpanningTree as error:
        print(error)
        return 2

    if not args.quiet:
        print_candidates()
        print("Greedy walk through the cables:")
        for line in log:
            print("  " + line)
        print()

    print_plan(chosen, total)
    print(f"Buildings connected: {len(BUILDINGS)} of {len(BUILDINGS)}")

    if args.prim:
        prim_cables, prim_total = prim(BUILDINGS, CANDIDATE_CABLES)
        same = sorted(prim_cables) == sorted(chosen)
        print(f"Prim check: {prim_total} units with {len(prim_cables)} cables"
              f" ({'same plan' if same else 'different plan, same cost'})")

    print()
    print("Costs are sample data: 1 unit = 10 m of cable.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
