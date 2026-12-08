"""Разбор CSV-программы и создание машинного кода УВМ."""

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
OPCODES = {"LOAD": 45, "READ": 54, "WRITE": 21, "SHR": 25}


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
            raise ValueError(
                f"Строка {line_number}: неизвестная команда {name}"
            )
        expected = len(COMMAND_FIELDS[name]) - 1
        if len(row) != expected + 1:
            raise ValueError(
                f"Строка {line_number}: нужно аргументов: {expected}"
            )
        try:
            values = [int(value.strip(), 0) for value in row[1:]]
        except ValueError as error:
            raise ValueError(
                f"Строка {line_number}: ожидаются целые числа"
            ) from error
        fields = dict(zip(COMMAND_FIELDS[name], [OPCODES[name], *values]))
        instructions.append(Instruction(name, fields))
    return instructions


def print_ir(instructions: list[Instruction]) -> None:
    """Напечатать промежуточное представление в виде полей."""
    for item in instructions:
        fields = ", ".join(
            f"{key}={value}" for key, value in item.fields.items()
        )
        print(f"{item.name}: {fields}")


def assemble(instructions: list[Instruction]) -> bytes:
    """Собрать последовательность машинных команд."""
    from .codec import encode_instruction

    return b"".join(encode_instruction(item) for item in instructions)


def main() -> None:
    """Запустить CLI ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ, вариант 2")
    parser.add_argument("source", type=Path, help="CSV-файл программы")
    parser.add_argument("output", type=Path, help="Выходной бинарный файл")
    parser.add_argument(
        "--test", action="store_true", help="Показать поля и байты"
    )
    args = parser.parse_args()
    instructions = parse_source(args.source.read_text(encoding="utf-8"))
    machine_code = assemble(instructions)
    args.output.write_bytes(machine_code)
    if args.test:
        print_ir(instructions)
        print("Байты:", ", ".join(f"0x{byte:02X}" for byte in machine_code))
    print(f"Размер бинарного файла: {len(machine_code)} байт")


if __name__ == "__main__":
    main()
