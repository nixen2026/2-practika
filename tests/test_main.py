"""Интеграционные проверки аргументов и вывода CLI."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from tests import ROOT
from main import EXIT_REPOSITORY, main


def run_main(name, repository):
    """Запустить CLI с тестовым файлом и собрать оба потока."""
    stdout = StringIO()
    stderr = StringIO()
    path = ROOT / "repos" / repository
    with redirect_stdout(stdout), redirect_stderr(stderr):
        code = main([
            "--package", name, "--repository", str(path),
            "--test-mode", "--ascii-tree",
        ])
    return code, stdout.getvalue(), stderr.getvalue()


@patch("main.save_png")
class MainTest(unittest.TestCase):
    """Проверки полного пути от аргументов до рендера."""

    def test_cycle(self, render):
        code, stdout, stderr = run_main("A", "cycle.txt")
        self.assertEqual(code, 0)
        self.assertIn("digraph dependencies", stdout)
        self.assertIn("A (цикл)", stdout)
        self.assertIn("A -> B -> C -> A", stderr)
        render.assert_called_once()

    def test_missing_package(self, render):
        code, stdout, stderr = run_main("Z", "self_loop.txt")
        self.assertEqual(code, EXIT_REPOSITORY)
        self.assertEqual(stdout, "")
        self.assertIn("не описан", stderr)
        render.assert_not_called()
