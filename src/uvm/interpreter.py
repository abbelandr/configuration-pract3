"""Интерпретатор УВМ с общей памятью команд и данных."""

import argparse
import xml.etree.ElementTree as et
from pathlib import Path

from .codec import FORMATS, FIELD_NAMES, unpack_fields

OPCODE_NAMES = {45: "LOAD", 54: "READ", 21: "WRITE", 25: "SHR"}
MAX_ADDRESS = 1_000_000


class VirtualMachine:
    """Выполняет машинную программу в едином адресном пространстве."""

    def __init__(self, program: bytes, memory_size: int = 65536):
        """Создать память и поместить в её начало машинную программу."""
        self.memory = list(program) + [0] * max(0, memory_size - len(program))
        self.program_size = len(program)
        self.pc = 0

    def read_memory(self, address: int) -> int:
        """Прочитать значение из памяти с проверкой адреса."""
        self._check_address(address)
        if address >= len(self.memory):
            return 0
        return self.memory[address]

    def write_memory(self, address: int, value: int) -> None:
        """Записать целое значение в память, расширив её при необходимости."""
        self._check_address(address)
        if address >= len(self.memory):
            self.memory.extend([0] * (address + 1 - len(self.memory)))
        self.memory[address] = value

    @staticmethod
    def _check_address(address: int) -> None:
        """Проверить допустимость адреса памяти."""
        if address < 0 or address > MAX_ADDRESS:
            raise ValueError(f"Недопустимый адрес памяти: {address}")

    def _fetch(self) -> tuple[str, dict[str, int]]:
        """Прочитать и декодировать следующую команду."""
        if self.pc >= self.program_size:
            raise StopIteration
        opcode = self.read_memory(self.pc) & 0x3F
        if opcode not in OPCODE_NAMES:
            raise ValueError(
                f"Неизвестный код операции {opcode} по адресу {self.pc}"
            )
        name = OPCODE_NAMES[opcode]
        bit_count = sum(FORMATS[name])
        size = (bit_count + 7) // 8
        raw = bytes(self.read_memory(self.pc + offset) & 0xFF
                    for offset in range(size))
        values = unpack_fields(raw, FORMATS[name])
        fields = dict(zip(FIELD_NAMES[name], values))
        self.pc += size
        return name, fields

    def execute_one(self, name: str, fields: dict[str, int]) -> None:
        """Выполнить одну команду, поддерживаемую текущим этапом."""
        if name == "LOAD":
            self.write_memory(fields["B"], fields["C"])
            return
        if name == "READ":
            base = self.read_memory(fields["B"])
            value = self.read_memory(base + fields["C"])
            self.write_memory(fields["D"], value)
            return
        if name == "WRITE":
            value = self.read_memory(fields["B"])
            destination = self.read_memory(fields["C"])
            self.write_memory(destination, value)
            return
        if name == "SHR":
            base = self.read_memory(fields["C"])
            first = self.read_memory(base + fields["B"])
            shift = self.read_memory(fields["D"])
            destination = self.read_memory(fields["E"])
            if first < 0 or shift < 0:
                raise ValueError(
                    "Логический сдвиг требует неотрицательных значений"
                )
            self.write_memory(destination, first >> shift)
            return
        raise ValueError(f"Неизвестная команда: {name}")

    def run(self) -> list[int]:
        """Последовательно выполнить все команды программы."""
        while self.pc < self.program_size:
            name, fields = self._fetch()
            self.execute_one(name, fields)
        return self.memory

    def save_xml(self, path: Path, start: int, end: int) -> None:
        """Сохранить указанный включительный диапазон памяти в XML."""
        if start < 0 or end < start or end > MAX_ADDRESS:
            raise ValueError("Некорректный диапазон дампа памяти")
        root = et.Element("memory", start=str(start), end=str(end))
        for address in range(start, end + 1):
            cell = et.SubElement(root, "cell", address=str(address))
            cell.text = str(self.read_memory(address))
        et.indent(root, space="  ")
        et.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def main() -> None:
    """Запустить интерпретатор из командной строки."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ, вариант 2")
    parser.add_argument("binary", type=Path, help="Бинарная программа")
    parser.add_argument("dump", type=Path, help="Файл XML для дампа")
    parser.add_argument("start", type=int, help="Начальный адрес дампа")
    parser.add_argument("end", type=int, help="Конечный адрес дампа")
    args = parser.parse_args()
    machine = VirtualMachine(args.binary.read_bytes())
    machine.run()
    machine.save_xml(args.dump, args.start, args.end)
    print(f"Выполнение завершено. Дамп: {args.dump}")


if __name__ == "__main__":
    main()
