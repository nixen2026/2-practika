"""Проверки DOT, ASCII и записи PNG."""

from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tests import ROOT
from graph import build_graph
from visualize import PNG_SIGNATURE, RenderError, ascii_tree, save_png, to_dot


def cycle_graph():
    """Подготовить граф с циклом и общей зависимостью."""
    edges = {"A": ["B", "C"], "B": ["C"], "C": ["A"]}
    return build_graph("A", edges.__getitem__)


class VisualizeTest(unittest.TestCase):
    """Контракт вывода и обработки ошибки Graphviz."""

    def test_dot_keeps_cycle_edge(self):
        dot = to_dot(cycle_graph())
        self.assertIn('n0 [label="A"', dot)
        self.assertIn("n1 -> n2;", dot)
        self.assertIn("n2 -> n0 [", dot)
        self.assertIn("style=dashed", dot)

    def test_ascii_tree_marks_cycle_and_reused_branch(self):
        tree = ascii_tree(cycle_graph())
        self.assertIn("A (цикл)", tree)
        self.assertIn("C (см. выше)", tree)

    @patch("visualize.subprocess.run", side_effect=FileNotFoundError)
    def test_missing_renderer_preserves_existing_file(self, _):
        with TemporaryDirectory() as tmp:
            png = Path(tmp) / "graph.png"
            png.write_bytes(b"previous")
            with self.assertRaisesRegex(RenderError, "dot"):
                save_png(to_dot(cycle_graph()), png)
            self.assertEqual(png.read_bytes(), b"previous")

    @unittest.skipUnless(shutil.which("dot"), "Graphviz отсутствует в PATH")
    def test_real_png(self):
        with TemporaryDirectory() as tmp:
            png = Path(tmp) / "graph with spaces.png"
            save_png(to_dot(cycle_graph()), png)
            self.assertTrue(png.read_bytes().startswith(PNG_SIGNATURE))
