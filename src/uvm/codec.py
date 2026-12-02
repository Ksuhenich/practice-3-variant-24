"""Побитовое кодирование и декодирование little-endian команд."""

from .instructions import (LOAD, LOAD_SIZE, SINGLE_SIZE, OPCODE_BITS,
                           OPCODE_MASK, CONSTANT_LIMIT, Instruction)


def encode(program):
    """Сформировать машинный код без заголовка и разделителей команд."""
    result = bytearray()
    for instruction in program:
        value = instruction.opcode
        size = SINGLE_SIZE
        if instruction.opcode == LOAD:
            value |= instruction.operand << OPCODE_BITS
            size = LOAD_SIZE
        result.extend(value.to_bytes(size, "little"))
    return bytes(result)


def decode_one(code, offset):
    """Прочитать команду, проверить длину и зарезервированные биты."""
    if not 0 <= offset < len(code):
        raise ValueError(f"адрес команды вне программы: {offset}")
    opcode = code[offset] & OPCODE_MASK
    size = LOAD_SIZE if opcode == LOAD else SINGLE_SIZE
    end = offset + size
    if end > len(code):
        raise ValueError(f"обрезанная команда по смещению {offset}")
    value = int.from_bytes(code[offset:end], "little")
    limit = CONSTANT_LIMIT << OPCODE_BITS if opcode == LOAD else OPCODE_MASK
    if opcode == LOAD:
        if value >= limit:
            raise ValueError(f"ненулевые резервные биты: {offset}")
    elif value > limit:
        raise ValueError(f"ненулевые резервные биты: {offset}")
    operand = value >> OPCODE_BITS if opcode == LOAD else None
    return Instruction(opcode, operand), end


def decode(code):
    """Декодировать программу для проверки или дизассемблирования."""
    result = []
    offset = 0
    while offset < len(code):
        instruction, offset = decode_one(code, offset)
        result.append(instruction)
    return result
