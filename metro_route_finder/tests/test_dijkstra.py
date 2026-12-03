"""Tests for the metro graph and Dijkstra implementation.

Run from the metro_route_finder folder:
    python -m unittest discover -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dijkstra import NoRouteError, UnknownStationError, shortest_path  # noqa: E402
from graph import build_graph  # noqa: E402
from metro_data import LINES, all_station_names  # noqa: E402


class MetroGraphTests(unittest.TestCase):
    def setUp(self):
        self.graph = build_graph()

    def test_every_station_has_a_node(self):
        for station in all_station_names():
            nodes = [node for node in self.graph if node[0] == station]
            self.assertTrue(nodes, f"{station} is missing from the graph")

    def test_interchange_stations_have_transfer_edges(self):
        for station, lines in (("Sadat", 2), ("Attaba", 2), ("Al-Shohadaa", 2),
                               ("Nasser", 2), ("Cairo University", 2)):
            nodes = [n for n in self.graph if n[0] == station]
            self.assertEqual(len(nodes), lines, f"{station} should sit on {lines} lines")
            transfers = [e for e in self.graph[(station, nodes[0][1])] if e.is_transfer]
            self.assertTrue(transfers, f"{station} has no transfer edge")

    def test_all_stations_are_reachable_from_helwan(self):
        for station in all_station_names():
            route = shortest_path(self.graph, "Helwan", station)
            self.assertEqual(route.stations[0], "Helwan")
            self.assertEqual(route.stations[-1], station)
            if station != "Helwan":
                self.assertGreater(route.total_minutes, 0, station)

    def test_adjacent_stations_are_one_stop(self):
        route = shortest_path(self.graph, "Sadat", "Nasser")
        self.assertEqual(route.stops, 1)
        self.assertEqual(route.transfers, 0)
        self.assertEqual(route.total_minutes, 2)

    def test_same_station_needs_no_travel(self):
        route = shortest_path(self.graph, "Sadat", "Sadat")
        self.assertEqual(route.stops, 0)
        self.assertEqual(route.total_minutes, 0)

    def test_cross_line_route_changes_line_once(self):
        route = shortest_path(self.graph, "Dokki", "Ain Shams")
        self.assertGreaterEqual(route.transfers, 1)
        self.assertEqual(route.segments[0].line, "Line 2")
        self.assertEqual(route.segments[-1].line, "Line 1")

    def test_line_3_branch_to_cairo_university(self):
        route = shortest_path(self.graph, "Kit Kat", "Cairo University", mode="fewest")
        self.assertEqual(route.transfers, 0)
        self.assertEqual(route.stops, 5)
        self.assertEqual(route.segments[-1].line, "Line 3")
        self.assertEqual(route.stations[-1], "Cairo University")

    def test_fewest_stops_may_prefer_an_interchange(self):
        # Adly Mansour to Cairo University is shorter through Attaba (Line 2)
        # than riding the Line 3 branch through Kit Kat, even with a transfer.
        fewest = shortest_path(self.graph, "Adly Mansour", "Cairo University", mode="fewest")
        direct = shortest_path(self.graph, "Adly Mansour", "Cairo University", mode="fastest")
        self.assertLessEqual(fewest.stops, direct.stops)
        self.assertNotIn("Kit Kat", fewest.stations)

    def test_unknown_station_raises(self):
        with self.assertRaises(UnknownStationError):
            shortest_path(self.graph, "Hogwarts", "Sadat")
        with self.assertRaises(UnknownStationError):
            shortest_path(self.graph, "Sadat", "Hogwarts")

    def test_bad_mode_raises(self):
        with self.assertRaises(ValueError):
            shortest_path(self.graph, "Sadat", "Nasser", mode="cheapest")

    def test_every_segment_is_a_real_run_on_that_line(self):
        # Each consecutive pair inside a segment must be neighbours on the line.
        neighbours = {}
        for line in LINES:
            for a, b in zip(line["stations"], line["stations"][1:]):
                neighbours.setdefault(line["name"], set()).update({(a, b), (b, a)})
        for start, target in (("Shubra El-Kheima", "El-Mounib"),
                              ("Dokki", "Adly Mansour"),
                              ("Helwan", "New El-Marg"),
                              ("El-Mounib", "Rod El Farag Corridor")):
            route = shortest_path(self.graph, start, target)
            for segment in route.segments:
                for a, b in zip(segment.stations, segment.stations[1:]):
                    self.assertIn((a, b), neighbours[segment.line],
                                  f"{a} -> {b} is not on {segment.line}")

    def test_fastest_never_slower_than_fewest(self):
        for start, target in (("Helwan", "Adly Mansour"), ("Dokki", "Ain Shams"),
                              ("El-Mounib", "New El-Marg"), ("Kit Kat", "Cairo University")):
            fastest = shortest_path(self.graph, start, target, mode="fastest")
            fewest = shortest_path(self.graph, start, target, mode="fewest")
            self.assertLessEqual(fastest.total_minutes, fewest.total_minutes)
            self.assertLessEqual(fewest.stops, fastest.stops)

    def test_totals_match_segments(self):
        route = shortest_path(self.graph, "Dokki", "Ain Shams")
        self.assertEqual(route.stops, sum(s.stops for s in route.segments))
        ride_minutes = sum(s.minutes for s in route.segments)
        transfer_minutes = route.total_minutes - ride_minutes
        self.assertEqual(transfer_minutes, route.transfers * 4)


if __name__ == "__main__":
    unittest.main()
