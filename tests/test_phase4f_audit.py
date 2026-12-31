import unittest
from precision.corpus import load
from precision.check import check
from precision.study import audit,blind
from precision.positions import sweep


class StudyAudit(unittest.TestCase):
    def test_complete_replay(self):
        self.assertEqual(check(), load("summary"))

    def test_supplement(self):
        results=sweep()
        self.assertEqual(results, load("positions"))
        for code,kind,gap,zone,shown in results['failures']:
            self.assertTrue(code.startswith('S') and shown and gap>=0)
            self.assertIn(zone,('file','number','other'))
            self.assertIn(kind,('mark-first','mark-last'))

    def test_blind_one_source_per_group(self):
        groups,lookup=blind(load("streams"),load("machine"))
        self.assertEqual(len(lookup),44)
        for g in groups:
            self.assertTrue(all(set(p)=={"id","korean","source"} for p in g))
            self.assertEqual(len(g),len({p['source'] for p in g}))

    def test_duplicate_grade(self):
        review=load('review')
        review['answers'][-1]=review['answers'][0]
        with self.assertRaises(ValueError):
            audit(load("streams"),load("machine"),review)

    def test_independent_literals_and_fields(self):
        # Reverse only a condition while keeping the same numbers and identifiers.
        rows=load("streams")
        case=next(r for r in rows if r['group']=='compound' and r['arm']=='strict' and r['id']=='S01')
        case['shown']=case['shown'].replace('승인 전','승인 후')
        res=audit(rows,load('machine'),load('review'))['event']['rows'][0]
        self.assertTrue(res['literals'])
        self.assertFalse(res['fields'])
        self.assertFalse(res['full'])
