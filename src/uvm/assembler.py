"""Разбор CSV без готовых средств генерации машинного кода."""

import csv
import io

from .instructions import COMMANDS, LOAD, Instruction


def parse_row(row):
    """Преобразовать одну запись CSV в проверенную команду."""
    name = row[0].strip().upper()
    if name not in COMMANDS:
        raise ValueError(f"неизвестная команда: {name}")
    opcode = COMMANDS[name]
    expected = 2 if opcode == LOAD else 1
    if len(row) != expected:
        raise ValueError(f"{name}: ожидается полей: {expected}")
    operand = int(row[1].strip(), 10) if opcode == LOAD else None
    return Instruction(opcode, operand)


def parse_source(source):
    """Прочитать CSV; пустые строки и отдельные строки # пропускаются."""
    result = []
    reader = csv.reader(io.StringIO(source.lstrip("\ufeff")),
                        strict=True, skipinitialspace=True)
    try:
        for row in reader:
            if not row or not any(field.strip() for field in row):
                continue
            if row[0].lstrip().startswith("#"):
                continue
            try:
                result.append(parse_row(row))
            except ValueError as error:
                message = f"строка {reader.line_num}: {error}"
                raise ValueError(message) from error
    except csv.Error as error:
        raise ValueError(f"CSV, строка {reader.line_num}: {error}") from error
    return result
