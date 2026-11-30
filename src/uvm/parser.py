"""Разбор CSV-программы в промежуточное представление."""

import csv
from dataclasses import dataclass

from uvm.spec import COMMANDS

COMMENT_PREFIX = "#"
MIN_VALUE = 0


class AssemblyError(Exception):
    """Ошибка в тексте программы на языке ассемблера."""


@dataclass(frozen=True)
class Instruction:
    """Команда в промежуточном представлении.

    Attributes:
        name: Мнемоника команды.
        fields: Пары (имя поля, значение) в порядке спецификации.
    """

    name: str
    fields: tuple


def _parse_operand(text, operand):
    """Преобразует текст операнда в число и проверяет диапазон."""
    try:
        value = int(text, 0)
    except ValueError:
        raise AssemblyError(
            f"операнд '{operand.title}': ожидалось целое число, "
            f"получено '{text}'"
        ) from None
    if not MIN_VALUE <= value <= operand.max_value:
        raise AssemblyError(
            f"операнд '{operand.title}': значение {value} вне диапазона "
            f"{MIN_VALUE}..{operand.max_value}"
        )
    return value


def parse_row(row):
    """Преобразует непустую строку CSV в объект Instruction."""
    name, *arguments = [cell.strip() for cell in row]
    command = COMMANDS.get(name)
    if command is None:
        raise AssemblyError(f"неизвестная команда '{name}'")
    if len(arguments) != len(command.operands):
        raise AssemblyError(
            f"команда '{name}': ожидалось операндов: "
            f"{len(command.operands)}, получено: {len(arguments)}"
        )
    values = tuple(
        (operand.field, _parse_operand(text, operand))
        for text, operand in zip(arguments, command.operands)
    )
    return Instruction(name, (("A", command.opcode),) + values)


def _is_skipped(row):
    """Проверяет, является ли строка пустой или комментарием."""
    first_cell = row[0].strip() if row else ""
    is_blank = not any(cell.strip() for cell in row)
    return is_blank or first_cell.startswith(COMMENT_PREFIX)


def parse_program(lines):
    """Транслирует строки программы в список объектов Instruction.

    Каждая физическая строка разбирается отдельно, поэтому кавычки
    в комментарии не влияют на следующие строки.

    Args:
        lines: Итерируемый набор строк исходного текста.

    Returns:
        Список команд в порядке их следования в программе.

    Raises:
        AssemblyError: Если в программе есть ошибка.
    """
    program = []
    for number, line in enumerate(lines, start=1):
        if line.lstrip().startswith(COMMENT_PREFIX):
            continue
        try:
            row = next(csv.reader([line], strict=True), [])
            if not _is_skipped(row):
                program.append(parse_row(row))
        except (AssemblyError, csv.Error) as error:
            raise AssemblyError(f"строка {number}: {error}") from None
    return program
