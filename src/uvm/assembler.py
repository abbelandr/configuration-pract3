"""Разбор CSV-программы в промежуточное представление УВМ."""

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Instruction:
    """Одна команда в виде кода операции и именованных полей."""

    name: str
    fields: dict[str, int]


COMMAND_FIELDS = {
    "LOAD": ("A", "B", "C"),
    "READ": ("A", "B", "C", "D"),
    "WRITE": ("A", "B", "C"),
    "SHR": ("A", "B", "C", "D", "E"),
}


def parse_source(source: str) -> list[Instruction]:
    """Преобразовать CSV-текст в список команд."""
    instructions = []
    for line_number, row in enumerate(csv.reader(source.splitlines()), 1):
        if not row or not any(cell.strip() for cell in row):
            continue
        if row[0].strip().startswith("#"):
            continue
        name = row[0].strip().upper()
        if name not in COMMAND_FIELDS:
            raise ValueError(f"Строка {line_number}: неизвестная команда {name}")
        expected = len(COMMAND_FIELDS[name])
        if len(row) != expected:
            raise ValueError(
                f"Строка {line_number}: для {name} нужно {expected - 1} аргумента"
            )
        try:
            values = [int(value.strip(), 0) for value in row[1:]]
        except ValueError as error:
            raise ValueError(f"Строка {line_number}: ожидаются целые числа") from error
        fields = dict(zip(COMMAND_FIELDS[name], [opcode(name), *values]))
        instructions.append(Instruction(name, fields))
    return instructions


def opcode(name: str) -> int:
    """Вернуть числовой код команды."""
    return {"LOAD": 45, "READ": 54, "WRITE": 21, "SHR": 25}[name]


def print_ir(instructions: list[Instruction]) -> None:
    """Напечатать промежуточное представление в виде полей."""
    for item in instructions:
        print(f"{item.name}: " + ", ".join(
            f"{key}={value}" for key, value in item.fields.items()
        ))


def main() -> None:
    """Запустить CLI ассемблера первого этапа."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 2")
    parser.add_argument("source", type=Path, help="CSV-файл программы")
    parser.add_argument("output", type=Path, help="Выходной бинарный файл")
    parser.add_argument("--test", action="store_true", help="Показать поля команд")
    args = parser.parse_args()
    instructions = parse_source(args.source.read_text(encoding="utf-8"))
    if args.test:
        print_ir(instructions)
    else:
        print(f"Разобрано команд: {len(instructions)}")


if __name__ == "__main__":
    main()
