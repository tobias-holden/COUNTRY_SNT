"""Country-wide EIR input checks using the native framework parser."""
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from validate_inputs import FILES, validate_eir_file

FRAMEWORK = Path(os.environ.get("COUNTRY_SNT_FRAMEWORK_DIR", ROOT / "snt_emod_template")).resolve()
NATIVE = FRAMEWORK / "simulation_openmalaria/run_simulations/run_intervention_history/district_eir.py"


@unittest.skipUnless(NATIVE.is_file(), "Initialize the patched framework")
class TestDistrictEIR(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name) / "ZZZ"
        shutil.copytree(ROOT / "IO/simulation_inputs/PLACEHOLDER", self.folder)

    def result(self):
        return validate_eir_file(self.folder, "district_eir.csv", FRAMEWORK, FILES)

    def test_full_table(self):
        errors, count = self.result()
        self.assertFalse(errors, errors)
        self.assertEqual(count, 2)

    def test_missing_and_extra_districts(self):
        (self.folder / "district_eir.csv").write_text("DS_Name,annual_eir\nPLACEHOLDER_A,5\nUNKNOWN,100\n")
        errors, count = self.result()
        self.assertEqual(count, 0)
        self.assertTrue(any("PLACEHOLDER_B" in msg and "UNKNOWN" in msg for msg in errors))

    def test_invalid_and_duplicate_inputs(self):
        for text in ("DS_Name,annual_eir\nPLACEHOLDER_A,nan\nPLACEHOLDER_B,100\n",
                     "DS_Name,annual_eir\nPLACEHOLDER_A,5\nPLACEHOLDER_A,10\nPLACEHOLDER_B,100\n"):
            with self.subTest(text=text):
                (self.folder / "district_eir.csv").write_text(text)
                errors, count = self.result()
                self.assertTrue(errors)
                self.assertEqual(count, 0)
