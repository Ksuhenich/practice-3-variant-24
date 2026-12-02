"""Байты спецификации, границы полей и поврежденные программы."""

import unittest

from uvm.assembler import parse_source
from uvm.codec import encode, decode, decode_one
from uvm.instructions import CONSTANT_LIMIT


class CodecTests(unittest.TestCase):
    """Независимо проверить эталон и обратимость кодирования."""

    def test_exact_bytes(self):
        """Сверить полный эталон из PDF, включая третий байт LOAD."""
        program = parse_source("LOAD,933\nREAD\nWRITE\nNOT")
        self.assertEqual(encode(program), bytes.fromhex("76 E9 00 2E 2B 23"))

    def test_all_constant_values(self):
        """Проверить все 8192 значения B и отсутствие потери битов."""
        for value in range(CONSTANT_LIMIT):
            program = parse_source(f"LOAD,{value}")
            self.assertEqual(decode(encode(program)), program)

    def test_invalid_binary(self):
        """Отклонить неизвестные коды, обрыв и ненулевые резервные биты."""
        cases = [b"\x00", b"\x36", b"\x36\x00", b"\x36\x00\x08",
                 b"\x6e", b"\x63", b"\x6b"]
        for code in cases:
            with self.subTest(code=code), self.assertRaises(ValueError):
                decode(code)

    def test_offsets_and_empty(self):
        """Пустая программа допустима; неправильный offset отклоняется."""
        self.assertEqual(decode(b""), [])
        with self.assertRaises(ValueError):
            decode_one(b"\x2e", -1)
        with self.assertRaises(ValueError):
            decode_one(b"\x2e", 1)
