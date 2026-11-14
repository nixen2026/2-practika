"""Получение метаданных пакетов из HTTP API crates.io."""

import json
import re
from http import HTTPStatus
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

TIMEOUT = 15
USER_AGENT = "MIREA-PR2-Cargo-Graph/1.0"
VERSION = re.compile(r"[0-9A-Za-z.+-]+")


class RegistryError(Exception):
    """Ошибка запроса или структуры ответа реестра."""


class CargoRegistry:
    """Клиент API crates.io с анализом по имени пакета."""

    def __init__(self, base_url):
        """Принять адрес реестра с суффиксом /api/v1 или без него."""
        base_url = base_url.rstrip("/")
        self.api = base_url if base_url.endswith("/api/v1") else (
            f"{base_url}/api/v1"
        )

    def fetch(self, resource):
        """Получить JSON-объект и перевести сетевые ошибки в RegistryError."""
        url = f"{self.api}/{resource}"
        request = Request(url, headers={
            "Accept": "application/json", "User-Agent": USER_AGENT,
        })
        try:
            with urlopen(request, timeout=TIMEOUT) as response:
                payload = json.load(response)
        except HTTPError as exc:
            message = f"HTTP {exc.code}: {url}"
            if exc.code == HTTPStatus.NOT_FOUND:
                message = f"данные не найдены: {url}"
            raise RegistryError(message) from exc
        except (URLError, OSError) as exc:
            raise RegistryError(f"не удалось прочитать {url}: {exc}") from exc
        except ValueError as exc:
            raise RegistryError(f"некорректный JSON: {url}") from exc
        if not isinstance(payload, dict):
            raise RegistryError(f"ожидался объект JSON: {url}")
        return payload

    def dependencies(self, name):
        """Получить обычные обязательные зависимости стабильной версии."""
        resource = f"crates/{quote(name, safe='')}"
        payload = self.fetch(resource)
        version = stable_version(payload)
        response = self.fetch(f"{resource}/{version}/dependencies")
        return dependency_names(response)


def stable_version(payload):
    """Выбрать последнюю стабильную версию, указанную реестром."""
    crate = payload.get("crate")
    if not isinstance(crate, dict):
        raise RegistryError("в метаданных отсутствует объект crate")
    version = crate.get("max_stable_version")
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        raise RegistryError("реестр не указал стабильную версию пакета")
    return version


def dependency_names(payload):
    """Вернуть имена уникальных обязательных зависимостей вида normal."""
    dependencies = payload.get("dependencies")
    if not isinstance(dependencies, list):
        raise RegistryError("в ответе отсутствует список dependencies")
    names = []
    for dependency in dependencies:
        if not isinstance(dependency, dict):
            raise RegistryError("некорректная запись о зависимости")
        if dependency.get("kind") != "normal" or dependency.get("optional"):
            continue
        name = dependency.get("crate_id")
        if not isinstance(name, str) or not name:
            raise RegistryError("в записи зависимости отсутствует crate_id")
        names.append(name)
    return list(dict.fromkeys(names))
