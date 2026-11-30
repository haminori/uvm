"""Интерфейс командной строки ассемблера УВМ."""

import argparse
import sys
from pathlib import Path

from uvm.parser import AssemblyError, parse_program

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def build_argument_parser():
    """Создаёт разборщик аргументов командной строки."""
    arguments = argparse.ArgumentParser(
        prog="assembler", description="Ассемблер УВМ (вариант 19)."
    )
    arguments.add_argument(
        "source", type=Path, help="путь к исходному CSV-файлу программы"
    )
    arguments.add_argument(
        "output", type=Path, help="путь к двоичному файлу-результату"
    )
    arguments.add_argument(
        "-t", "--test", action="store_true",
        help="режим тестирования: вывести промежуточное представление",
    )
    return arguments


def format_instruction(instruction):
    """Форматирует команду так же, как тест в спецификации УВМ."""
    return ", ".join(
        f"{field}={value}" for field, value in instruction.fields
    )


def assemble_file(path):
    """Читает файл программы и возвращает промежуточное представление."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        return parse_program(source)


def main(argv=None):
    """Запускает ассемблер и возвращает код завершения.

    На этапе 1 двоичный файл не создаётся: машинный код
    формируется на этапе 2.
    """
    options = build_argument_parser().parse_args(argv)
    try:
        program = assemble_file(options.source)
    except (OSError, UnicodeError, AssemblyError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    if options.test:
        for instruction in program:
            print(format_instruction(instruction))
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
