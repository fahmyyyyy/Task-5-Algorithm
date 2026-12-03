"""Sample campus data for the cabling planner.

Six buildings and nine possible cable routes between them. The numbers are
made-up but small, and they are chosen to match the lecture example:
6 buildings, 5 cables, total cost 15.

Cost is in cable units, where 1 unit = 10 metres of cable. So a total of 15
means about 150 metres of cable.
"""

BUILDINGS = [
    "Library",
    "Engineering",
    "Admin",
    "Science Labs",
    "Cafeteria",
    "Dorms",
]

# (building A, building B, cost in cable units)
CANDIDATE_CABLES = [
    ("Library", "Engineering", 1),
    ("Engineering", "Admin", 2),
    ("Admin", "Cafeteria", 3),
    ("Cafeteria", "Dorms", 3),
    ("Library", "Admin", 4),
    ("Engineering", "Science Labs", 6),
    ("Admin", "Science Labs", 7),
    ("Science Labs", "Cafeteria", 7),
    ("Science Labs", "Dorms", 8),
]

UNITS_PER_10_METRES = 1  # 1 cost unit = 10 m of cable, used only for the printout


def metres(cost_units):
    """Convert cable units into metres for a friendlier printout."""
    return cost_units * 10
