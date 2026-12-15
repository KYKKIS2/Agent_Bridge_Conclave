---
name: Agent Conclave
description: Preferred team workflow for authorized nontrivial engineering. Delegate parallel work across OpenCode providers and real agy, seek independent stronger-model advice, preserve main GPT capacity where useful, and verify integration. No fixed team size or second orchestrator.
---

# Agent Conclave

OpenCode is the manager. The current lead stays in this OpenCode session.
Use native subagents for connected provider models; use the unmodified `agy`
agent for Antigravity subscription work. Do not launch a standalone Codex CLI,
replace the agent runtime with raw inference, or add another orchestrator.

## Why actively use this skill

Independent work can finish sooner in parallel; different models can challenge
assumptions the lead missed; approved non-OpenAI workers can take bounded work
off the main GPT plan. Keep GPT focused on task framing, hard decisions, and
verification instead of repeating every worker's implementation.

These are opportunities, not guarantees: OpenAI children still use GPT allowance,
controllers/context/review have overhead, and extra advisors can lengthen the
round. Use several independent perspectives when the decision warrants them,
not an unbounded committee. Measure accepted output, latency, and native usage.
For routine authorized engineering, prefer applying this workflow when it helps;
do trivial work directly and respect task-specific restrictions.

## 1. Establish the task boundary

- Confirm the objective, success checks, allowed providers, and allowed changes.
  An explicit request to use this skill for a defined task authorizes scoped
  delegation, not unrelated work or unlimited spending.
- Read applicable repository instructions and preserve pre-existing dirty work.
- If the user is only discussing architecture or asking for status, stay in
  discussion mode. Do not start workers or implement proposed changes.
- Within an approved autonomous task, make routine implementation decisions
  without repeated approval requests. Ask only for a material ambiguity, missing
  account access, increased spending/scope, or an irreversible action not approved.
- No publication, deployment, account changes, purchases, or destructive cleanup
  unless separately included in the user's scope.

## 2. Discover actual capabilities

- Use the host's model-discovery tools and connected-provider metadata. Select
  exact catalog IDs; do not guess model names or copy old IDs blindly.
- Respect explicit model/variant choices. If the user names only a provider,
  choose a suitable available model within that authorized provider and state
  the selection. Do not silently switch to a different paid provider.
- For native OpenCode workers, use `subagent` with a supported agent such as
  `general` or `explore` and the selected `provider/model` reference. This gives
  real OpenCode child sessions, not separate CLI emulation.
- Discover Antigravity models using the official local `agy models` command.
  `agy` is not the legacy `gemini` CLI. A Gemini API key is a different quota and
  billing route, not a way to inherit Antigravity entitlements.
- If a connection is missing, ask for normal OpenCode `/connect` or native agy
  sign-in. Never extract, copy, print, or commit cached credentials.

## 3. Decompose and isolate

- Split work into independently checkable tasks with explicit input, output,
  permitted paths, forbidden actions, and verification criteria. Use
  [the task brief](references/task-brief.md).
- Build a short dependency graph and identify the critical path before launching.
  Choose team size from useful independent work, risk, account capacity, and
  budget. **Five is an example, not a cap, minimum, or default.** Do simple work
  directly when delegation overhead is greater than its benefit.
- Launch independent tasks together; do not make a dependent implementation
  pretend its unavailable dependencies work. Define public interfaces first,
  permit honest isolated checks, and verify composition at integration.
- Reassess concurrency when a bottleneck, quota, ownership conflict, or missing
  dependency appears. Do not fan out just to keep every model busy. Workers do
  not delegate further unless the user and host permissions explicitly allow it.
- Distinct child sessions do **not** isolate files. Use separate worktrees where
  available, explicit non-overlapping ownership, or a single canonical writer.
  Otherwise have workers return proposed patches for the lead to integrate.
- Keep prompts, session IDs, transcripts, and detailed receipts in private local
  storage outside publication. Never give workers secrets or unrelated files as
  task context. Project instructions may still apply through the host.

## 4. Launch and observe using existing tools

### Native OpenCode worker

Use the native `subagent` tool, supply the complete bounded brief, and record its
returned session ID. Workers start with fresh context; they do not automatically
know the lead's discoveries. Project/global instructions can still be large;
concise briefs do not guarantee low token/cache usage. Measure native records.

Continue the **same child** using its `sessionID` when steering or requesting
follow-up work. Preserve its model selection. Use completion notifications and
supported waits instead of model-driven polling, sleeps, or duplicate launches.
Keep working on non-overlapping tasks while workers run.

The host's tool permissions still apply. Do not evade a denied delegation by
starting the same work through shell commands or another protocol.

### Actual Antigravity agent

