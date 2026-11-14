"""Точка входа CLI для анализа зависимостей Cargo."""

import sys

from cargo import CargoRegistry, RegistryError
from config import parse_args
from testrepo import TestRepositoryError, load_repository

EXIT_REPOSITORY = 3


def make_source(options):
    """Подготовить источник зависимостей для выбранного режима."""
    if not options.test_mode:
        return CargoRegistry(options.repository).dependencies
    repository = load_repository(options.repository)
    if options.package not in repository:
        raise TestRepositoryError(f"пакет {options.package} не описан")
    return lambda name: repository.get(name, [])


def main(argv=None):
    """Вывести прямые зависимости корневого пакета."""
    options = parse_args(argv)
    try:
        dependencies = make_source(options)(options.package)
    except (RegistryError, TestRepositoryError) as exc:
        print(f"Ошибка репозитория: {exc}", file=sys.stderr)
        return EXIT_REPOSITORY
    print("\n".join(dependencies) if dependencies else "(нет зависимостей)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
