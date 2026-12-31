import unittest
from selective.render import render
from selective.observer import classify


class EvidenceTests(unittest.TestCase):
    def test_neither_exit_alone_nor_prose_is_proof(self):
        good = dict(bound=True, started=True, code=0, fresh=True, valid=True, canceled=False)
        self.assertEqual(classify(**good), "complete")
        for key in ("bound", "started", "fresh", "valid"):
            self.assertNotEqual(classify(**{**good, key: False}), "complete")
        self.assertEqual(classify(**{**good, "code": None}), "unknown")
        self.assertEqual(classify(**{**good, "code": 8}), "failed")

    def test_progress_is_not_completion(self):
        line=render(dict(kind="read",file="demo.log",amount=3,total=9))
        self.assertIn("3",line)
        self.assertIn("9",line)
        self.assertNotIn("완료",line)
        with self.assertRaises(ValueError):
            render(dict(kind="read",file="demo.log",amount=13,total=9))
