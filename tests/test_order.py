"""Проверки топологического порядка загрузки."""

import unittest

from tests import ROOT
from graph import build_graph
from order import load_order
from testrepo import load_repository


class OrderTest(unittest.TestCase):
    """Порядок для ромба, цикла и пакета без зависимостей."""

    def test_diamond(self):
        source = load_repository(ROOT / "repos" / "simple.txt")
        graph = build_graph("A", source.__getitem__)
        self.assertEqual(load_order(graph), ["D", "B", "C", "A"])

    def test_cycle_breaks_at_reported_edge(self):
        source = load_repository(ROOT / "repos" / "cycle.txt")
        graph = build_graph("A", source.__getitem__)
        self.assertEqual(load_order(graph), ["D", "C", "B", "A"])

    def test_single_package(self):
        graph = build_graph("A", lambda name: [])
        self.assertEqual(load_order(graph), ["A"])
