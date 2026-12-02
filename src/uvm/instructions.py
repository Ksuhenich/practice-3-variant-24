"""Формат команд варианта 24."""

from dataclasses import dataclass

OPCODE_BITS = 6
CONSTANT_BITS = 13
CONSTANT_LIMIT = 1 << CONSTANT_BITS
OPCODE_MASK = (1 << OPCODE_BITS) - 1
LOAD = 54
READ = 46
WRITE = 43
NOT = 35
LOAD_SIZE = 3
SINGLE_SIZE = 1
COMMANDS = {"LOAD": LOAD, "READ": READ, "WRITE": WRITE, "NOT": NOT}


@dataclass(frozen=True)
class Instruction:
    """Поля A и B одной команды; B отсутствует у однобайтных команд."""

    opcode: int
    operand: int | None = None

    def __post_init__(self):
        """Проверить поля даже при создании команды напрямую из Python."""
        if self.opcode not in COMMANDS.values():
            raise ValueError(f"неизвестный код операции: {self.opcode}")
        if self.opcode == LOAD:
            self.validate_operand()
        elif self.operand is not None:
            raise ValueError("у команды нет поля B")

    def validate_operand(self):
        """Разрешить целую беззнаковую константу ровно в 13 битах."""
        if type(self.operand) is not int:
            raise ValueError("LOAD требует целую константу")
        if not 0 <= self.operand < CONSTANT_LIMIT:
            raise ValueError("константа должна быть в диапазоне 0..8191")

    def fields(self):
        """Представить команду в формате теста из спецификации."""
        if self.operand is None:
            return f"A={self.opcode}"
        return f"A={self.opcode}, B={self.operand}"
