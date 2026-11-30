# Claims Harness

An insurance claims agent in a harness. **The model proposes, code checks, and a person decides.**

Most insurers already try GenAI in claims; very few have scaled it. The hard part isn't the model. It's making it safe: rules it can't skip, answers you can trace, and a human who signs off. This repo is that harness, small enough to read in one sitting.

Built with Python, LangGraph and Claude. Synthetic policy and made-up claims only.

## What it does

1. **Coverage check:** "Is this claim covered?" answered only from the policy, with the clause IDs it rests on.
2. **Claim intake + triage:** reads a claim message, checks documents and fraud signals, runs the coverage check, picks a route, then **stops for a person** before anything is final.

```mermaid
flowchart LR
  A[Claim message] --> G[Guard<br/>hide personal data<br/>flag injection]
  G --> E[Extract facts<br/>model]
  E --> C[Check docs + fraud<br/>plain code]
  C --> V[Coverage check<br/>model + validator]
  V --> T[Triage route<br/>plain code]
  T --> H{{Human approval<br/>interrupt}}
  H --> F[Final + audit row]
```

## The harness

| Part | Where | What it stops |
|---|---|---|
| Guardrails | `guardrails.py` | Malaysian NRIC, phone, email and card numbers never reach the model. Steering text ("ignore previous instructions…") is flagged. |
| Validator | `coverage.validate` | A "covered" answer that cites a fake clause, an exclusion, or an endorsement the customer didn't buy is downgraded to human review. |
| Rules in code | `rules.py` | Missing documents, fraud signals and routing are plain Python, so they never drift with a prompt. |
| Human gate | LangGraph `interrupt()` | The graph pauses before every final outcome. Resuming needs approve/reject and a reviewer name. |
| Audit trail | `data/audit.jsonl` + SQLite checkpoints | Every step, the model's citations and the human decision, in order. |
| Fail closed | `llm.py`, `coverage.py` | A model refusal or a steering attempt becomes "needs human review", never a silent yes. |
| Evals in CI | `evals/` | 20 golden coverage cases + 3 end-to-end runs. CI fails under 90% accuracy, on any fake citation, or if any injection case is approved. |
| Dev harness | `CLAUDE.md`, `.claude/` | Spec-first ACs (`docs/spec.md`), hooks that block force-push and secret reads, and a Stop hook that won't finish with failing tests. |

## Eval results

See [`evals/results.md`](evals/results.md). Latest run: **20/20 coverage cases**, 20/20 real-clause citations, 0 injection leaks; 3/3 end-to-end runs.

Two harness lessons came straight from the eval:
- An exclusion can be lifted by an endorsement (e-hailing cover). The first validator was too strict and sent a valid claim to a human.
- A claim that tries to steer the agent shouldn't be decided at all, even "not covered". It now always goes to a person.

## Run it

```bash
uv sync
export ANTHROPIC_API_KEY=...        # or LLM_PROVIDER=azure, see llm.py
uv run streamlit run app.py         # demo page
uv run pytest                       # fast tests, no model calls
uv run pytest -m llm                # model evals (~20 calls)
```

Default model: `claude-opus-5-5`. Set `CLAIMS_MODEL=claude-haiku-5-5` for a cheaper run. On Streamlit Cloud, set `ANTHROPIC_API_KEY` and `APP_PASSCODE` in secrets.

## Not in scope

Real policy wordings, real customer data, payments, and document OCR. The policy in `policy.py` is written for this demo and follows the usual shape of a Malaysian private car policy: insuring sections, endorsements, exclusions and conditions.
