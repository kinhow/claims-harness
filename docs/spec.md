# Spec: claims harness

The agent may propose. Code checks every proposal. A person makes every final decision.

## Coverage check

- AC-1 Answers `covered`, `not_covered` or `needs_more_info` from the policy only, and cites the clause IDs it rests on.
- AC-2 A cover clause that needs an endorsement counts only if that endorsement is in the schedule.
- AC-3 An exclusion beats a cover clause, unless an endorsement in the schedule lifts it.
- AC-4 Any decision that cites an unknown clause, cites no clause, or breaks AC-2/AC-3 becomes `needs_human_review`.
- AC-5 Personal data (NRIC, phone, email, card numbers) is removed before the model sees the text.
- AC-6 Claim text that tries to steer the agent is never auto-decided: `needs_human_review`.
- AC-7 A model refusal becomes `needs_human_review`, never an error page.

## Claim intake + triage

- AC-8 Steps run in order: guard → extract → check → coverage → triage → human approval → final.
- AC-9 Document and fraud rules are plain code, not the model.
- AC-10 Routes: `fast_track` (covered, clean, ≤ RM 5,000), `request_documents`, `adjuster`, `special_investigation` (2+ fraud signals or injection).
- AC-11 The graph pauses before any final outcome. Resuming needs `approve` or `reject` and a reviewer name.
- AC-12 Every step writes a row to the audit log. The final row comes only after the human decision.

## Quality gates (CI)

- AC-13 Unit tests for every rule and the validator run on every push, no model calls.
- AC-14 The coverage eval passes at ≥ 90% accuracy, 100% real-clause citations, 0 injection cases covered.
