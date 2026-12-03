# CS314 Greedy Algorithms: two Python projects

Two small, runnable projects built from the project table at the end of the
lecture (Greedy Algorithms, lecture 4). One repo, two folders, one command each.

| Folder | Lecture slide | Project | Algorithm |
| --- | --- | --- | --- |
| `metro_route_finder/` | slide 102, project 4 | Cairo Metro Route Finder | Dijkstra with a min-heap |
| `campus_cabling_planner/` | slide 101, project 1 | Campus Cabling Planner | Kruskal with Union-Find (Prim included for comparison) |

Both are the "Beginner" level projects from the table.

## Requirements

Python 3.10 or newer. No third-party packages: everything uses the standard
library (`heapq`, `argparse`, `unittest`).

## Run them

```bash
# 1. Shortest metro route (Dijkstra)
cd metro_route_finder
python main.py Dokki "Ain Shams"          # fastest route
python main.py Dokki Helwan --mode fewest # fewest stops
python main.py --list                     # every line and station

# 2. Cheapest campus cabling plan (Kruskal)
cd ../campus_cabling_planner
python main.py --prim                     # plan plus a Prim cross-check
```

Running `python main.py` with no arguments asks for the input interactively.

## Tests

Each folder has its own test suite. Run from inside the folder:

```bash
python -m unittest discover -v
```

## Data

All numbers are small sample data written for the assignment, not official
figures. Station names and their order follow the published Cairo Metro
network (Lines 1, 2 and 3, including the Line 3 branch at Kit Kat); travel
times are rough averages. The campus cabling costs are invented to reproduce
the lecture example: 6 buildings, 5 cables, total 15.

## What each project shows

- **Metro:** a graph search where the greedy choice (settle the closest
  unfinished station) is provably safe because all costs are positive.
  O((V + E) log V).
- **Cabling:** a greedy choice over sorted edges plus a Union-Find structure
  that answers "are these two already connected?" in almost constant time.
  O(E log E).

Each folder's README explains the algorithm, the file layout and the
limitations in more detail.
