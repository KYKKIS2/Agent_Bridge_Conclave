# Existing projects and reuse assessment

Reviewed: 15 December 2026.

> **Historical initial comparison.** The user rejected the extra-orchestrator
> recommendation below and corrected the Google CLI to **Antigravity `agy`**.
> [The corrected OpenCode-first assessment](2026-12-15-opencode-native.md)
> is the current direction. The project/license comparisons remain useful
> reference material; they are not a decision to install those applications.

## The actual requirement

Codex is the lead AI **inside the existing OpenCode session**, not necessarily
the standalone Codex CLI. It should delegate to real CLI agents with their own
tools, conversations, and normal account authentication:

- Gemini CLI with the owner's existing Gemini Pro access.
- GitHub Copilot CLI with the owner's existing plan.
- OpenCode sessions using its free models or the owner's ChatGPT connection.
- Additional providers later, without changing who leads the work.

Codex needs to start workers, send tasks, observe progress, collect results,
steer/cancel work, resume supported sessions, and manage usage. Merely sending a
prompt to a different model API is not the whole requirement.

Local executable discovery confirmed `gemini`, `copilot`, `codex`, and `opencode`.
Version-only checks returned Gemini CLI **0.73.0**, Copilot CLI **1.0.34**, and
OpenCode **2.3.2**. These checks do **not** establish authentication, entitlement,
remaining quota, or successful model execution. No inference was requested.

## Short answer

**Yes. This is an existing category, and several projects implement much of it.**
There is no reason to invent the entire orchestration stack. However, the reviewed
material does not prove a ready-to-use, fully tested solution for this exact
combination of Windows, existing OpenCode-led sessions, and all account quotas.

The comparisons below are based on upstream documentation and selected source
inspection, not locally executed end-to-end trials of those products.

## Closest projects

