import unittest
from precision.events import extract
from release.startup import analyze
from release.cases import DATA, MODES, plan, read
from release.check import unpack
from release.audit import quantiles


class AdditionalChecks(unittest.TestCase):
    def test_pairs(self):
        trial=read(DATA/"startup.json")
        self.assertEqual(len(trial["batches"]),8)
        self.assertEqual(analyze(trial["batches"]),trial["summary"])

    def test_process_clocks(self):
        trace=unpack(read(DATA/"trace.json"))
        rows=[r for r,(m,_) in zip(trace,plan(),strict=True) if m in MODES]
        self.assertEqual(len(rows),3172)
        self.assertEqual(quantiles([r['filter']+r['verify'] for r in rows]),
                         dict(p50=2.1,p95=2.8,p99=3.7,max=10.2))
        self.assertTrue(all(r['filter']+r['verify']<=r['ui']+2 for r in rows))

    def test_wrong_authority_and_flash_controls(self):
        trace=unpack(read(DATA/"trace.json"))
        for r,(mode,s) in zip(trace,plan(),strict=True):
            if mode=='bad_authority':
                self.assertEqual(extract(r["writes"][0]),s["facts"]|dict(count=s["facts"]["count"]+1))
            if mode=='flash':
                self.assertEqual(r['writes'][0],s['damaged'])
                self.assertEqual(len(r['writes']),2)
