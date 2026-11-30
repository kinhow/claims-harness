"""Demo page. Run: uv run streamlit run app.py"""

import os
import uuid

import streamlit as st
from langgraph.types import Command

from claims_harness.claims import build_graph, read_audit
from claims_harness.coverage import check_coverage
from claims_harness.policy import CLAUSES, ENDORSEMENTS
from claims_harness.samples import SAMPLE_CLAIMS, SAMPLE_SCHEDULE

MAX_RUNS_PER_SESSION = 15

st.set_page_config(page_title="Claims Harness", page_icon="🛡️", layout="wide")


def secret(name: str) -> str | None:
    try:
        return st.secrets[name]
    except (KeyError, FileNotFoundError):
        return os.getenv(name)


if key := secret("ANTHROPIC_API_KEY"):
    os.environ["ANTHROPIC_API_KEY"] = key

passcode = secret("APP_PASSCODE")
if passcode and st.session_state.get("unlocked") is not True:
    st.title("Claims Harness")
    if st.text_input("Passcode", type="password") == passcode:
        st.session_state.unlocked = True
        st.rerun()
    st.stop()

st.session_state.setdefault("runs", 0)


def spend_run() -> bool:
    if st.session_state.runs >= MAX_RUNS_PER_SESSION:
        st.error("Demo limit reached for this session.")
        return False
    st.session_state.runs += 1
    return True


@st.cache_resource
def graph():
    return build_graph()


st.title("Claims Harness")
st.caption("An insurance claims agent in a harness: it proposes, code checks, and a person decides. "
           "Synthetic policy and made-up claims only.")

tab_cov, tab_claim, tab_policy = st.tabs(["1 · Coverage check", "2 · Claim intake + triage", "Policy"])

with tab_cov:
    st.subheader("Is this claim covered?")
    endorsements = st.multiselect("Endorsements in the schedule", list(ENDORSEMENTS),
                                  format_func=lambda e: f"{e} · {ENDORSEMENTS[e]}")
    text = st.text_area("Claim", "A stone cracked my windscreen on the highway. I want it replaced.", height=120)
    if st.button("Check coverage", type="primary") and spend_run():
        with st.spinner("Checking against the policy..."):
            r = check_coverage(text, endorsements)
        colour = {"covered": "green", "not_covered": "red"}.get(r.verdict, "orange")
        st.markdown(f"### :{colour}[{r.verdict.replace('_', ' ')}]")
        st.write(r.reason)
        st.write("**Cited clauses:**", ", ".join(r.cited_clauses) or "none")
        if r.missing_info:
            st.write("**Needs:**", "; ".join(r.missing_info))
        if r.checks_failed:
            st.warning("Harness checks failed, sent to a person: " + "; ".join(r.checks_failed))
        if r.pii_redacted:
            st.info("Personal data hidden before the model saw it: " + ", ".join(r.pii_redacted))

with tab_claim:
    st.subheader("Claim intake: the agent stops for a human before anything is final")
    st.caption(f"Schedule: policy start {SAMPLE_SCHEDULE['policy_start']}, sum insured RM "
               f"{SAMPLE_SCHEDULE['sum_insured_rm']:,}, endorsements {', '.join(SAMPLE_SCHEDULE['endorsements'])}")
    sample = st.selectbox("Sample claim", list(SAMPLE_CLAIMS))
    claim_text = st.text_area("Claim message", SAMPLE_CLAIMS[sample], height=120, key=f"claim-{sample}")
    if st.button("Run intake", type="primary") and spend_run():
        claim_id = f"CLM-{uuid.uuid4().hex[:6].upper()}"
        st.session_state.claim = {"id": claim_id, "config": {"configurable": {"thread_id": claim_id}}}
        with st.spinner("Guard → extract → check → coverage → triage..."):
            graph().invoke({"claim_id": claim_id, "claim_text": claim_text, "schedule": SAMPLE_SCHEDULE},
                           st.session_state.claim["config"])

    if claim := st.session_state.get("claim"):
        state = graph().get_state(claim["config"])
        v = state.values
        st.markdown(f"#### {claim['id']} → route: **{v.get('route', '…')}**")
        c1, c2, c3 = st.columns(3)
        c1.metric("Coverage", v["coverage"]["verdict"].replace("_", " ") if "coverage" in v else "…")
        c2.metric("Fraud signals", len(v.get("flags", [])))
        c3.metric("Missing documents", len(v.get("missing", [])))
        for f in v.get("flags", []):
            st.warning(f)
        for m in v.get("missing", []):
            st.info(f"Missing: {m}")
        if "coverage" in v:
            st.write(v["coverage"]["reason"], f"(cites {', '.join(v['coverage']['cited_clauses'])})")

        if state.next == ("human_approval",):
            st.markdown("##### Your decision")
            reviewer = st.text_input("Reviewer name", "Demo reviewer")
            a, b = st.columns(2)
            for col, action in [(a, "approve"), (b, "reject")]:
                if col.button(action.title(), key=action, width='stretch'):
                    graph().invoke(Command(resume={"action": action, "reviewer": reviewer}), claim["config"])
                    st.rerun()
        elif "decision" in v:
            st.success(f"Final: {v['decision']['outcome']} (by {v['decision']['reviewer']})")

        with st.expander("Audit trail", expanded=True):
            st.dataframe(read_audit(claim["id"]), width='stretch')

with tab_policy:
    st.subheader("Demo private car policy (synthetic)")
    for c in CLAUSES:
        st.markdown(f"**[{c.id}] {c.title}** · _{c.kind}_  \n{c.text}")
