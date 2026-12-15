# Coordination campaign 1 — frozen acceptance plan

Status: completed and assessed as a bounded rehearsal.
[Measured results and limits](coordination-results.md).

**Team size is adaptive.** Five jobs is one illustrative concurrency test, not
a maximum, minimum, or default for the harness. Future tasks should use a team
size justified by their work graph, available accounts, budget, and useful
parallelism. Do not equate this test's size with an architectural limit.

The initial provider proofs verified plumbing. The user now asks for an
effective OpenCode GPT/Codex lead: autonomous decomposition, adaptive concurrent
workers across available providers, stronger-model advice, independent checks,
and measured tradeoffs. Publication was deferred until this campaign was assessed.

## What “learning” means

Improve the reusable skill and its tested task-allocation/verification workflow.
This does not train model weights or establish that a team always beats a single
agent. Preserve unsuccessful observations and use verified lessons, not slogans.

## First engineering rehearsal

Implement the same small, fully specified telemetry-processing library in two
isolated locations:

1. A single native OpenCode GPT/Codex worker implements all three modules.
2. A five-worker team splits three modules and obtains two independent advisory
   reports. The lead integrates modules and decides what advice to use.

All data and code in the exercise are synthetic. Workers receive the same frozen
specification and visible tests. Acceptance tests remain outside their permitted
input paths. There is no production, electrical-device, live-data, authentication,
or deployment task.

### Team allocation

| Managed job | Route | Task |
| --- | --- | --- |
| Records implementer | Native OpenCode Copilot MAI Code 2 Flash | Input validation and deterministic deduplication |
| Windows implementer | Native OpenCode free DeepSeek V4.1 Flash | UTC event-time buckets and quality-aware statistics |
| Pipeline implementer | Native OpenCode GPT/Codex | Compose the public module contracts |
| Adversarial reviewer | Native OpenCode Copilot Claude Sonnet 5.5 high | Find specification edge cases and propose concrete tests |
| Independent advisor | OpenCode GPT/Codex controller calling real agy Claude Opus 5.5 high | Review the design independently through the actual Antigravity agent |

This is **five lead-managed jobs spanning the available provider routes**, not
five distinct providers. The agy route includes its small OpenCode controller;
do not misrepresent the number of model contexts or people.

For this scenario, launch all five together on separate owned directories. Verify observed native
execution intervals afterward; do not insert sleeps or artificial barriers just
to manufacture a concurrency pass. Distinguish overlapping managed execution
from simultaneous token generation inside providers.

## Preserve the comparison

- Freeze input/spec/test hashes before execution.
- Retain original single-worker and team-module snapshots before lead repairs.
- Run the same independent acceptance checks on both initial snapshots.
- Advisors write reports but return no substantive findings in notifications.
  The lead reads their reports only after the initial team snapshot is frozen
  and scored, so pre/post-advice observations are distinguishable.
- Integrate only verified suggestions and retain before/after results. A repaired
  candidate is not an unassisted first-attempt pass.
- Do not repeat a successful live run to improve its timing or reported outcome.

## Record

Correctness, source/fixture preservation, actual worker/model identities,
observed concurrency overlap, baseline/team wall time, native usage (without
cross-provider cache normalization), blockers/rework, and each accepted/rejected
advice item with its validation. A single paired rehearsal is illustrative,
not a statistical speed or reasoning superiority claim.

## Acceptance and stopping

- Actual five-job launch and reconciled original outcomes; report the real peak
  overlap even if it is less than five.
- Initial baseline and team results assessed against the same frozen contract.
- Final integrated candidate passes that contract without weakening it.
- Concrete advice and ownership/integration lessons incorporated into the skill.
- No unknown active job, unexpected source overwrite, credential handling, or
  publication while results are unresolved.
- If account quota, permission, or runtime ambiguity blocks progress, retain the
  original attempt and report it rather than silently switching providers.

This first campaign does not by itself establish long-duration reliability,
hard budget enforcement, universal quota support, or every model's quality.
