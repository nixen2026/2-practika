"""Точка входа CLI для анализа зависимостей Cargo."""

from config import parse_args


def main(argv=None):
    """Вывести значения всех параметров прототипа."""
    options = parse_args(argv)
    for key, value in vars(options).items():
        print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