Read [the native agy invocation guide](../../../docs/agy-worker.md).
The repository's `tools/agy_worker.py` sends one user message on stdin to the
unmodified official CLI using its supported headless interface. It does not
replay OAuth tokens, override the agent system prompt, or emulate its tools.
When loaded globally in another project, resolve the launcher from this skill's
actual base directory (three parents up, then `tools/agy_worker.py`) and invoke
that absolute path. Do not assume the task workspace contains the bridge tools.

Use an exact model from `agy models`, a dedicated workspace, a prompt file, and a
new private output directory. Default invocation is native plan mode; add
`--allow-workspace-edits` only when the task authorizes those edits.
This limited launcher denies agent shell/web/MCP calls even in edit mode; do not
promise arbitrary test-command execution through it. Its rules are native agent
permissions, **not an OS sandbox**.

Resume with the exact native `conversation_id` and a new output directory.
Never use an implicit “most recent conversation” in a multi-worker environment.
Do not install provider proxies or modify/bypass Antigravity's runtime.

## 5. Track work and usage honestly

Maintain a small private task ledger: role, provider/model, workspace ownership,
session identity, running/blocked/completed/failed/unknown state, verified output,
and any observed usage. This is bookkeeping, not a new daemon or scheduler.

Keep these distinct:

- Per-session/task native token counters, including their provider-specific
  cache semantics. Missing data stays unknown.
- Context-window occupancy, which is not an account's remaining allowance.
- Account quota and reset times, with observation time and scope. Several
  models/workers may share one quota pool.
- Reported or estimated cost. API-equivalent prices are not subscription bills.

OpenCode session metadata and messages expose model, outcome, and token records.
Use supported APIs only when the host tools do not expose the required detail.
For Antigravity, `agy usage --json` is a separate native quota command; its JSON
envelope can contain a text report. Do not fabricate normalized quota fields.
Never sum repeated cumulative snapshots as independent consumption.

Free models can have quotas and changing availability. No automatic account
rotation, quota evasion, billing upgrade, or unapproved paid fallback.
This skill's instructions are not a mechanically enforced spending limit.

Measure time to an **independently accepted deliverable**, not just the fastest
worker. Keep implementation, advice, integration, checking, and repair intervals
distinct. A parallel implementation can finish earlier while mandatory advice
lengthens the full round. One timed task does not establish a general speedup.

## 6. Handle uncertainty without replay

- A catalog entry or connected account is not proof of successful execution.
- A process exit or worker's “done” message is not proof of task correctness.
  In particular, agy can soft-deny a tool while returning exit 0.
- On a timeout, lost response, permission request, or ambiguous outcome, preserve
  the original run and reconcile its recorded identity and actual artifacts.
  Do not blindly retry a task that might already have edited files.
- After a tool/server restart, inspect retained results and original processes
  before resuming. Do not recreate completed workers or repeat accepted tests.
- Cancel only the exact owned job using a supported host operation. If process
  cancellation or cleanup is uncertain, report it rather than claiming success.

## 7. Verify, integrate, and report

- Inspect actual files, native tool outcomes, and relevant tests independently.
  Verify provider/model metadata when proving a new route. Do not trust model
  self-identification as runtime evidence.
- Integrate only reviewed, scoped changes. Resolve overlaps deliberately; never
  reset or overwrite unrelated work. Do not weaken tests to turn a failure green.
- Use a separate reviewer when it materially helps, within the approved budget.
  Review advice is evidence to check, not authority to expand the objective.
- Give a stronger advisor a specific unresolved decision, code boundary, or
  failing example and request concrete risks/tests, not an unrestricted essay.
  Usually start with one bounded review; request another independent view when
  risk or genuine disagreement justifies it.
- Turn advice into executable checks. Distinguish an advisor's factual error,
  a contract ambiguity, an already-covered case, a reproduced defect, and an
  optional improvement. Never accept by model prestige or majority vote.
- Preserve the original code and failed checks. Send only the reproduced repair
  to the original child, verify its narrow diff, and run independent regression
  checks on the successor. Do not relabel post-advice repairs as first-pass wins.
- Finish with the outcome, changes, meaningful verification, remaining limits,
  and any action needed from the user. Distinguish preparation, a bounded
  representative-model proof, and full product acceptance.
- Before an authorized commit/push, inspect the complete staged diff, preserve
  third-party licenses/provenance, and exclude all credentials, private state,
  raw transcripts, and local account configuration.

## Tested operating lessons

Read [the coordination playbook](references/coordination-playbook.md) for the
decision loop, optional offline ownership/evidence checks, and recovery states.
The [first measured campaign](../../../docs/testing/coordination-results.md)
demonstrated real overlapping jobs, a same-child repair prompted by advice, and
rejection of incorrect advice. It is not long-duration or arbitrary-scale
certification. “Learning” here means updating tested workflow instructions, not
retraining model weights or changing host permissions.
