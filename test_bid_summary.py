"""Test bid_summary.py with small, fictitious numbers you can check by hand.

Run from the project folder:
    python -m unittest -v
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent / "bid_summary.py"

# Fictitious bid schedule. The hand calculation:
#
#   Site Work:  1 x 1,000.00 = 1,000.00
#              20 x    25.00 =   500.00
#                              --------
#                              1,500.00   (2 items, 1,500 / 2,000 = 75.0%)
#
#   Concrete:   4 x   100.00 =   400.00
#             100 x     1.00 =   100.00
#                              --------
#                                500.00   (2 items,   500 / 2,000 = 25.0%)
#
#   Grand total: 1,500 + 500 = 2,000.00   (4 items)
#
#   Item C3 has no quantity, so it must be rejected and NOT counted.
TEST_CSV = """item,section,description,unit,quantity,unit_price
S1,Site Work,Mobilization,LS,1,1000.00
S2,Site Work,Excavation,CY,20,25.00
C1,Concrete,Footings,CY,4,100.00
C2,Concrete,Slab,SF,100,1.00
C3,Concrete,Rebar,LB,,1.00
"""


class TestBidSummary(unittest.TestCase):
    def setUp(self):
        # Work in a temporary folder that is deleted after each test,
        # so the real bid_schedule.csv and summary.md are never touched.
        self.tmp = tempfile.TemporaryDirectory()
        folder = Path(self.tmp.name)
        csv_file = folder / "test_bids.csv"
        md_file = folder / "test_summary.md"
        csv_file.write_text(TEST_CSV, encoding="utf-8")

        # Run the script exactly as you would in PowerShell.
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(csv_file), str(md_file)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)  # 0 = no crash
        self.summary = md_file.read_text(encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_section_totals(self):
        self.assertIn("| Site Work | 2 | $1,500.00 | 75.0% |", self.summary)
        self.assertIn("| Concrete | 2 | $500.00 | 25.0% |", self.summary)

    def test_grand_total(self):
        self.assertIn("| **Grand Total** | **4** | **$2,000.00** | **100.0%** |", self.summary)

    def test_line_amounts(self):
        self.assertIn("| S2 | Site Work | Excavation | CY | 20 | $25.00 | $500.00 |", self.summary)
        self.assertIn("| C1 | Concrete | Footings | CY | 4 | $100.00 | $400.00 |", self.summary)

    def test_row_with_missing_quantity_is_rejected(self):
        self.assertIn("## Rejected Rows (1)", self.summary)
        self.assertIn("| 6 | C3 | missing quantity |", self.summary)  # line 6 of the CSV


if __name__ == "__main__":
    unittest.main()
