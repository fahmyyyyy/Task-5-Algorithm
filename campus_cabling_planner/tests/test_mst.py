"""Tests for Kruskal, Prim and Union-Find.

Run from the campus_cabling_planner folder:
    python -m unittest discover -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from campus_data import BUILDINGS, CANDIDATE_CABLES  # noqa: E402
from kruskal import NoSpanningTree, kruskal  # noqa: E402
from prim import prim  # noqa: E402
from union_find import UnionFind  # noqa: E402


class UnionFindTests(unittest.TestCase):
    def test_new_items_are_separate(self):
        forest = UnionFind(["a", "b", "c"])
        self.assertFalse(forest.connected("a", "b"))
        self.assertEqual(forest.groups, 3)

    def test_union_joins_groups(self):
        forest = UnionFind(["a", "b", "c"])
        self.assertTrue(forest.union("a", "b"))
        self.assertTrue(forest.connected("a", "b"))
        self.assertFalse(forest.connected("a", "c"))
        self.assertEqual(forest.groups, 2)

    def test_second_union_returns_false(self):
        forest = UnionFind(["a", "b"])
        forest.union("a", "b")
        self.assertFalse(forest.union("b", "a"))

    def test_find_is_stable_after_unions(self):
        forest = UnionFind(["a", "b", "c", "d"])
        forest.union("a", "b")
        forest.union("c", "d")
        forest.union("b", "c")
        self.assertEqual(forest.groups, 1)
        self.assertEqual(forest.find("a"), forest.find("d"))


class KruskalTests(unittest.TestCase):
    def test_lecture_example_total(self):
        chosen, total, _log = kruskal(BUILDINGS, CANDIDATE_CABLES)
        self.assertEqual(len(chosen), len(BUILDINGS) - 1)
        self.assertEqual(total, 15)

    def test_expected_cables(self):
        chosen, _total, _log = kruskal(BUILDINGS, CANDIDATE_CABLES)
        pairs = {frozenset((first, second)) for first, second, _cost in chosen}
        expected = {
            frozenset(("Library", "Engineering")),
            frozenset(("Engineering", "Admin")),
            frozenset(("Admin", "Cafeteria")),
            frozenset(("Cafeteria", "Dorms")),
            frozenset(("Engineering", "Science Labs")),
        }
        self.assertEqual(pairs, expected)

    def test_every_building_is_connected(self):
        chosen, _total, _log = kruskal(BUILDINGS, CANDIDATE_CABLES)
        forest = UnionFind(BUILDINGS)
        for first, second, _cost in chosen:
            forest.union(first, second)
        roots = {forest.find(building) for building in BUILDINGS}
        self.assertEqual(len(roots), 1)

    def test_loop_edge_is_skipped(self):
        # Library - Admin (4) closes a loop, so it must not be in the plan.
        chosen, _total, _log = kruskal(BUILDINGS, CANDIDATE_CABLES)
        pairs = {frozenset((first, second)) for first, second, _cost in chosen}
        self.assertNotIn(frozenset(("Library", "Admin")), pairs)

    def test_trace_marks_take_and_skip(self):
        _chosen, _total, log = kruskal(BUILDINGS, CANDIDATE_CABLES, trace=True)
        self.assertTrue(any(line.startswith("take") for line in log))
        self.assertTrue(any(line.startswith("skip") for line in log))
        self.assertLessEqual(len(log), len(CANDIDATE_CABLES) + 1)
        self.assertGreaterEqual(len(log), len(BUILDINGS))

    def test_disconnected_campus_raises(self):
        cables = [("Library", "Engineering", 1), ("Admin", "Cafeteria", 2)]
        with self.assertRaises(NoSpanningTree):
            kruskal(BUILDINGS, cables)

    def test_single_building_needs_no_cable(self):
        chosen, total, _log = kruskal(["Library"], [])
        self.assertEqual((chosen, total), ([], 0))


class PrimTests(unittest.TestCase):
    def test_prim_matches_kruskal(self):
        prim_cables, prim_total = prim(BUILDINGS, CANDIDATE_CABLES)
        kruskal_cables, kruskal_total, _log = kruskal(BUILDINGS, CANDIDATE_CABLES)
        self.assertEqual(prim_total, kruskal_total)
        self.assertEqual(len(prim_cables), len(kruskal_cables))

    def test_prim_raises_when_disconnected(self):
        cables = [("Library", "Engineering", 1)]
        with self.assertRaises(NoSpanningTree):
            prim(BUILDINGS, cables)


if __name__ == "__main__":
    unittest.main()
