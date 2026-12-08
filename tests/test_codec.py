"""Проверки машинного кодирования по тестам методички."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from uvm.assembler import assemble, parse_source


class MachineCodeTests(unittest.TestCase):
    """Байтовые последовательности должны совпадать со спецификацией."""

    def test_all_specification_sequences(self):
        source = "\n".join([
            "LOAD,902,565",
            "READ,110,982,383",
            "WRITE,750,597",
            "SHR,1023,419,721,375",
        ])
        expected = bytes.fromhex(
            "AD E1 00 00 6A 04 "
            "B6 1B 00 00 AC 07 7F 01 00 00 "
            "95 BB 00 00 AA 04 00 00 "
            "D9 FF 60 34 00 00 D1 02 00 B8 0B 00 00"
        )
        self.assertEqual(assemble(parse_source(source)), expected)

    def test_reject_field_overflow(self):
        with self.assertRaises(ValueError):
            assemble(parse_source("LOAD,999999999,565"))


if __name__ == "__main__":
    unittest.main()
