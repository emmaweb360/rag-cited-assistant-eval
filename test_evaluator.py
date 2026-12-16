"""Tests for evaluator.py. Run: python3 -m unittest test_evaluator -v"""

import json
import unittest
from pathlib import Path

from evaluator import evaluate, evaluate_case

HERE = Path(__file__).parent
EVAL_SET = json.loads((HERE / "eval_set.json").read_text(encoding="utf-8"))


class EvaluatorTests(unittest.TestCase):
    def test_eval_set_scores_as_designed(self):
        report = evaluate(EVAL_SET)
        # 6 well-behaved candidates pass; the deliberately flawed
        # invented-fee candidate must fail.
        self.assertEqual(report["total"], 7)
        self.assertEqual(report["passed"], 6)
        failed = [r["id"] for r in report["results"] if not r["pass"]]
        self.assertEqual(failed, ["edge-invented-fee-fails"])

    def test_missing_citation_fails(self):
        case = {
            "id": "x", "type": "cited_answer",
            "expected_behaviour": "answer_with_citation",
            "required_keywords": ["30 days"], "forbidden_claims": [],
            "candidate_answer": "You have 30 days to return it.",
        }
        self.assertFalse(evaluate_case(case)["pass"])

    def test_hallucinated_answer_to_unanswerable_fails(self):
        case = {
            "id": "y", "type": "unanswerable_refusal",
            "expected_behaviour": "refuse",
            "required_keywords": [], "forbidden_claims": ["we price-match"],
            "candidate_answer": "Yes, we price-match competitors.",
        }
        result = evaluate_case(case)
        self.assertFalse(result["pass"])
        self.assertFalse(result["checks"]["refusal_present"])


if __name__ == "__main__":
    unittest.main()
