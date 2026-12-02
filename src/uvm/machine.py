"""Стековая УВМ с раздельной памятью кода и целочисленных данных."""

from .codec import decode_one
from .instructions import CONSTANT_LIMIT, LOAD, READ, WRITE, NOT

MEMORY_SIZE = CONSTANT_LIMIT
WRITE_OPERANDS = 2


class Machine:
    """Исполнять код из неизменяемых bytes до конца файла."""

    def __init__(self, code, memory_size=MEMORY_SIZE):
        """Создать нулевую память данных и пустой стек."""
        if memory_size <= 0:
            raise ValueError("размер памяти должен быть положительным")
        self.code = bytes(code)
        self.memory = [0] * memory_size
        self.stack = []
        self.pc = 0
        self.handlers = {LOAD: self.load, READ: self.read, WRITE: self.write}
        self.handlers[NOT] = self.bitwise_not

    def require(self, count):
        """Проверить глубину стека до изменения состояния команды."""
        if len(self.stack) < count:
            raise ValueError(f"недостаточно элементов стека: нужно {count}")

    def address(self, value):
        """Проверить адрес, запретив в том числе отрицательную индексацию."""
        if not 0 <= value < len(self.memory):
            raise ValueError(f"адрес вне памяти: {value}")
        return value

    def load(self, instruction):
        """Положить константу B на вершину стека."""
        self.stack.append(instruction.operand)

    def read(self, instruction):
        """Заменить вершину-адрес значением из памяти данных."""
        self.require(1)
        address = self.address(self.stack[-1])
        self.stack[-1] = self.memory[address]

    def write(self, instruction):
        """Снять значение, затем адрес под ним и записать значение."""
        self.require(WRITE_OPERANDS)
        address = self.address(self.stack[-WRITE_OPERANDS])
        value = self.stack.pop()
        self.stack.pop()
        self.memory[address] = value

    def bitwise_not(self, instruction):
        """Заменить вершину стека целочисленным побитовым отрицанием."""
        self.require(1)
        self.stack[-1] = ~self.stack[-1]

    def run(self):
        """Читать, декодировать и исполнять команды по очереди."""
        while self.pc < len(self.code):
            try:
                instruction, following = decode_one(self.code, self.pc)
                if instruction.opcode not in self.handlers:
                    raise ValueError("операция еще не реализована")
                self.handlers[instruction.opcode](instruction)
            except ValueError as error:
                raise ValueError(f"PC={self.pc}: {error}") from error
            self.pc = following
        return self.memory
