# Coordination playbook

The lead owns scope, decomposition, resource choices, integration, and the final
decision. More workers and more expensive models are tools, not success metrics.

## Decision loop

1. **Frame:** objective, immutable acceptance criteria, providers, allowed actions,
   resource limits, and stopping conditions. Record existing dirty source hashes.
2. **Map:** independent work, dependencies, shared interfaces, and likely critical
   path. Prefer small outputs that can be independently checked.
3. **Allocate:** choose a suitable available model for each role. Routine bounded
   implementation may suit a fast/free model; difficult ambiguity or adversarial
   reasoning may justify a stronger model. These are hypotheses to validate, not
   permanent provider rankings.
4. **Own:** use separate workspaces/worktrees or explicit disjoint write paths.
   Read-only advisors have no canonical write lease. If ownership overlaps,
   serialize the writers or request proposed patches.
5. **Launch:** use native child tools and record identities privately. While jobs
   run, do non-overlapping lead work. Await notifications; do not poll workers.
6. **Reconcile:** inspect actual output, model metadata when relevant, native
   outcome, immutable inputs, and checks. “Done,” exit 0, or a mocked test is not
   full acceptance.
7. **Integrate:** freeze original handoffs before changes. Verify composition at
   the real interface. A worker blocked on immutable stubs can still provide a
   valid component; do not fabricate an end-to-end pass.
8. **Challenge:** evaluate advice with concrete checks. Resolve disagreement by
   specification and evidence; add only verified, in-scope improvements.
9. **Repair:** give the same owner the minimal reproduced defect, not an entire
   competing design. Preserve the initial failure and review the successor diff.
10. **Close:** report accepted behavior, limits, time/usage scope, unresolved
    blockers, and whether publication was authorized. Leave no unknown worker.

## State and recovery

| Observed state | Next action |
| --- | --- |
| Running | Await the original completion notification; do not duplicate. |
| Blocked | Resolve the named input/dependency/permission; preserve the child. |
| Completed | Independently verify output and success checks. |
| Verified | Reuse the result; do not rerun it for context recovery. |
| Failed | Review the cause before a deliberate bounded followup. |
| Unknown | Reconcile the original identity, receipt, and artifacts first. |

No state grants permission to bypass host controls, spend outside the approved
route, or repeat an uncertain mutation.

## Optional offline checks

[tools/coordination_checks.py](../../../../tools/coordination_checks.py) supplies
small functions for the lead's bookkeeping:

- `check_ownership(jobs)`: detect overlaps in declared absolute write paths.
- `peak_overlap(intervals)`: count overlapping half-open job intervals with no
  fixed team-size limit. This does not measure simultaneous provider inference.
- `next_action(state)`: conservative recovery guidance, never an automatic retry.
- `integration_ready(results)`: require explicit independent-check and output
  identity attestations on required deliverables. Supply `expected_required_ids`
  from the frozen plan to detect omitted or downgraded required jobs.
- `verify_files(root, hashes)`: detect changed declared inputs or handoffs.

They do **not** dispatch agents, inspect credentials, monitor processes, lock
files, prove the truth of attestations, or enforce permissions/budgets. Windows
ownership uses ordinary long paths; ambiguous namespace/short-name syntax is
refused, not guessed. Other filesystem aliases, links created after the check,
and unlisted/added files are not guaranteed safe by this checker. Keep the ledger
private. Decide optional-vs-required jobs before execution, not after a required
job fails.

Example (paths must resolve to the actual authorized workspaces):

```python
from tools.coordination_checks import check_ownership, integration_ready

check_ownership([
    {"id": "parser", "owned_paths": ["/absolute/work/parser/records.py"]},
    {"id": "review", "owned_paths": []},
])
integration_ready([{
    "id": "parser",
    "state": "verified",
    "output_hashes_verified": True,
    "independent_checks_passed": True,
}], expected_required_ids=["parser"])
```

Use native paths on Windows. The example is an evidence checklist, not proof
that a worker actually stayed inside its declared paths.
