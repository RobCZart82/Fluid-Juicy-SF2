import sys
import tempfile
import unittest
from pathlib import Path

from make_fixture import generate

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from compare_banks import inventory


class BankInventory(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            bank = Path(directory) / "test bank.sf2"
            generate(bank, multitimbral=True)
            result = inventory(bank)
            self.assertEqual(result["file"], bank.name)
            self.assertEqual(result["presets"], 5)
            self.assertEqual(result["sampleHeaders"], 1)
            self.assertEqual(result["bank0Programs"], 2)
            self.assertEqual(result["missingBank0"], list(range(2, 128)))
            self.assertEqual(result["drumKits"], [0])
            bank.write_bytes(bank.read_bytes()[:-1])
            with self.assertRaises(ValueError):
                inventory(bank)


if __name__ == "__main__":
    unittest.main()
