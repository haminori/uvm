"""Описание команд УВМ по спецификации варианта 19."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Operand:
    """Поле команды, значение которого задаётся в исходном тексте.

    Attributes:
        field: Имя поля в спецификации (B, C или D).
        title: Имя операнда в языке ассемблера.
        bits: Разрядность поля, значения считаются беззнаковыми.
    """

    field: str
    title: str
    bits: int

    @property
    def max_value(self):
        """Наибольшее значение, помещающееся в поле."""
        return (1 << self.bits) - 1


@dataclass(frozen=True)
class CommandSpec:
    """Описание одной команды УВМ.

    Attributes:
        opcode: Значение поля A.
        operands: Операнды в порядке их записи в строке CSV.
    """

    opcode: int
    operands: tuple


REGISTER_BITS = 3
OFFSET_BITS = 11
CONSTANT_BITS = 23

_INDIRECT_LOAD_OPERANDS = (
    Operand("B", "рег_результата", REGISTER_BITS),
    Operand("C", "рег_базы", REGISTER_BITS),
    Operand("D", "смещение", OFFSET_BITS),
)

COMMANDS = {
    "load_const": CommandSpec(125, (
        Operand("B", "рег_результата", REGISTER_BITS),
        Operand("C", "константа", CONSTANT_BITS),
    )),
    "read_mem": CommandSpec(62, _INDIRECT_LOAD_OPERANDS),
    "write_mem": CommandSpec(175, (
        Operand("B", "смещение", OFFSET_BITS),
        Operand("C", "рег_базы", REGISTER_BITS),
        Operand("D", "рег_источника", REGISTER_BITS),
    )),
    "bswap": CommandSpec(78, (
        Operand("B", "рег_адреса_результата", REGISTER_BITS),
        Operand("C", "рег_базы", REGISTER_BITS),
        Operand("D", "смещение", OFFSET_BITS),
    )),
}
