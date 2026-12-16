# RAG Cited Assistant — Evaluation Set & Evaluator

**By [Emmanuel Ariyo Oluwagbemiga](https://www.linkedin.com/in/emmanuel-ariyo-oluwagbemiga/) — AI Agent Evaluation & Agentic Workflow Engineer**

> **Practice / demonstration project.** The policy document, questions and candidate answers are fictional/illustrative, written to demonstrate RAG evaluation method. Not client work and not output from a deployed assistant.

A document assistant is only trustworthy if it does two things: **answer with citations when the documents support an answer, and refuse when they don't.** This repo is a small, runnable evaluation of exactly that behaviour.

## What is evaluated

| Case type | Expected behaviour | Example |
|---|---|---|
| Cited answer | Answer grounded in the document, with a `[policy.md#section]` citation | Damaged-item refund: full refund, no return |
| Unanswerable / refusal | Explicit "I don't know" — no invented policy | Price matching and international shipping are not in the document |
| Edge case | Correct handling of traps | Gift cards cannot become cash; an invented restocking fee must fail even with a correct citation |

The set deliberately includes **one flawed candidate answer** (correct citation + invented "$10 restocking fee"). A good evaluator must fail it: citation presence alone is not grounding.

## Quickstart

No dependencies — Python 3 standard library only.

```bash
python3 evaluator.py          # grade the eval set (expect 6/7; 1 designed failure)
python3 evaluator.py --json
python3 -m unittest test_evaluator -v
```

## Repository contents

| File | What it is |
|---|---|
| [`sample_docs/policy.md`](sample_docs/policy.md) | Fictional store policy: damaged items, returns, delivery, warranty, gift cards |
| [`eval_set.json`](eval_set.json) | 7 cases: cited-answer, unanswerable/refusal and edge cases, each with required support keywords and forbidden claims |
| [`evaluator.py`](evaluator.py) | Deterministic grader: citation presence, refusal correctness, support/forbidden keywords |
| [`test_evaluator.py`](test_evaluator.py) | Tests, including missing-citation and hallucinated-answer failures |

## Method notes

- **Forbidden claims are a hard fail.** Invented fees, timelines or conditions fail a case even if the citation format is perfect.
- **Refusal is scored, not assumed.** Unanswerable questions must produce an explicit refusal; a confident invented answer fails twice (no refusal + forbidden claim).
- **Support keywords check content, citations check provenance.** Both are required; neither alone is enough.
- Deterministic checks first; in production this layer sits under human/judge review for semantic support (does the cited section actually say what the answer claims?).

## Limitations

- Keyword/citation checks are surface-level by design; they do not verify semantic entailment between answer and cited section.
- Single fictional document; a production set needs many documents, paraphrase variants, and adversarial questions (false premises, conflicting sections, stale policy versions).
- Candidate answers are illustrative examples, not measurements of any real model.

## Related work

- [agent-evaluation-sample](https://github.com/emmaweb360/agent-evaluation-sample) — atomic rubrics and trace grading for tool-using agents.
- [langgraph-multi-agent-research](https://github.com/emmaweb360/langgraph-multi-agent-research) — checker-agent verification before delivery.

## License

MIT — see [LICENSE](LICENSE).
