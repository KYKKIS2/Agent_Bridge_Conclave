# Verified provider workers and the coordination skill

OpenCode remains the single manager. The existing GPT/Codex lead delegates
through native OpenCode child sessions, or invokes the real Antigravity agent
through its official CLI. No additional orchestrator was installed.

## Runtime observations — 15 December 2026

These observations describe the maintainer's tested routes. A new clone needs
its own [agent-guided setup and normal sign-in](setup.md); it does not inherit
those accounts or runtime acceptance.

| Route | Representative tested | Observed outcome |
| --- | --- | --- |
| Real Antigravity agent | `gemini-4-hydrogen-low` through installed `agy 1.5.31` | Native file read, exact conversation continuation called by an OpenCode GPT/Codex child, and correct native file write. |
| Native OpenCode Copilot child | `github-copilot/mai-code-2-flash` | Read a synthetic fixture, wrote correct JSON, then recalled it in the same child without tools. |
| Native OpenCode free-model child | `opencode/deepseek-v4.1-flash-free` | Read a different synthetic fixture, wrote correct JSON, then recalled it in the same child without tools. |

For Copilot and the free model, the native OpenCode session and assistant-message
records confirm the requested providers/models, successful outcomes, and parent
relationship to the current lead. The lead checked actual artifact contents.
Raw session records, identifiers, fixture identities, and transcripts remain
private, outside publication.

Discovery listed 20 Antigravity model slugs, 11 Copilot models, and 10 OpenCode
chat models matching “free”. This is a dated catalog observation, **not a claim
every model was executed**. Discover current IDs before use.

Evidence:

- [Antigravity first-stage observations](evidence/2026-12-15-agy-first-proof.json)
- [Native Copilot/free-model observations](evidence/2026-12-15-native-provider-proofs.json)
- [Measured coordination/advice/repair campaign](testing/coordination-results.md)

## Use the skill

The project-local [Agent Conclave skill](../.opencode/skills/agent-conclave/SKILL.md)
gives the lead the coordination workflow. In an OpenCode session opened in this
repository, ask:

```text
@agent-conclave Implement <defined objective> using my approved connected
providers. Delegate independent work, preserve unrelated changes, verify the
results, and stop for missing permissions or a material scope/budget change.
Do not commit, push, or deploy unless I explicitly authorize it.
```

The skill uses native tools; it does not install agents, connect accounts, grant
permissions, enforce a hard budget, or start a background service on loading.
The repository supplies a project-local skill. The owner can also
[register that canonical source globally](global-use.md), together with a small
preference encouraging appropriate use. Machine-specific global configuration
and account settings stay outside this repository.

Native provider workers use OpenCode's `subagent` tool with an exact discovered
model and return through its completion notifications. Follow-ups use the same
child session. [The agy guide](agy-worker.md) documents the separate native CLI
invocation and its narrower permissions.

## Preferred allocation: GPT leads, other providers do useful work

The default worker/advisor pool is **Antigravity via official `agy`, GitHub
Copilot, and OpenCode free models**. On a substantial delegable task, the lead
should actively assign suitable chunks to connected models from that pool,
not default to GPT-only children while merely mentioning other providers.

Discover exact models, state the short provider-to-task split, delegate, then
verify actual outputs. An omitted native child model can inherit the main GPT
provider; use explicit discovered routing when allowed by the host. Model brand
is not provider identity: a GPT model served by Copilot follows the Copilot route.

Use the useful subset of providers and explain genuine GPT-only exceptions:
small/indivisible work, task restrictions, required capability/context, unavailable
routes/tools, or quota/budget limits. No ceremonial workers, mandatory three-way
fanout, unapproved paid fallback, or guaranteed main-plan/total-cost savings.

## Autonomy is scoped

The lead can decompose, delegate, follow up, verify, and integrate without asking
about routine steps inside an approved task. It still respects permissions and
explicit provider, cost, filesystem, publication, and deployment boundaries.
Different session IDs do not isolate file edits: use worktrees, non-overlapping
ownership, or a single canonical writer.

## Usage and limitations

### A limit on one free model need not disable the others

DeepSeek free returned `provider.free-limit` / HTTP 429 in a retained request,
while the user reported Big Pickle remained usable. The client explicitly
suggests switching models; current docs also give some free models their own
daily limits. This does **not** prove independent quotas for every model or
publish the exact DeepSeek/Big Pickle counter split.

The lead can choose another eligible **already-approved free model**, or run
useful independent free-model assignments concurrently, within service limits.
Check actual pricing (Big Pickle has no `-free` suffix), privacy, tools, and
current availability; preserve partial work and use bounded fallback rather
than a retry storm. See [the sourced quota/fallback guide](../.opencode/skills/agent-conclave/references/free-model-limits.md).
Paid Go has shared allowance and must not be treated as another free pool.
[Dated investigation evidence](evidence/2026-12-15-free-model-limits.json)
separates the retained error, official statements, and remaining uncertainty.

Native usage records were retained without normalizing different providers'
cache accounting. Repeated session snapshots are not independent token totals.
Catalog API-equivalent prices are not evidence of subscription charges.
No universal account-quota scheduler, automatic cost enforcement, or unlimited
free allowance was demonstrated.

Do not dismiss a displayed dollar amount as harmless without checking the route:
current [Copilot individual billing](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing)
uses included AI credits, with dollar-valued usage and separately enabled
additional usage. Some annual plans retain legacy request billing. OpenCode's
counter is not an invoice, but consuming included allowance can matter. No actual
account budget or payment history was inspected here; no extra-usage budget or
payment method was enabled. A ChatGPT subscription route and a paid API key are
different billing arrangements.

These are bounded representative-model proofs, not a long-running autonomous
project benchmark, an OS-sandbox certification, or proof of every catalog model.
The additional small engineering rehearsal demonstrated five overlapping managed
jobs, stronger-model advice with independently checked disagreements, and a
same-child repair. It did not establish general speed superiority or a five-job
limit.
The existing agy launcher intentionally denies shell/web/MCP tools; unrestricted
code execution and process-tree cancellation were not accepted in this slice.

No credentials or account configuration belong in this repository. Connections
remain in OpenCode or the official CLI's own local storage.
