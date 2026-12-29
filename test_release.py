import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import bench


class ReleaseTests(unittest.IsolatedAsyncioTestCase):
    async def test_fraction_retries_before_integral_decimal(self):
        replies = ['{"answer":2.0000000000000001}', '{"answer":2.0}']
        case = ["precision", "dev", "retry", 2, replies, "pass", "pass", 2]
        self.assertEqual((await bench.probe(case))["trace"], "abstain>pass")

    def test_cli_default_preserves_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, bench.__file__], cwd=tmp, check=True)
            self.assertFalse((Path(tmp) / "results").exists())
            self.assertTrue((Path(tmp) / "dev-results/report.json").exists())
