"""Вывод графа в Graphviz DOT, PNG и текстовом дереве."""

import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class RenderError(Exception):
    """Graphviz не смог создать PNG."""


def to_dot(graph):
    """Сформировать DOT с подсветкой корня и обратных рёбер."""
    ids = {name: f"n{index}" for index, name in enumerate(graph.edges)}
    cycle_edges = graph.cycle_edges()
    lines = [
        "digraph dependencies {",
        "  rankdir=LR;",
        '  node [shape=box, style="rounded,filled", fillcolor="#EDF3FC"];',
    ]
    for name, node in ids.items():
        label = json.dumps(name, ensure_ascii=False)
        style = ', fillcolor="#B9D5F9"' if name == graph.root else ""
        lines.append(f"  {node} [label={label}{style}];")
    for name, dependencies in graph.edges.items():
        for dependency in dependencies:
            style = ' [color="#C33737", style=dashed, constraint=false]'
            if (name, dependency) not in cycle_edges:
                style = ""
            lines.append(f"  {ids[name]} -> {ids[dependency]}{style};")
    return "\n".join([*lines, "}"])


def save_png(dot, destination):
    """Отрисовать DOT через Graphviz и заменить файл готовым PNG."""
    destination = Path(destination)
    with TemporaryDirectory(dir=destination.parent) as directory:
        png = Path(directory) / "graph.png"
        try:
            result = subprocess.run(
                ["dot", "-Tpng", "-o", str(png.resolve())],
                input=dot.encode("utf-8"),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                timeout=30,
            )
        except FileNotFoundError as exc:
            raise RenderError("команда dot не найдена в PATH") from exc
        except subprocess.TimeoutExpired as exc:
            raise RenderError("Graphviz превысил время ожидания") from exc
        if result.returncode:
            raise RenderError(result.stderr.decode("utf-8", "replace").strip())
        with png.open("rb") as image:
            if image.read(len(PNG_SIGNATURE)) != PNG_SIGNATURE:
                raise RenderError("Graphviz вернул файл без сигнатуры PNG")
        png.replace(destination)


def tree_lines(graph, package, prefix, active, expanded):
    """Вывести ветви узла и отметить циклы и повторные зависимости."""
    dependencies = graph.edges[package]
    for index, name in enumerate(dependencies):
        last = index == len(dependencies) - 1
        branch = "`-- " if last else "|-- "
        line = f"{prefix}{branch}{name}"
        if name in active:
            yield f"{line} (цикл)"
        elif name in expanded and graph.edges[name]:
            yield f"{line} (см. выше)"
        else:
            yield line
            if graph.edges[name]:
                expanded.add(name)
                active.add(name)
                child_prefix = prefix + ("    " if last else "|   ")
                yield from tree_lines(
                    graph, name, child_prefix, active, expanded,
                )
                active.remove(name)


def ascii_tree(graph):
    """Собрать компактное ASCII-дерево корневого пакета."""
    root = graph.root
    lines = tree_lines(graph, root, "", {root}, {root})
    return "\n".join([root, *lines])
