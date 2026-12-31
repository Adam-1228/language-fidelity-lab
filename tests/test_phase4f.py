import unittest
from precision.events import render, extract


class QualifierTest(unittest.TestCase):
    def setUp(self):
        self.record = dict(file="x.log", first="save", second="verify", when=0,
                           count=3, limit=True, veto="approval")

    def test_order_matters(self):
        text = render(self.record)
        self.assertEqual(extract(text), self.record)
        self.assertNotEqual(extract(text.replace("저장", "검사")), self.record)

    def test_missing_facts(self):
        for key in self.record:
            with self.assertRaises(ValueError):
                render({k:v for k,v in self.record.items() if k != key})

    def test_negation_and_time(self):
        text = render(self.record)
        for miss in ("방금 ", "최대 ", "않", "승인", "먼저 "):
            self.assertIn(miss, text)
            self.assertNotEqual(extract(text.replace(miss, "")), self.record)

    def test_invalid(self):
        for patch in (dict(when=True), dict(first='verify'), dict(limit=1),
                      dict(count=0), dict(file='x.log,done'), dict(veto='unknown')):
            with self.assertRaises(ValueError):
                render(self.record | patch)
