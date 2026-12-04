"""Block 3.3 — 5-bucket MECE failure breakdown of the dev-baseline run.

Every FAILED trial (final attempt status 'fail' or 'error') gets exactly ONE bucket: the first rule that fires.

  5a Harness / Infra Error        status == 'error' OR termination_reason in {'infra_error', 'max_turns'}
  4 Simulator / Ambiguity Breakdown   audit.sim_drift_evidence(...) fires OR audit.has_uncertainty(...)
  2 Tool Schema / Arg Error       a WRITE tool call returned "Error: ..." and no LATER call to the same tool name
                                  succeeded (the agent never recovered)
  1 Policy / Reasoning Violation  replaying the successful write calls in order on a fresh env, at least one
                                  violates policy_rules.check_action (evaluated on the DB *before* that call)
  5b Harness / Infra Error        some TOOL message contains "[truncated by harness]" AND the trajectory has no
                                  successful write call (the agent never saw the data it needed)
  3 Context / State Tracking Loss  the agent performed FEWER successful write calls than the golden answer has,
                                  or wrote to an order that no golden action touches
  Other                           none of the above (should stay < 15 %)

Evaluation order: 5a -> 4 -> 2 -> 1 -> 5b -> 3 -> Other (MECE by construction).
"""
from __future__ import annotations

from collections import Counter

from benchmarks.tau2_bench_lite import RetailEnv, WRITE_TOOLS, load_fresh_db

from . import audit
from .common import FAILURE_BUCKETS, OTHER_BUCKET, tool_calls_with_results
from .ofat import final_attempts
from .policy_rules import check_action

TRUNC = "[truncated by harness]"


def classify_failure(rec: dict, task: dict, rules: dict, fresh_db: dict | None = None) -> tuple[str, str]:
    """Return (bucket, evidence) for ONE failed final attempt."""
    fresh_db = fresh_db or load_fresh_db()
    calls = tool_calls_with_results(rec)
    good_writes = audit.successful_write_calls(rec)
    if rec.get("status") == "error" or rec.get("termination_reason") in {"infra_error", "max_turns"}:
        return "Harness / Infra Error", f"status={rec.get('status')}, termination={rec.get('termination_reason')}"
    sim_ev = audit.sim_drift_evidence(rec, task, fresh_db, rules)
    if sim_ev:
        return "Simulator / Ambiguity Breakdown", sim_ev
    if audit.has_uncertainty(rec, rules):
        return "Simulator / Ambiguity Breakdown", "user uncertainty marker in conversation"
    for i, (tc, res) in enumerate(calls):
        name = tc.get("name")
        if name in WRITE_TOOLS and res.startswith("Error:"):
            recovered = any(
                calls[j][0].get("name") == name and not calls[j][1].startswith("Error:")
                for j in range(i + 1, len(calls))
            )
            if not recovered:
                return "Tool Schema / Arg Error", f"unrecovered {name}: {res[:120]}"
    env = RetailEnv()
    for tc in good_writes:
        name, args = tc["name"], tc.get("arguments", {})
        violations = check_action(env.db, name, args)
        if violations:
            return "Policy / Reasoning Violation", f"{name} violates {','.join(violations)}"
        env.call(name, args)
    if any(m.get("role") == "tool" and TRUNC in m.get("content", "") for m in rec.get("messages", [])) and not good_writes:
        return "Harness / Infra Error", "tool output truncated by harness with no successful write"
    golden_actions = task.get("golden_actions", [])
    golden_orders = {a.get("arguments", {}).get("order_id") for a in golden_actions if a.get("name") in WRITE_TOOLS}
    agent_orders = {tc.get("arguments", {}).get("order_id") for tc in good_writes}
    if len(good_writes) < len(golden_actions) or not agent_orders.issubset(golden_orders):
        return "Context / State Tracking Loss", (
            f"writes={len(good_writes)} vs golden={len(golden_actions)}; "
            f"orders={sorted(x for x in agent_orders if x)} vs golden={sorted(x for x in golden_orders if x)}"
        )
    return OTHER_BUCKET, "unclassified failure"


def failure_breakdown(records: list[dict], tasks: dict, rules: dict) -> list[dict]:
    """One row per failed trial, sorted by (task_id, trial): task_id, trial, attempt, status, bucket, evidence."""
    fresh = load_fresh_db()
    rows = []
    for (tid, trial), r in sorted(final_attempts(records).items()):
        if r["status"] == "pass":
            continue
        bucket, ev = classify_failure(r, tasks[tid], rules, fresh)
        rows.append({"task_id": tid, "trial": trial, "attempt": r["attempt"], "status": r["status"],
                     "bucket": bucket, "evidence": ev})
    return rows


def prioritise(rows: list[dict], leverage: dict[str, float]) -> list[dict]:
    """Frequency x Fix-Leverage matrix. One row per bucket in FAILURE_BUCKETS + [OTHER_BUCKET] with keys
    bucket, count, share (= count / total failures, round 4), leverage, priority_score (= share * leverage,
    round 4), rank (1 = highest score; ties broken by higher count, then bucket name). Sorted by rank."""
    counts = Counter(r["bucket"] for r in rows)
    total = len(rows)
    out = []
    for b in list(FAILURE_BUCKETS) + [OTHER_BUCKET]:
        cnt = counts[b]
        share = round(cnt / total, 4) if total else 0.0
        lev = leverage[b]
        ps = round(share * lev, 4)
        out.append({"bucket": b, "count": cnt, "share": share, "leverage": lev, "priority_score": ps})
    out.sort(key=lambda r: (-r["priority_score"], -r["count"], r["bucket"]))
    for rank, r in enumerate(out, start=1):
        r["rank"] = rank
    return out
