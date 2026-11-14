"""Проверки клиента crates.io без сетевых запросов."""

from io import BytesIO
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from tests import ROOT
from cargo import CargoRegistry, RegistryError, dependency_names


def response(payload):
    """Имитировать тело ответа API."""
    return BytesIO(json.dumps(payload).encode())


class CargoTest(unittest.TestCase):
    """Проверки структуры запросов и отбора зависимостей."""

    @patch("cargo.urlopen")
    def test_registry_calls(self, urlopen):
        urlopen.side_effect = [
            response({"crate": {"max_stable_version": "1.2.3"}}),
            response({"dependencies": [
                {"crate_id": "serde", "kind": "normal", "optional": False},
                {"crate_id": "serde", "kind": "normal", "optional": False},
                {"crate_id": "syn", "kind": "normal", "optional": True},
                {"crate_id": "trybuild", "kind": "dev", "optional": False},
                {"crate_id": "cc", "kind": "build", "optional": False},
            ]}),
        ]
        registry = CargoRegistry("https://crates.io/api/v1/")
        self.assertEqual(registry.dependencies("serde_json"), ["serde"])
        urls = [call.args[0].full_url for call in urlopen.call_args_list]
        base = "https://crates.io/api/v1/crates/serde_json"
        self.assertEqual(urls, [
            f"{base}?include=crate", f"{base}/1.2.3/dependencies",
        ])

    @patch("cargo.urlopen")
    def test_missing_crate(self, urlopen):
        urlopen.side_effect = HTTPError("url", 404, "missing", {}, None)
        with self.assertRaisesRegex(RegistryError, "не найдены"):
            CargoRegistry("https://crates.io").dependencies("missing")

    @patch("cargo.urlopen")
    def test_invalid_json(self, urlopen):
        urlopen.return_value = BytesIO(b"<html>")
        with self.assertRaisesRegex(RegistryError, "JSON"):
            CargoRegistry("https://crates.io").dependencies("missing")

    def test_invalid_dependencies(self):
        with self.assertRaisesRegex(RegistryError, "dependencies"):
            dependency_names({"dependencies": {}})
