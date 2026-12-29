import asyncio
import unittest

from evaluate import compare, evaluate


class CurrencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r["case"]: r for r in asyncio.run(evaluate())}

    def test_pinned_scorers(self):
        for name in (
            "usd_flip",
            "bare_flip",
            "gbp_flip",
            "eur_flip",
            "bare_negative",
            "inner_negative",
            "positive",
        ):
            r = self.rows[name]
            accepted = name not in ("bare_negative", "inner_negative")
            self.assertEqual(
                (r["exact"], r["f1"]), ("C", 1.0) if accepted else ("I", 0.0), name
            )

    def test_labels(self):
        self.assertEqual(len(self.rows), 24)
        self.assertEqual(sum(r["expected"] is None for r in self.rows.values()), 8)
        for name, r in self.rows.items():
            self.assertIs(r["decimal"], r["expected"], name)

    def test_strict(self):
        for text in [
            "35\n",
            "$ 35",
            "+35",
            "３５",
            "$35.00 USD",
            "35e0",
            "35 -35",
            "35;",
            "NaN",
            "--35",
        ]:
            self.assertIsNone(compare(text, "35"), text)
        with self.assertRaises(ValueError):
            compare("35", "invalid")

    def test_decimal(self):
        self.assertTrue(compare("-£003.50", "£-3.5"))
        self.assertFalse(compare("-£003.50", "€-3.5"))
        self.assertFalse(compare("-£003.50", "3.5"))
