# Corrected assessment: OpenCode first, Antigravity through agy

Reviewed: 15 December 2026. Supersedes the extra-orchestrator recommendation in
[the initial comparison](2026-12-15-existing-projects.md).

This is the initial research snapshot. For the later authorized **real agy
runtime proof and accepted first-stage results**, see [agy worker](../agy-worker.md).
The provider-style plugins listed below are research candidates, not approved
raw-model proxies or installed dependencies.

## What the user corrected

- Use **Antigravity's `agy` CLI**, not the legacy `gemini` CLI.
- Antigravity and Copilot each offer several models; neither is one fixed worker model.
- The current GPT/Codex model already leads inside OpenCode. Do not add a separate
  Codex process or a second agent manager without a demonstrated need.
- Check OpenCode's existing capabilities and reuse existing tools before building.

The earlier recommendation was premature: it assumed separate CLI processes were
the desired architecture before confirming the existing host's capabilities.

## What OpenCode already provides

[OpenCode's agent documentation](https://opencode.ai/docs/agents/) explicitly allows
a subagent to choose `provider/model#variant`, independently of its parent's model.
If unspecified, it inherits the parent model. Children have their own sessions and
permissions, run in the background, and report to the parent when they go idle,
including after later rounds of work.

Therefore the current lead is not limited to spawning workers from OpenAI.
It can use models from other connected providers through the same OpenCode agent
mechanism. This does not require the separate Codex CLI.

The existing host already exposes a model-selectable `subagent` tool, resumable
child conversations, completion notifications, and worktree tools. That establishes
available controls, not a successfully exercised cross-provider team in this repo.

| Access | OpenCode route | Qualification |
| --- | --- | --- |
| ChatGPT subscription | Built-in OpenAI integration, ChatGPT sign-in | The current session already uses OpenAI. No new OpenAI API key is required for this route. |
| GitHub Copilot subscription | Built-in GitHub Copilot integration, device OAuth | Select an available model after connecting. A Copilot CLI login does not itself prove a connection exists in this OpenCode project. |
| OpenCode free models | OpenCode's own provider/model catalog | Availability and limits depend on the currently offered models. Keep their use inside OpenCode. |
| Antigravity subscription and models | Existing plugin driving the official local `agy` CLI/ACP | Not the same as OpenCode's built-in Google API-key integration. Needs local compatibility and authenticated validation before claiming it works here. |

Sources: [Providers](https://opencode.ai/docs/providers/),
[CLI provider connections](https://opencode.ai/docs/cli/providers/),
[Models](https://opencode.ai/docs/models/),
[Free-model documentation](https://opencode.ai/docs/console/models/).

## Antigravity: an existing integration, not a new bridge project

Google documents [the official `agy acp` interface](https://antigravity.google/docs/cli/acp/).
An editor/client launches the real CLI and communicates over stdin/stdout using
JSON-RPC. Its tools, sign-in, and settings come from Antigravity CLI.

Existing tools specifically address OpenCode:

- [system1970/opencode-antigravity-acp](https://github.com/system1970/opencode-antigravity-acp):
  exposes Antigravity subscription models inside OpenCode through `agy acp`.
  The inspected package manifest is version **0.2.2**, declares
  `@opencode/plugin ^2.3.2` and `effect ^4.1.0` peers, and its actual LICENSE is MIT.
  That version range includes the observed OpenCode 2.3.2, but is not runtime proof.
  Its README describes Code Mode by default and a Pure ACP option, so tool ownership
  and permission behavior must be checked rather than assumed to match a normal
  provider adapter.
- [chigarow/antigravity-for-opencode](https://github.com/chigarow/antigravity-for-opencode):
  the inspected `opencode-agy` **0.17.0** package advertises an `agy` delegation tool
  and `/agy` command for headless CLI work. Its manifest declares MIT and V1/V2
  plugin peers. This is a separate worker-tool approach, not the same integration
  shape as adding models to OpenCode's ordinary model selector.

These are candidates for reuse, not both plugins to install together by default.
They have not been installed, executed, fully source-audited, or accepted here.
Package manifests and READMEs were inspected; no new third-party source was copied.
Mutable upstream branches may change after this review, so pin an exact source
revision before any implementation or installation.

The older [Antigravity OAuth plugin](https://github.com/NoeFabris/opencode-antigravity-auth)
also exists, but describes itself as unofficial and warns about third-party
account restrictions. Do not confuse its private-service OAuth path with the
official local `agy acp` interface. No credential extraction or OAuth replay is
necessary to evaluate the CLI-based candidates above.

Google's [model documentation](https://antigravity.google/docs/models/) confirms
several model families and plan-dependent availability. The account's actual
catalog is the authority for what the user can select; a public model list does
not prove every entry is enabled for this account.

## Quota monitoring is more concrete than the initial comparison suggested

Google now documents [model quotas](https://antigravity.google/docs/cli/commands/usage/):

- `/usage` or `/quota` displays model-group allowance and reset information.
- **agy v1.5.22 and later** supports `agy usage --json` from the shell.
- Models in a group share limits; extra workers/models do not create extra quota.
- The command is not available for Gemini API-key authentication.

This is a documented structured quota source to reuse if the installed CLI and
account support it. It has not been run here. In particular, its existence does
not prove that an OpenCode plugin already surfaces or schedules against those
quotas automatically.

OpenCode provides usage observations and an experimental usage-limits API, but
complete account-level coverage across all connected providers was not established.
Keep task tokens, context occupancy, account quota, and billed cost separate.
Missing or stale observations remain unknown, not zero or unlimited.

## What was actually observed locally

- The earlier version-only check found OpenCode **2.3.2**.
- A read-only OpenCode integration listing showed **one OpenAI connection** and
  **zero GitHub Copilot connections** in the queried project context.
- The built-in Google entry offered API-key/environment methods, not an
  Antigravity subscription OAuth method.
- `Get-Command agy` did not resolve in this tool shell. That is a PATH/environment
  observation, not proof that the user's Antigravity installation is absent.
- No sign-in flow, provider request, quota request, agent task, plugin load,
  configuration edit, dependency installation, commit, or push was performed.

## Why not add the other orchestrators now?

Orchestrator.inc, AWS CAO, Agent Deck, and Gas Town remain legitimate existing
projects. They can add different workflow, terminal, task-ledger, or worktree
management capabilities. They are not necessary just to give this OpenCode lead
workers using different providers.

For this user's stated workflow, **OpenCode is the better starting fit** because
it is already the chosen host and already supplies the core delegation mechanism.
That is not a claim that it is universally superior or implements every feature
of those products.

Use built-in OpenCode capabilities and an existing `agy` integration first.
Only revisit another orchestrator or custom code if a concrete required feature
is missing. The earlier imported reference files stay preserved, inert, and
outside the runtime dependency graph.

```text
OpenCode: one agent-management environment
  Current GPT/Codex lead
    OpenCode child agent -> connected ChatGPT model
    OpenCode child agent -> connected Copilot model
    OpenCode child agent -> available OpenCode free model
    Existing agy integration -> Antigravity model/agent
```

This is the corrected approach, not an authorization or claim of completed setup.
The optional advisor was previously unavailable; no external critique or fresh
advisor retry is represented as evidence for this assessment.
