"""Проверки параметров командной строки."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import unittest

from tests import ROOT
from config import parse_args


class ConfigTest(unittest.TestCase):
    """Проверка обоих источников и ошибок пользовательского ввода."""

    def test_defaults(self):
        options = parse_args(["--package", "serde_json"])
        self.assertEqual(options.repository, "https://crates.io")
        self.assertEqual(options.output_image, Path("graph.png"))
        self.assertFalse(options.test_mode)
        self.assertFalse(options.ascii_tree)

    def test_local_repository(self):
        options = parse_args([
            "--package", "A", "--test-mode", "--ascii-tree",
            "--repository", str(ROOT / "repos" / "simple.txt"),
        ])
        self.assertEqual(options.package, "A")
        self.assertTrue(options.ascii_tree)

    def test_invalid_flags(self):
        cases = [
            [],
            ["--package", "hello world"],
            ["--package", "a", "--test-mode"],
            ["--package", "A", "--test-mode", "--repository", "missing"],
            ["--package", "abc", "--repository", "ftp://example.com"],
            ["--package", "abc", "--repository", "https://[invalid"],
            ["--package", "abc", "--output-image", "graph.svg"],
            ["--package", "abc", "--output-image", "missing-dir/graph.png"],
            ["--package", "abc", "--ascii-tree", "maybe"],
            ["--package", "abc", "--test-mode", "maybe"],
        ]
        for args in cases:
            with self.subTest(args=args), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as error:
                    parse_args(args)
                self.assertEqual(error.exception.code, 2)
