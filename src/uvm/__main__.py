"""CLI ассемблера УВМ, вариант 24."""

import argparse
import sys
from pathlib import Path

from .assembler import parse_source
from .codec import encode
from .dump import save_dump, validate_range
from .machine import Machine, MEMORY_SIZE


def parser():
    """Создать параметры ассемблера."""
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="CSV в машинный код")
    assembler.add_argument("--input", "-i", type=Path, required=True)
    assembler.add_argument("--output", "-o", type=Path, required=True)
    assembler.add_argument("--test", action="store_true")
    runner = commands.add_parser("run", help="Исполнить бинарный код")
    runner.add_argument("--input", "-i", type=Path, required=True)
    runner.add_argument("--output", "-o", type=Path, required=True)
    runner.add_argument("--start", type=int, required=True)
    runner.add_argument("--end", type=int, required=True)
    return cli


def assemble(args):
    """Транслировать CSV, записать бинарный файл и вывести его размер."""
    if args.input.resolve() == args.output.resolve():
        raise ValueError("исходный и выходной файлы должны различаться")
    program = parse_source(args.input.read_text(encoding="utf-8-sig"))
    code = encode(program)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(code)
    if args.test:
        print(", ".join(f"0x{value:02X}" for value in code))
    print(f"Размер: {len(code)} байт")


def main(argv=None):
    """Вернуть 0 при успехе, 1 при ошибке данных, 2 при ошибке CLI."""
    args = parser().parse_args(argv)
    try:
        actions = {"assemble": assemble, "run": execute}
        actions[args.command](args)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


def execute(args):
    """Проверить диапазон, исполнить программу и сохранить XML-дамп."""
    validate_range(MEMORY_SIZE, args.start, args.end)
    if args.input.resolve() == args.output.resolve():
        raise ValueError("бинарный файл и дамп должны различаться")
    machine = Machine(args.input.read_bytes())
    save_dump(machine.run(), args.output, args.start, args.end)
    print(f"Дамп: {args.output}, адреса {args.start}..{args.end}")


if __name__ == "__main__":
    raise SystemExit(main())
