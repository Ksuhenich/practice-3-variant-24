"""Исполнение операций памяти, ошибки стека и XML-диапазоны."""

import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from uvm.assembler import parse_source
from uvm.codec import encode
from uvm.dump import save_dump
from uvm.machine import Machine, MEMORY_SIZE


def machine(source):
    """Скомпилировать CSV в машину с нулевой памятью."""
    return Machine(encode(parse_source(source)))


class MachineTests(unittest.TestCase):
    """Проверить реальную модель стека и раздельную память."""

    def test_write_order_and_read(self):
        """Адрес лежит под значением; READ заменяет адрес содержимым."""
        vm = machine("LOAD,10\nLOAD,933\nWRITE\nLOAD,10\nREAD")
        before = vm.code
        vm.run()
        self.assertEqual(vm.memory[10], 933)
        self.assertEqual(vm.stack, [933])
        self.assertEqual(vm.code, before)

    def test_copy_array(self):
        """Скопировать массив реальными READ/WRITE, сохранив источник."""
        source = []
        for offset, value in enumerate([5, 12, 933]):
            source += [f"LOAD,{offset}", f"LOAD,{value}", "WRITE"]
            source += [f"LOAD,{offset + 10}", f"LOAD,{offset}",
                       "READ", "WRITE"]
        vm = machine("\n".join(source))
        vm.run()
        self.assertEqual(vm.memory[:3], [5, 12, 933])
        self.assertEqual(vm.memory[10:13], [5, 12, 933])
        self.assertEqual(vm.stack, [])

    def test_underflow(self):
        """READ и WRITE не исполняются при нехватке элементов."""
        for source in ("READ", "WRITE", "LOAD,1\nWRITE"):
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, "PC="):
                    machine(source).run()

    def test_invalid_addresses(self):
        """Ошибка адреса не снимает операнды и не меняет память."""
        for address in (-1, MEMORY_SIZE):
            vm = machine("WRITE")
            vm.stack = [address, 7]
            with self.assertRaises(ValueError):
                vm.run()
            self.assertEqual(vm.stack, [address, 7])
            self.assertFalse(any(vm.memory))

    def test_last_address_and_empty(self):
        """Последняя ячейка допустима; пустой код ничего не изменяет."""
        vm = machine(f"LOAD,{MEMORY_SIZE - 1}\nLOAD,7\nWRITE")
        self.assertEqual(vm.run()[-1], 7)
        self.assertFalse(any(Machine(b"").run()))

    def test_xml_and_invalid_ranges(self):
        """Дамп включает обе границы и нулевые ячейки."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "memory.xml"
            save_dump([4, 0, 7], path, 1, 2)
            root = ET.parse(path).getroot()
            self.assertEqual(root.attrib, {"start": "1", "end": "2"})
            self.assertEqual([(c.get("address"), c.text) for c in root],
                             [("1", "0"), ("2", "7")])
            for start, end in [(-1, 0), (1, 0), (0, 3)]:
                with self.assertRaises(ValueError):
                    save_dump([4, 0, 7], path, start, end)
