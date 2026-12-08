"""Упаковка и распаковка полей машинных команд УВМ."""

from .assembler import Instruction


FORMATS = {
    "LOAD": (6, 27, 14),
    "READ": (6, 27, 15, 27),
    "WRITE": (6, 27, 27),
    "SHR": (6, 15, 27, 27, 27),
}
FIELD_NAMES = {
    "LOAD": ("A", "B", "C"),
    "READ": ("A", "B", "C", "D"),
    "WRITE": ("A", "B", "C"),
    "SHR": ("A", "B", "C", "D", "E"),
}


def pack_fields(values: tuple[int, ...], widths: tuple[int, ...]) -> bytes:
    """Упаковать поля от младших битов к старшим в little-endian."""
    if len(values) != len(widths):
        raise ValueError("Количество значений не совпадает с форматом")
    packed = 0
    offset = 0
    for value, width in zip(values, widths):
        if value < 0 or value >= (1 << width):
            raise ValueError(f"Значение {value} не помещается в {width} бит")
        packed |= value << offset
        offset += width
    return packed.to_bytes((offset + 7) // 8, "little")


def unpack_fields(data: bytes, widths: tuple[int, ...]) -> tuple[int, ...]:
    """Извлечь поля из little-endian последовательности байтов."""
    packed = int.from_bytes(data, "little")
    values = []
    offset = 0
    for width in widths:
        values.append((packed >> offset) & ((1 << width) - 1))
        offset += width
    return tuple(values)


def encode_instruction(instruction: Instruction) -> bytes:
    """Преобразовать промежуточную команду в машинные байты."""
    names = FIELD_NAMES[instruction.name]
    widths = FORMATS[instruction.name]
    values = tuple(instruction.fields[name] for name in names)
    return pack_fields(values, widths)


def decode_instruction(data: bytes, name: str) -> dict[str, int]:
    """Декодировать байты одной команды по её известному типу."""
    names = FIELD_NAMES[name]
    values = unpack_fields(data, FORMATS[name])
    return dict(zip(names, values))
