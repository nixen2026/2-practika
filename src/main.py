"""Точка входа CLI для анализа зависимостей Cargo."""

import sys

from cargo import CargoRegistry, RegistryError
from config import parse_args
from graph import build_graph
from testrepo import TestRepositoryError, load_repository
from visualize import RenderError, ascii_tree, save_png, to_dot

EXIT_REPOSITORY = 3
EXIT_GRAPH = 4
EXIT_RENDER = 5


def make_source(options):
    """Подготовить источник зависимостей для выбранного режима."""
    if not options.test_mode:
        return CargoRegistry(options.repository).dependencies
    repository = load_repository(options.repository)
    if options.package not in repository:
        raise TestRepositoryError(f"пакет {options.package} не описан")
    return lambda name: repository.get(name, [])


def visualize(graph, options):
    """Вывести DOT и дерево, затем записать PNG через Graphviz."""
    dot = to_dot(graph)
    print(dot)
    for cycle in graph.cycles:
        print("Цикл: " + " -> ".join(cycle), file=sys.stderr)
    if options.ascii_tree:
        print()
        print(ascii_tree(graph))
    save_png(dot, options.output_image)
    print(f"Изображение сохранено: {options.output_image}", file=sys.stderr)


def main(argv=None):
    """Запустить анализатор и вернуть код завершения."""
    options = parse_args(argv)
    try:
        graph = build_graph(options.package, make_source(options))
        visualize(graph, options)
    except (RegistryError, TestRepositoryError) as exc:
        print(f"Ошибка репозитория: {exc}", file=sys.stderr)
        return EXIT_REPOSITORY
    except RecursionError:
        print("Граф превышает допустимую глубину обхода", file=sys.stderr)
        return EXIT_GRAPH
    except (RenderError, OSError) as exc:
        print(f"Ошибка сохранения PNG: {exc}", file=sys.stderr)
        return EXIT_RENDER
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
