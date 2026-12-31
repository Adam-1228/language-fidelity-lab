import unittest
from release.audit import evaluate, integrity, quantiles, summarize
from release.cases import DATA, MODES, RECOVER, fixture, digest, plan, read, subjects
from release.check import unpack


class PreDisplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries=plan()
        cls.rows=unpack(read(DATA/'trace.json'))

    def test_cohort(self):
        records,cases=subjects()
        self.assertEqual(len(cases),244)
        self.assertEqual(len(records),16)
        self.assertEqual(len({s['damaged'] for s in cases}),58)
        for mode in MODES:
            self.assertEqual(sorted(s['index'] for k,s in self.entries if k==mode),list(range(244)))

    def test_recovery_sources(self):
        for i,(mode,s) in enumerate(self.entries):
            if mode in RECOVER:
                _,anchor,primary,journal=fixture(i,mode,s)
                self.assertEqual(anchor,digest(journal))
                self.assertNotEqual(primary,journal)

    def test_missing_pin_means_no_oracle(self):
        for i,(mode,s) in enumerate(self.entries):
            if mode=='pin_missing':
                req,anchor,primary,journal=fixture(i,mode,s)
                self.assertIsNone(anchor)
                self.assertEqual(primary,journal)
                self.assertEqual(set(req),{'key','span','raw','flash'})

    def test_clock_and_aggregation(self):
        integrity()
        self.assertEqual(summarize(self.rows),read(DATA/'summary.json'))
        self.assertEqual(quantiles(range(1000,101000,1000))['p95'],95)

    def test_transient_write_counts_even_when_final_is_valid(self):
        i=next(i for i,(m,_) in enumerate(self.entries) if m=='intact')
        mode,s=self.entries[i]
        row=self.rows[i]
        counterfeit=dict(row,writes=[s['damaged'],*row['writes']])
        verdict=evaluate(i,mode,s,counterfeit)
        self.assertTrue(verdict['unsafe'])
        self.assertFalse(verdict['restored'])

    def test_quiet_hold_is_not_recovery(self):
        i=next(i for i,(m,_) in enumerate(self.entries) if m=='unavailable')
        mode,s=self.entries[i]
        verdict=evaluate(i,mode,s,self.rows[i])
        self.assertTrue(verdict['withheld'])
        self.assertFalse(verdict['restored'])

    def test_100_ms_threshold_inclusive(self):
        i=next(i for i,(m,_) in enumerate(self.entries) if m=='intact')
        mode,s=self.entries[i]
        row=dict(self.rows[i],ui=20,verify=5,filter=5)
        self.assertTrue(evaluate(i,mode,s,dict(row,elapsed_us=100000))['within'])
        self.assertFalse(evaluate(i,mode,s,dict(row,elapsed_us=100001))['within'])

    def test_gate_sees_no_clean_reference(self):
        for i,(mode,s) in enumerate(self.entries):
            req,_,_,_=fixture(i,mode,s)
            if mode in MODES:
                self.assertNotIn('facts',req)
                self.assertNotIn('damaged',req)
                self.assertFalse(req['flash'])
