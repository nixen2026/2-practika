"""Проверки BFS, тестовых графов и циклов."""

import unittest

from tests import ROOT
from graph import build_graph
from testrepo import load_repository


class GraphTest(unittest.TestCase):
    """Проверка порядка обхода и поведения на разных графах."""

    def graph(self, filename, package="A"):
        """Построить граф из тестового файла."""
        repository = load_repository(ROOT / "repos" / filename)
        return build_graph(package, lambda name: repository.get(name, []))

    def test_bfs_fetches_once(self):
        repository = load_repository(ROOT / "repos" / "diamond.txt")
        calls = []

        def source(name):
            """Зафиксировать порядок запросов тестовых пакетов."""
            calls.append(name)
            return repository[name]

        graph = build_graph("A", source)
        self.assertEqual(calls, ["A", "B", "C", "D", "E", "F"])
        self.assertEqual(list(graph.edges), calls)
        self.assertEqual(graph.edges["C"], ["D", "E"])
        self.assertEqual(graph.cycles, [])

    def test_indirect_cycle(self):
        graph = self.graph("cycle.txt")
        self.assertEqual(graph.cycles, [["A", "B", "C", "A"]])
        self.assertEqual(graph.edges["C"], ["A", "D"])

    def test_self_cycle(self):
        graph = self.graph("self_loop.txt")
        self.assertEqual(graph.cycles, [["A", "A"]])

    def test_cycle_between_siblings(self):
        repository = {"A": ["B", "C"], "B": ["C"], "C": ["B"]}
        graph = build_graph("A", repository.__getitem__)
        self.assertEqual(graph.cycles, [["B", "C", "B"]])

    def test_unreachable_packages(self):
        graph = self.graph("disconnected.txt", "X")
        self.assertEqual(list(graph.edges), ["X", "A", "B", "C", "D"])
