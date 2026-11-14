"""Порядок загрузки пакетов по графу зависимостей."""

from collections import deque


def load_order(graph):
    """Поставить зависимости раньше пакетов, которые их используют."""
    excluded = graph.cycle_edges()
    dependents = {name: [] for name in graph.edges}
    remaining = dict.fromkeys(graph.edges, 0)

    for name, dependencies in graph.edges.items():
        for dependency in dependencies:
            if (name, dependency) not in excluded:
                remaining[name] += 1
                dependents[dependency].append(name)

    ready = deque(name for name, count in remaining.items() if not count)
    order = []
    while ready:
        dependency = ready.popleft()
        order.append(dependency)
        for name in dependents[dependency]:
            remaining[name] -= 1
            if not remaining[name]:
                ready.append(name)
    return order
