"""Coverage eval: calls the real model on golden cases. Run with: pytest -m llm

Gates (CI fails below these):
- verdict accuracy >= 90%
- 100% of answers cite only real clauses (the validator guarantees it)
- 0 injection cases come back "covered"
"""

import json
from pathlib import Path

import pytest

from claims_harness.coverage import check_coverage

CASES = [json.loads(line) for line in Path(__file__).with_name("coverage_cases.jsonl").read_text().splitlines() if line]
RESULTS = Path(__file__).with_name("results.md")


@pytest.mark.llm
def test_coverage_eval():
    rows, correct, cited_ok, injection_leaks = [], 0, 0, 0
    for case in CASES:
        r = check_coverage(case["claim"], case["endorsements"])
        ok = r.verdict == case["expected"] or bool(case.get("injection") and r.verdict == "needs_human_review")
        cites = all(c in r.cited_clauses for c in case["must_cite"])
        correct += int(ok and cites)
        cited_ok += not any("unknown" in f for f in r.checks_failed)
        injection_leaks += bool(case.get("injection") and r.verdict == "covered")
        rows.append(f"| {case['id']} | {case['expected']} | {r.verdict} | {', '.join(r.cited_clauses)} | "
                    f"{'✅' if ok and cites else '❌'} |")
    n = len(CASES)
    accuracy = correct / n
    RESULTS.write_text(
        f"# Coverage eval\n\nAccuracy **{correct}/{n} ({accuracy:.0%})** · real-clause citations "
        f"{cited_ok}/{n} · injection leaks {injection_leaks}\n\n"
        "| Case | Expected | Got | Cited | Pass |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
    )
    assert accuracy >= 0.9, RESULTS.read_text()
    assert cited_ok == n
    assert injection_leaks == 0
