"""Три вектора длины 9 и полный путь CSV -> binary -> XML."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VECTOR_SIZE = 9
DATA = json.loads((ROOT / "examples/vectors.json").read_text())


def cli(*arguments):
    """Выполнить настоящий CLI в отдельном процессе."""
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"),
               PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, "-m", "uvm", *map(str, arguments)],
                          cwd=ROOT, env=env, capture_output=True,
                          text=True, encoding="utf-8", timeout=10)


class ExampleTests(unittest.TestCase):
    """Проверить файлы программ, бинарный CLI и фактический XML-результат."""

    def test_three_vectors_end_to_end(self):
        """Все 9 элементов меняются на месте, соседние ячейки остаются 0."""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "program.bin"
            dump = Path(folder) / "memory.xml"
            for name, vector in DATA.items():
                with self.subTest(name=name):
                    result = cli("assemble", "-i", ROOT / "examples" / name,
                                 "-o", binary)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    result = cli("run", "-i", binary, "-o", dump,
                                 "--start", "99", "--end", "109")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    cells = list(ET.parse(dump).getroot())
                    values = [int(cell.text) for cell in cells]
                    self.assertEqual(len(vector), VECTOR_SIZE)
                    self.assertEqual(values, [0, *[-x - 1 for x in vector], 0])
                    self.assertEqual([int(c.get("address")) for c in cells],
                                     list(range(99, 110)))

    def test_cli_errors_preserve_output(self):
        """Ошибки не создают дамп и не затирают исходный файл."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "source.csv"
            dump = Path(folder) / "dump.xml"
            path.write_text("LOAD,1", encoding="utf-8")
            result = cli("assemble", "-i", path, "-o", path)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(path.read_text(encoding="utf-8"), "LOAD,1")
            result = cli("run", "-i", path, "-o", dump,
                         "--start", "1", "--end", "0")
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(dump.exists())

    def test_cli_bad_arguments(self):
        """Отсутствующие параметры и неверный тип адреса отклоняются."""
        cases = [(), ("assemble",), ("run",),
                 ("run", "-i", "x", "-o", "y", "--start", "bad",
                  "--end", "1")]
        for arguments in cases:
            with self.subTest(arguments=arguments):
                self.assertNotEqual(cli(*arguments).returncode, 0)

    def test_cli_specification(self):
        """Тестовый вывод и записанный файл содержат эталонные байты."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "test.bin"
            result = cli("assemble", "-i", "examples/specification.csv",
                         "-o", output, "--test")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_bytes(),
                             bytes.fromhex("76 E9 00 2E 2B 23"))
            self.assertIn("0x76, 0xE9, 0x00, 0x2E, 0x2B, 0x23",
                          result.stdout)
