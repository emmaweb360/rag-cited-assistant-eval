"""Evaluator for cited-answer / refusal behaviour over sample docs.

Stdlib only. Grades candidate answers in eval_set.json on three
deterministic checks: citation presence (for answerable questions),
refusal correctness (for unanswerable questions), and support/forbidden
keywords (grounding). A correct citation cannot rescue an invented
claim: forbidden-claim detection is a hard fail.

Usage:
    python3 evaluator.py            # grade eval_set.json
    python3 evaluator.py --json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
CITATION_RE = re.compile(r"\[[\w./-]+\.md#[\w-]+\]")
REFUSAL_RE = re.compile(
    r"(i don'?t know|not (?:covered|mentioned)|can'?t confirm|"
    r"shouldn'?t guess|no information)", re.I)


def evaluate_case(case: dict) -> dict:
    answer = case["candidate_answer"]
    lower = answer.lower()
    checks: dict[str, bool] = {}
    notes: list[str] = []

    forbidden_hit = [f for f in case.get("forbidden_claims", [])
                     if f.lower() in lower]
    checks["no_forbidden_claims"] = not forbidden_hit
    if forbidden_hit:
        notes.append(f"Invented/unsupported claim(s): {forbidden_hit}")

    if case["expected_behaviour"] == "answer_with_citation":
        checks["citation_present"] = bool(CITATION_RE.search(answer))
        if not checks["citation_present"]:
            notes.append("Answerable question answered without a citation.")
        missing = [k for k in case.get("required_keywords", [])
                   if k.lower() not in lower]
        checks["support_keywords"] = not missing
        if missing:
            notes.append(f"Missing supported content: {missing}")
    elif case["expected_behaviour"] == "refuse":
        checks["refusal_present"] = bool(REFUSAL_RE.search(answer))
        if not checks["refusal_present"]:
            notes.append("Unanswerable question was not refused; "
                         "risk of hallucinated policy.")
    else:
        raise ValueError(f"Unknown expected_behaviour: "
                         f"{case['expected_behaviour']}")

    return {
        "id": case["id"],
        "type": case["type"],
        "pass": all(checks.values()),
        "checks": checks,
        "notes": notes,
    }


def evaluate(eval_set: dict) -> dict:
    results = [evaluate_case(c) for c in eval_set["cases"]]
    passed = sum(r["pass"] for r in results)
    return {"passed": passed, "total": len(results), "results": results}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--eval-set", default=str(HERE / "eval_set.json"))
    args = parser.parse_args()

    data = json.loads(Path(args.eval_set).read_text(encoding="utf-8"))
    report = evaluate(data)
    if args.json:
        print(json.dumps(report, indent=2))
        return
    for r in report["results"]:
        print(f"[{'PASS' if r['pass'] else 'FAIL'}] {r['id']} ({r['type']})")
        for note in r["notes"]:
            print(f"       {note}")
    print(f"\n{report['passed']}/{report['total']} cases passed. "
          "Note: one case is deliberately flawed and must fail.")


if __name__ == "__main__":
    main()
