import unittest
from lab.long_context import transcript, batches, question, CODE, plan, schedule

class LongContextTest(unittest.TestCase):
    def test_prefix(self):
        a=transcript(8)
        b=transcript(16)
        self.assertEqual(a,b[:len(a)])
        self.assertEqual(len(a),16)
        self.assertEqual([m['role'] for m in a],['user','assistant']*8)
        self.assertEqual(str(b).count(CODE),1)
        self.assertNotIn(CODE, str(batches())+question(False))
        self.assertTrue(question(True).startswith(question(False)))
        self.assertIn('Korean', question(True))
        self.assertNotIn('Korean', question(False))

    def test_manual(self):
        for n in (2,4,8):
            s=schedule(n)
            self.assertEqual(n,len(s))
            self.assertEqual(s[-1],8)
            self.assertEqual(s[0]*n,8)
        self.assertEqual(schedule(0),[])
        self.assertRaises(ValueError,schedule,5)
        self.assertEqual(len(plan()),len({x["key"] for x in plan()}))
