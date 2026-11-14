"""Разбор и проверка аргументов командной строки."""

import argparse
import re
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_REGISTRY = "https://crates.io"
CRATE_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_-]*")
TEST_NAME = re.compile(r"[A-Z]+")


def make_parser():
    """Описать параметры анализа зависимостей Cargo."""
    parser = argparse.ArgumentParser(description="Анализ зависимостей Cargo")
    parser.add_argument("--package", required=True, help="корневой пакет")
    parser.add_argument(
        "--repository", default=DEFAULT_REGISTRY,
        help="базовый URL crates.io API или путь к тестовому файлу",
    )
    parser.add_argument(
        "--test-mode", action="store_true", help="читать локальный файл",
    )
    parser.add_argument(
        "--output-image", default="graph.png", type=Path, help="путь к PNG",
    )
    parser.add_argument(
        "--ascii-tree", action="store_true", help="вывести текстовое дерево",
    )
    return parser


def registry_url(value):
    """Проверить базовый HTTP(S) URL без query и fragment."""
    try:
        url = urlsplit(value)
        _ = url.port
    except ValueError as exc:
        raise ValueError("некорректный URL репозитория") from exc
    if (url.scheme not in ("http", "https") or not url.hostname
            or url.query or url.fragment or any(map(str.isspace, value))):
        raise ValueError("репозиторий должен быть URL HTTP(S) без query")
    return value.rstrip("/")


def validate(options):
    """Проверить имя пакета, источник и путь к изображению."""
    pattern = TEST_NAME if options.test_mode else CRATE_NAME
    if not pattern.fullmatch(options.package):
        raise ValueError("недопустимое имя пакета для выбранного режима")
    if options.test_mode:
        repository = Path(options.repository)
        if not repository.is_file():
            raise ValueError(f"файл репозитория не найден: {repository}")
    else:
        options.repository = registry_url(options.repository)

    image = options.output_image
    if image.suffix.lower() != ".png":
        raise ValueError("имя изображения должно оканчиваться на .png")
    if not image.parent.is_dir() or image.is_dir():
        raise ValueError(f"недопустимый путь к изображению: {image}")


def parse_args(argv=None):
    """Вернуть проверенные настройки или сообщить об ошибке аргумента."""
    parser = make_parser()
    options = parser.parse_args(argv)
    try:
        validate(options)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    return options
