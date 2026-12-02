"""Побитовое отрицание, включая ноль, знаковые числа и инволюцию."""

import unittest

from test_machine import machine


class AluTests(unittest.TestCase):
    """Проверить операцию на стеке и сохранение результата в память."""

    def test_not_and_store(self):
        """Сохранить результат ~933 по адресу 10."""
        vm = machine("LOAD,10\nLOAD,933\nNOT\nWRITE")
        vm.run()
        self.assertEqual(vm.memory[10], -934)
        self.assertEqual(vm.stack, [])

    def test_not_values(self):
        """Отрицание соответствует тождеству ~x = -x - 1."""
        for value in (0, 1, 8191, -1, -934):
            vm = machine("NOT")
            vm.stack = [value]
            vm.run()
            self.assertEqual(vm.stack, [-value - 1])

    def test_double_not(self):
        """Двойное отрицание восстанавливает исходное значение."""
        vm = machine("LOAD,8191\nNOT\nNOT")
        vm.run()
        self.assertEqual(vm.stack, [8191])

    def test_not_underflow(self):
        """Пустой стек вызывает управляемую ошибку."""
        with self.assertRaisesRegex(ValueError, "стека"):
            machine("NOT").run()
