"""Сбор транзитивного графа рекурсивным BFS по уровням."""

from dataclasses import dataclass


@dataclass
class DependencyGraph:
    """Граф достижимых из root пакетов в порядке их обнаружения."""

    root: str
    edges: dict[str, list[str]]
    cycles: list[list[str]]

    def cycle_edges(self):
        """Вернуть рёбра, замыкающие обнаруженные циклы."""
        return {(cycle[-2], cycle[-1]) for cycle in self.cycles}


def collect_level(frontier, edges, discovered, source):
    """Загрузить текущий слой и рекурсивно обработать следующий."""
    if not frontier:
        return
    next_frontier = []
    for package in frontier:
        dependencies = list(dict.fromkeys(source(package)))
        edges[package] = dependencies
        for dependency in dependencies:
            if dependency not in discovered:
                discovered.add(dependency)
                next_frontier.append(dependency)
    collect_level(next_frontier, edges, discovered, source)


def find_cycles(root, edges):
    """Найти циклы по обратным рёбрам отдельным проходом по графу."""
    path = [root]
    active = {root: 0}
    visited = {root}
    pending = [iter(edges[root])]
    cycles = []
    while pending:
        dependency = next(pending[-1], None)
        if dependency is None:
            pending.pop()
            del active[path.pop()]
        elif dependency in active:
            cycles.append(path[active[dependency]:] + [dependency])
        elif dependency not in visited:
            visited.add(dependency)
            active[dependency] = len(path)
            path.append(dependency)
            pending.append(iter(edges[dependency]))
    return cycles


def build_graph(package, source):
    """Получить граф, запрашивая каждый достижимый пакет один раз."""
    edges = {}
    collect_level([package], edges, {package}, source)
    return DependencyGraph(package, edges, find_cycles(package, edges))
