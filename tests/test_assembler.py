"""Тесты CSV-парсера первого этапа."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from uvm.assembler import parse_source


class AssemblerParserTests(unittest.TestCase):
    """Проверки разбора команд и ошибок входных данных."""

    def test_parse_all_instruction_shapes(self):
        source = "LOAD,902,565\nREAD,110,982,383\nWRITE,750,597\n"
        result = parse_source(source)
        self.assertEqual([item.name for item in result],
                         ["LOAD", "READ", "WRITE"])
        self.assertEqual(result[0].fields, {"A": 45, "B": 902, "C": 565})

    def test_reject_unknown_command(self):
        with self.assertRaises(ValueError):
            parse_source("NOPE,1,2")

    def test_reject_wrong_argument_count(self):
        with self.assertRaises(ValueError):
            parse_source("LOAD,1")


if __name__ == "__main__":
    unittest.main()
