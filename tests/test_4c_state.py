import unittest

from fidelity.state import authority, decide, experiment


class LocalStatusTests(unittest.TestCase):
    def test_stale_can_look_like_success(self):
        stale = experiment("prior_output")
        self.assertTrue(stale["observation"]["content"])
        self.assertTrue(decide(stale)["exit"])
        self.assertFalse(decide(stale)["verified"])

    def test_lose_evidence_without_claiming_failure(self):
        good = experiment("lost_exit")
        self.assertTrue(good["truth"])
        self.assertEqual(authority(good), "unverified")

    def test_detect_later_loss_and_never_rerun(self):
        row = experiment("changed_after")
        self.assertEqual(row["before_change"], "verified")
        self.assertEqual(authority(row), "unverified")
        self.assertEqual(row["starts"], 1)

    def test_only_same_attempt_current_facts(self):
        for kind in ["wrong_content","cooperative_cancel","partial","nonzero","bad_key","not_started"]:
            with self.subTest(kind=kind):
                sample = experiment(kind)
                self.assertFalse(decide(sample)["verified"])
                self.assertTrue(decide(sample)["reported"])
