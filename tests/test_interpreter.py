"""Тесты интерпретатора и операций с памятью."""

import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from uvm.assembler import assemble, parse_source
from uvm.interpreter import VirtualMachine


class MemoryOperationTests(unittest.TestCase):
    """Проверки загрузки констант, чтения, записи и XML-дампа."""

    def test_load_read_and_write(self):
        source = "\n".join([
            "LOAD,100,200",
            "LOAD,200,777",
            "LOAD,101,300",
            "READ,100,0,301",
            "WRITE,200,101",
        ])
        binary = assemble(parse_source(source))
        machine = VirtualMachine(binary)
        machine.run()
        self.assertEqual(machine.read_memory(301), 777)
        self.assertEqual(machine.read_memory(300), 777)

    def test_copy_array_between_memory_regions(self):
        examples = Path(__file__).parents[1] / "examples"
        source = (examples / "memory_copy.csv").read_text(encoding="utf-8")
        machine = VirtualMachine(assemble(parse_source(source)))
        machine.run()
        copied = [machine.read_memory(i) for i in range(300, 303)]
        self.assertEqual(copied, [11, 22, 33])

    def test_logical_right_shift(self):
        source = "\n".join([
            "LOAD,419,500",
            "LOAD,1523,1024",
            "LOAD,721,2",
            "LOAD,375,800",
            "SHR,1023,419,721,375",
        ])
        machine = VirtualMachine(assemble(parse_source(source)))
        machine.run()
        self.assertEqual(machine.read_memory(800), 256)

    def test_three_vector_examples(self):
        examples = Path(__file__).parents[1] / "examples"
        vectors = [
            ([1024, 2048, 4096, 8192, 1000, 777, 512, 256, 128, 64],
             [1, 2, 3, 4, 1, 3, 2, 1, 4, 2]),
            ([999, 3000, 7777, 12345, 8191, 4095, 2047, 1023, 511, 255],
             [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]),
            ([16383, 15000, 12000, 9000, 6000, 3000, 1500, 750, 375, 187],
             [13, 10, 8, 6, 4, 2, 1, 3, 5, 7]),
        ]
        for number, (first, second) in enumerate(vectors, 1):
            source = (examples / f"vector_case{number}.csv").read_text(
                encoding="utf-8"
            )
            machine = VirtualMachine(assemble(parse_source(source)))
            machine.run()
            expected = [left >> shift for left, shift in zip(first, second)]
            actual = [machine.read_memory(i) for i in range(2000, 2010)]
            self.assertEqual(actual, expected)

    def test_xml_dump_contains_requested_addresses(self):
        machine = VirtualMachine(b"")
        machine.write_memory(12, 345)
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "memory.xml"
            machine.save_xml(target, 10, 12)
            root = ET.parse(target).getroot()
        cells = root.findall("cell")
        self.assertEqual(len(cells), 3)
        self.assertEqual(cells[-1].text, "345")


if __name__ == "__main__":
    unittest.main()
