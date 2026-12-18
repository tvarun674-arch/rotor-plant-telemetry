import unittest, json
from pathlib import Path

r = json.loads(Path("report.json").read_text())


class Report(unittest.TestCase):
    def test_grain(self):
        keys = ["machine", "shift"]
        self.assertEqual(len(r), len({tuple(x[k] for k in keys) for x in r}))

    def test_reconciliation(self):
        self.assertTrue(
            sum(x["samples"] for x in r) == 10000000
            and all(0 <= x["good"] <= x["running"] <= x["samples"] for x in r)
        )

    def test_complete(self):
        self.assertTrue(all(v is not None for row in r for v in row.values()))
