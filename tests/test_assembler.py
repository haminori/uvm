"""Тесты ассемблера УВМ (этап 1)."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from uvm.assembler import (
    EXIT_FAILURE,
    EXIT_SUCCESS,
    format_instruction,
    main,
)
from uvm.parser import AssemblyError, parse_program

SPEC_PROGRAM = Path(__file__).parents[1] / "examples" / "spec_test.csv"

SPEC_CASES = (
    ("load_const,5,256", (("A", 125), ("B", 5), ("C", 256))),
    ("read_mem,3,7,601", (("A", 62), ("B", 3), ("C", 7), ("D", 601))),
    ("write_mem,863,2,0", (("A", 175), ("B", 863), ("C", 2), ("D", 0))),
    ("bswap,5,4,660", (("A", 78), ("B", 5), ("C", 4), ("D", 660))),
)

SPEC_OUTPUT = (
    "A=125, B=5, C=256\n"
    "A=62, B=3, C=7, D=601\n"
    "A=175, B=863, C=2, D=0\n"
    "A=78, B=5, C=4, D=660\n"
)


def run_cli(*argv):
    """Запускает CLI и возвращает код завершения, stdout и stderr."""
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout):
        with contextlib.redirect_stderr(stderr):
            code = main([str(item) for item in argv])
    return code, stdout.getvalue(), stderr.getvalue()


class ParserTest(unittest.TestCase):
    """Проверки транслятора в промежуточное представление."""

    def test_spec_cases(self):
        """Поля и значения совпадают с тестами спецификации."""
        for line, expected in SPEC_CASES:
            with self.subTest(line=line):
                [instruction] = parse_program([line])
                self.assertEqual(instruction.fields, expected)

    def test_format(self):
        """Формат вывода совпадает с форматом спецификации."""
        [instruction] = parse_program(["load_const,5,256"])
        self.assertEqual(
            format_instruction(instruction), "A=125, B=5, C=256"
        )

    def test_comments_blank_lines_spaces_and_hex(self):
        """Служебные строки пропускаются, пробелы и hex допустимы."""
        lines = ['# комментарий с "кавычкой', "", " , ",
                 " load_const , 5 , 0x100 "]
        [instruction] = parse_program(lines)
        self.assertEqual(instruction.fields, SPEC_CASES[0][1])

    def test_boundary_values(self):
        """Границы диапазонов полей допустимы."""
        lines = ["load_const,0,8388607", "read_mem,7,7,2047",
                 "write_mem,2047,7,7", "bswap,7,7,2047"]
        self.assertEqual(len(parse_program(lines)), len(lines))

    def test_invalid_lines(self):
        """Ошибочные строки отклоняются."""
        lines = ["jump,1,2", "load_const,5", "load_const,5,256,1",
                 "load_const,8,1", "load_const,1,8388608",
                 "load_const,1,-1", "read_mem,1,1,2048",
                 "write_mem,2048,1,1", "bswap,1,8,0",
                 "load_const,a,1", 'load_const,"5,1']
        for line in lines:
            with self.subTest(line=line):
                with self.assertRaises(AssemblyError):
                    parse_program([line])

    def test_error_has_line_number(self):
        """Сообщение об ошибке содержит номер строки."""
        with self.assertRaisesRegex(AssemblyError, "строка 2"):
            parse_program(["load_const,1,1", "unknown"])


class CommandLineTest(unittest.TestCase):
    """Проверки интерфейса командной строки."""

    def setUp(self):
        """Создаёт временный каталог для файлов теста."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.output = Path(directory.name) / "program.bin"

    def test_test_mode(self):
        """В режиме тестирования выводятся поля всех команд."""
        code, stdout, _ = run_cli(SPEC_PROGRAM, self.output, "--test")
        self.assertEqual((code, stdout), (EXIT_SUCCESS, SPEC_OUTPUT))

    def test_normal_mode_is_silent(self):
        """Без режима тестирования представление не выводится."""
        code, stdout, _ = run_cli(SPEC_PROGRAM, self.output)
        self.assertEqual((code, stdout), (EXIT_SUCCESS, ""))

    def test_missing_source(self):
        """Отсутствующий исходный файл даёт код ошибки."""
        code, _, stderr = run_cli(self.output, self.output)
        self.assertEqual(code, EXIT_FAILURE)
        self.assertIn("Ошибка", stderr)


if __name__ == "__main__":
    unittest.main()
