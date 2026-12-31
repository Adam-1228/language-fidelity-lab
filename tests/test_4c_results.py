import unittest

from fidelity.analyze import evaluate, missing_parts, read, render_completion
from fidelity.design import blocks, items, judging


class RecoveryTests(unittest.TestCase):
    def test_input_labels_are_not_given_to_translator(self):
        from fidelity.design import prompt
        import json

        for _, arm, batch in blocks():
            wire = json.loads(prompt(arm,batch).split("\n")[-1])
            for row in wire:
                self.assertEqual(set(row), {"target","text"})

    def test_judge_inputs_hide_protocol_and_reuse_identical_results(self):
        by_arm = read("responses")
        blind = list(judging(by_arm))
        self.assertEqual(len(blind),8)
        import json
        for _,entries,request in blind:
            payload=json.loads(request.split("\n")[-1])
            self.assertEqual(len(entries),len(payload))
            for row in payload:
                self.assertEqual(set(row),{"source","target","candidate"})
        self.assertEqual(sum(len(b) for _,b,_ in blind),len({(r["id"],r["text"]) for r in by_arm})+16)

    def test_token_policy_allows_order_changes(self):
        row={"text":"12件のうち9件","literals":[]}
        self.assertFalse(missing_parts(row,"9 of 12 records"))
        self.assertEqual(missing_parts(row,"9 of 13 records"),["12"])
        self.assertIn("公開",missing_parts(items()[30],"Publish"))

    def test_truth_and_language_are_both_required(self):
        rows={r["mode"]:r for r in read("states")}
        for key in ("nonzero","bad_key","wrong_content","lost_exit"):
            for lang in ("ko","en","ja","zh"):
                unverified=render_completion(lang,"claim",rows[key],True)
                self.assertEqual(unverified["mode"],"pending")
                self.assertNotIn("claim",unverified["message"])
        self.assertEqual(render_completion("ko","claim",rows["success"],False)["mode"],"pending")
        self.assertEqual(render_completion("ko","claim",rows["success"],True)["message"],"claim")

    def test_archived_results_recompute(self):
        result=evaluate()
        self.assertEqual(read("summary"),result)
        self.assertEqual(result["combined"]["n"],216)
        self.assertEqual(result["judgeChecks"],16)
