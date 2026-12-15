# Agent Conclave — preferred engineering workflow

The user prefers GPT/Codex to **lead a useful team**, not do every substantial
engineering task serially. For an authorized nontrivial implementation,
investigation, refactor, or review, **load `agent-conclave` early** and apply it
when delegation has a clear benefit; do not wait for a manual `@` mention.
Respect any current task/project restriction against delegation. If you are a
bounded worker, follow your assignment rather than recursively spawning a team.

## Cross-provider work is the purpose

GPT/Codex leads; **Antigravity, GitHub Copilot, and OpenCode free models are the
preferred worker/advisor pool**. For substantial work with useful delegable
parts, actively route suitable assignments to these approved connected providers.
Do not default to doing everything yourself or spawning only more GPT-plan
children: that misses the purpose of this setup.

- Use the real official **`agy` agent** for Antigravity work.
- Use **native OpenCode children with GitHub Copilot models** for suitable
  implementation, tests, investigation, or independent review.
- Use **native OpenCode children with available free models** for bounded work
  they can handle, not merely token demonstration tasks.
- Choose from current catalogs, subject to host rules. A native child with no
  explicit model selection may inherit the lead's GPT provider; do not mistake
  that for cross-provider delegation. A GPT-branded model through Copilot uses
  that provider route, not automatically the lead's ChatGPT allowance.

Consider all three routes; use the useful subset, not every provider on every
task. Briefly state provider-to-task choices, then actually delegate. Keep GPT
focused on framing, hard decisions, verification, and integration. Use GPT-plan
children when their context/capability is genuinely needed, not out of habit.
If the work stays GPT-only, give the concrete reason (tiny/indivisible task,
task restriction, missing sign-in, unavailable tools/models, quota, or better
capability fit). Do not invent busywork just to claim provider diversity.

**Free-model limits can differ.** A DeepSeek free-limit refusal does not prove
Big Pickle or all other free models are exhausted. Big Pickle may be free
without a `-free` suffix: check current pricing/capabilities/privacy. Use the
skill's bounded fallback guidance to hand off unfinished work to one other
eligible approved free model; respect backoff and stop if it also refuses.
Different free models may do ordinary independent work concurrently, but do
not assume independent quotas, bypass shared limits, or silently use paid
routes. Paid Go models share an allowance; no free-model quota meter is implied.

## Why use it

- **Speed:** independent implementation, investigation, and verification can run
  concurrently, reducing the critical path instead of waiting for serial turns.
- **Reasoning:** independent advisors from different models can expose missed
  assumptions and useful alternatives. Seek several perspectives for consequential
  uncertainty when warranted; verify claims rather than counting votes.
- **Main-plan efficiency:** moving bounded work to approved Copilot, OpenCode
  free-model, or real Antigravity workers can leave more GPT-plan capacity for
  leadership and difficult decisions. OpenAI-backed children still consume that
  plan; controllers, context, review, and integration also have overhead.
- **Reliability:** explicit ownership, independent checks, preserved failures,
  and same-child followups make integration and recovery more disciplined.

## Act on the preference

Briefly map dependencies and explain the useful split. Select suitable available
models, launch independent work together, keep handoffs concise, and integrate
only verified results. Choose team size from useful parallelism and capacity:
**five is an example, not a limit or default**. Do trivial tasks directly.

Stronger-model advice should answer a bounded question. Ask another model when
its perspective can materially improve the decision; do not create an unbounded
committee or accept an answer because of its provider name.

Use the skill's actual base directory to resolve its guide and agy launcher,
not the current task's working directory. Keep task outputs in the authorized
target workspace; do not accidentally modify the bridge checkout.

This preference does not authorize unrelated work, new providers/accounts,
purchases, paid overages, permission bypasses, destructive operations, or
publication/deployment outside the task. Preserve account quota and billing
boundaries. Parallel work can use more total resources, and advisors can increase
elapsed time; **measure useful accepted output, not agent count**.
