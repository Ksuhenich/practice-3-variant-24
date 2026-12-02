"""Тесты промежуточного представления и ошибок исходного CSV."""

import unittest

from uvm.assembler import parse_source
from uvm.instructions import CONSTANT_LIMIT, LOAD, READ, WRITE, NOT


class AssemblerTests(unittest.TestCase):
    """Проверить четыре команды спецификации и границы B."""

    def test_specification_fields(self):
        """Сопоставить независимые ожидаемые поля с тестом PDF."""
        program = parse_source("LOAD,933\nREAD\nWRITE\nNOT\n")
        actual = [(item.opcode, item.operand) for item in program]
        self.assertEqual(actual, [(54, 933), (46, None),
                                  (43, None), (35, None)])
        self.assertEqual(program[0].fields(), "A=54, B=933")
        self.assertEqual(program[1].fields(), "A=46")

    def test_csv_and_comments(self):
        """Обработать BOM, кавычки, пробелы, регистр и комментарии."""
        program = parse_source('\ufeff# test\n\n"load", "7"\nread\n')
        self.assertEqual([item.opcode for item in program], [LOAD, READ])
        self.assertEqual(program[0].operand, 7)

    def test_operand_boundaries(self):
        """Крайние допустимые константы сохраняются без потери битов."""
        for value in (0, CONSTANT_LIMIT - 1):
            self.assertEqual(parse_source(f"LOAD,{value}")[0].operand,
                             value)

    def test_invalid_source(self):
        """Ошибки не игнорируются и содержат номер исходной строки."""
        cases = ["UNKNOWN", "LOAD", "LOAD,1,2", "READ,2", "NOT,0",
                 "LOAD,-1", f"LOAD,{CONSTANT_LIMIT}", "LOAD,1.2",
                 'LOAD,"unterminated', "LOAD,text"]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, "строка"):
                    parse_source(source)

    def test_empty_program(self):
        """Пустой CSV является пустой программой."""
        self.assertEqual(parse_source("\n# nothing\n"), [])