| Project | Relevant capability | Fit and remaining qualification | License/reuse |
| --- | --- | --- | --- |
| [Orchestrator.inc / Agent Orchestrator](https://github.com/OrchestratorInc/agent-orchestrator) | A project orchestrator starts worker agents in separate worktrees; supports Codex, Copilot, Gemini, OpenCode, and a distinct OpenCode 2 adapter; includes native protocol integrations, activity/usage ingestion, and desktop support for Windows. | Closest broad ready-made product to evaluate. An existing coding agent can control it through its CLI. Larger than a small bridge inside the current OpenCode session; do not assume uniform quota coverage. | Apache-2.0. Imported its small quota-refusal parser and upstream tests, not the application. |
| [AWS CLI Agent Orchestrator (CAO)](https://github.com/awslabs/cli-agent-orchestrator) | Explicit supervisor/worker delegation, asynchronous assignment, callbacks, MCP control, real authenticated CLI processes; documents Codex supervisors and OpenCode 2 workers. | Strong reference for the requested hierarchy. Primarily tmux-oriented. Its OpenCode messaging is marked experimental. Some default worker launch modes bypass approvals, so copying defaults is inappropriate. | Apache-2.0, with Amazon NOTICE retained. Imported the delegation-edge data model. |
| [Agent Deck](https://github.com/asheshgoplani/agent-deck) | Agents can launch other agents, send work, read replies, supervise sessions, and use worktrees; includes Codex, Gemini, OpenCode 2, and Copilot. | Close lightweight alternative, but Windows requires WSL. Its own cost guide explicitly marks some non-Claude parsing and budget enforcement untested. Do not equate its dashboard with complete per-provider accounting. | MIT. Reviewed, not copied. |
| [Gas Town](https://github.com/steveyegge/gastown) | Persistent task ledger, coordinator, workers, mailboxes, scheduling, recovery, and configurable runtimes including all requested CLI families. | Supports choosing a coordinator runtime, but defaults and workflow are Claude-oriented; substantial machinery and tmux requirements. Not the simplest fit for continuing in this OpenCode conversation. | README states MIT; not copied and not independently cleared for vendoring in this pass. |
| [CodexBar](https://github.com/steipete/CodexBar) | Separate quota/usage integrations for Codex, Gemini, Copilot, and OpenCode; reset windows and source-specific usage interpretation. | Useful accounting reference, **not an agent orchestrator**. Main app/CLI targets macOS/Linux. Some integrations depend on private APIs or explicitly opted-in browser authentication, so do not import those mechanisms blindly. | MIT. Imported the small raw-versus-display percentage type only. |
| [Claude Codex Bridge (CCB)](https://github.com/SeemSeam/claude_codex_bridge) | Visible cross-provider CLI collaboration, named agents, delegation, queues, session control, OpenCode 2 support, native Windows beta. | Very close conceptually. Upstream documents provider-specific delivery limitations and beta Windows prerequisites. | Its LICENSE states AGPL-3.0 with additional explanatory wording. No code copied; requires an explicit licensing decision before using as the codebase. |
| [All-Agents-MCP](https://github.com/Dokkabei97/all-agents-mcp) | Direct official CLI subprocess delegation exposed to MCP clients, including Codex. | Useful historical proof of the approach, but the README says archived/unmaintained and contains stale installation instructions. Not recommended as our foundation. Do not adopt its blanket claims about other projects' terms compliance. | MIT. Not copied. |

Discovery also used [Awesome Agent Orchestrators](https://github.com/andyrewlee/awesome-agent-orchestrators).
General web search returned HTTP 402, so findings were obtained through GitHub
repository search, upstream files, and first-party documentation instead.
This was a targeted search, not an exhaustive survey.

## Initial recommended approach — superseded

**Keep Codex in OpenCode. Add a thin local worker-control bridge, reusing existing
orchestration contracts and official integration surfaces.** Evaluate
Orchestrator.inc as an existing backend before deciding to write an independent
worker daemon. A new desktop IDE is not necessary to achieve the user's goal.

```text
User
  -> Codex lead in OpenCode
       -> worker-control tools / local bridge
            -> OpenCode worker sessions: selected free or ChatGPT models
            -> Gemini CLI workers: existing signed-in account
            -> Copilot CLI workers: existing signed-in account
       <- progress, questions, results, usage observations
```

OpenCode already supports model/provider selection for its own sessions and
subagents. Separate Gemini/Copilot CLI processes still need lifecycle and protocol
adapters: choosing a Gemini model inside OpenCode is not the same as running
Gemini CLI with its native tools and account context.

Proposed control operations, not implemented tools:
`spawn`, `list`, `status`, `send`, `wait`, `cancel`, `resume`, and `usage`.
Prefer event subscriptions and blocking waits over model-driven polling loops.
Show actual supported capabilities per worker; a generic adapter cannot promise
pause/resume or usage fields that its provider does not expose.

### Official integration surfaces

- [OpenCode 2 client](https://opencode.ai/docs/build/client/) and
  [API](https://opencode.ai/docs/api): session creation, prompts, event streams,
  interruption, usage events, session statistics, and an experimental usage-limits
  route. Use OpenCode's existing discovery/authentication; do not restart or take
  ownership of its shared service just to create a worker. Client streams are
  live-only, so reconnect requires explicit state reconciliation.
- [Gemini CLI headless mode](https://geminicli.com/docs/cli/headless/): JSON or
  JSONL with session metadata, messages, tool activity, final outcomes, and token
  statistics. Confirm the installed version's exact flags before implementing.
- [Copilot SDK](https://github.com/github/copilot-sdk): an official programmable
  agent runtime with sessions and events, using supported account authentication.
  Upstream is transitioning names to Microsoft Copilot SDK; inspect the installed
  CLI's compatibility rather than assuming latest SDK/runtime APIs match it.
  Choose between native CLI streaming/ACP and the SDK after that check.
- [ACP](https://github.com/agentclientprotocol/agent-client-protocol): a reusable
  client/agent protocol for session messages, permissions, and lifecycle
  capabilities. It is not a universal billing/quota protocol; capability
  negotiation and provider-specific adapters remain necessary.
- [Codex App Server](https://developers.openai.com/codex/app-server/): available
  if a standalone Codex integration is later wanted. **Not required to keep
  Codex as the lead model in the current OpenCode host.**

### What "watch usage" must mean

Keep the following separate:

1. **Worker progress:** running, blocked on approval, completed, failed,
   rate-limited, or unknown; plus observable tool/file activity.
2. **Per-task tokens:** input/output/cache counters when the runtime reports them.
3. **Account quota:** provider-reported allowance, used/remaining values, scope,
   reset time, and observation timestamp. Several workers may share one account
   pool; do not multiply its remaining allowance by the worker count.
4. **Cost:** billed amounts where explicitly reported, otherwise a labeled
   estimate. API list-price estimates are not subscription bills.
5. **Local resources:** worker process CPU, memory, lifetime, and concurrency.

Missing quota is **unknown**, never unlimited or zero. Account observations may
include usage outside this project. A quota-refusal parser can identify an
exhausted allowance but cannot discover remaining quota before the refusal.
Do not treat arbitrary assistant text as provider accounting. Estimates and
stale observations must not silently become authoritative scheduler inputs.

The lead can use observed usage to stop assigning new work, queue tasks until a
known reset, or select another already-authorized worker/model. Do not rotate
accounts to evade provider limits, silently switch paid models, or replay a task
whose earlier submission may already have edited files.

## Existing plans, free models, and Google documentation

The user's existing access is the intended input. No new subscriptions, API keys,
sign-ins, credential extraction, or account migration were requested or performed.

[OpenCode's current model documentation](https://opencode.ai/docs/console/models/)
says free-tier chat models require OpenCode. Therefore, use a real OpenCode
worker rather than impersonating its client or treating those models as an
unrestricted free API. Free availability, daily limits, and data-use terms can
vary by model and change over time.

[Google's current deprecation page](https://developers.google.com/gemini-code-assist/docs/deprecations/code-assist-individuals)
states that consumer "Login with Google" access for Gemini CLI changed on
18 June 2026 and points to Antigravity. This is a general published warning, **not
proof that the user's installed Gemini CLI or Pro access fails**. The user
explicitly reports using `gemini`; keep that installation and verify its actual
supported authenticated execution before deciding anything about migration.
Opening a CLI and owning a plan alone do not prove which backend/auth mode it uses.

## What was transferred

See [third_party/README.md](../../third_party/README.md) and
[sources.json](../../third_party/sources.json).

Imported three small reference components plus the quota parser's upstream tests,
with exact commit pins and original licenses/notices. All eight imported files
were checked against their pinned GitHub Git blob identities.

These are source references, **not an installed or functional bridge**:

- CAO delegation edges: track which caller is owed a reply by which worker.
- Agent Orchestrator quota-refusal parser and tests: recognize known failure
  messages and preserve unknown reset times.
- CodexBar usage percentage type: retain the raw reported value separately from
  the display-clamped value.

No Go or Swift compiler was found, so those references and upstream tests were
not built or executed. The Python data model was syntax-parsed only, not imported
with Pydantic. No provider workers, paid calls, credentials, global configurations,
installers, or remote services were exercised or modified. No commits or pushes.

The optional external-advisor endpoint was unavailable; no external model critique
was obtained or used as evidence.

## Initial implementation proposal — superseded

Before expanding to a complete manager, demonstrate one bounded task from
**Codex in this OpenCode host -> one real worker -> observable completion/result
back to Codex**, retaining the native worker session identity. Then add the other
CLI adapter, supported token accounting, known quota/cooldown behavior, restart
recovery without duplicate submission, and controlled write isolation.

This sequence is a recommendation, not a claim that implementation or an
authenticated end-to-end trial has already happened.
