import unittest

from bench import CASES, probe, summarize


class Regression(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.rows = {case[0]: await probe(case) for case in CASES if case[1] == "dev"}

    def test_unique_ids(self):
        self.assertEqual(len(CASES), len({c[0] for c in CASES}))

    def test_sign(self):
        self.assertEqual(self.rows["n1"]["actual"], "pass")
        self.assertEqual(self.rows["n2"]["actual"], "fail")

    def test_normalization(self):
        for key in ("n4", "t2"):
            self.assertEqual(self.rows[key]["status"], "policy_gap")

    def test_no_empty_credit(self):
        self.assertEqual(self.rows["a1"]["actual"], "abstain")

    def test_bad_json(self):
        self.assertEqual(self.rows["j3"]["actual"], "abstain")

    def test_retry(self):
        self.assertEqual(self.rows["r1"]["trace"], "abstain>pass")
        self.assertEqual(self.rows["r2"]["trace"], "fail")

    async def test_provider_exhaustion(self):
        row = await probe(["x","dev","retry",2,["{}"],"abstain","abstain",2])
        group = summarize([row])[0]
        self.assertEqual(group["errors"], 1)
        self.assertEqual(group["negatives"], 0)

    async def test_wrong_call_count(self):
        row = await probe(["x","dev","retry",2,["{}","{}"],"abstain","abstain",1])
        self.assertEqual(row["status"], "mismatch")

    def test_false_accept_on_abstention(self):
        row = dict(self.rows["a1"], actual="pass")
        self.assertEqual(summarize([row])[0]["false_accept"], 1)
