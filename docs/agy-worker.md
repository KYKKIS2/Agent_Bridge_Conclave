# Calling the real agy agent from OpenCode

This is the **first staged integration**. OpenCode remains the agent manager and
the current GPT/Codex model remains the lead. There is no standalone Codex CLI,
model proxy, or replacement Antigravity inference loop.

The small [launcher](../tools/agy_worker.py) calls the **unmodified official agy
CLI** using its documented headless streaming interface. The CLI owns its native
tools, agent execution, cached sign-in, model choice, and conversation history.

## Status

- Installed Google-signed agy **1.5.31** found without reinstalling.
- First actual native agent turn passed: `read_file` inspected an invented
  payload and returned its correct identity, sum, and count.
- Native model discovery and the native quota command succeeded.
- Twelve offline launcher-contract tests passed. These are not provider tests.
- **OpenCode native GPT/Codex child -> agy continuation passed**, preserving the
  exact native conversation and recalling the original result without tool calls.
- A third turn used native `read_file` and `write_file` to create the correct
  fixture artifact. Its tool paths matched the two declared files and the
  workspace contained only the three expected fixture files.
- The **first agy stage is accepted**. This does not certify every model, OS
  isolation, unrestricted shell execution, or all future coordination features.
- [Sanitized first-stage observations](evidence/2026-12-15-agy-first-proof.json)
  exclude credentials, account/conversation identities, private paths, and logs.
- Native Copilot/free-model proofs and the project-local coordination skill are
  covered separately in [provider workers](provider-workers.md).

## Prerequisites

1. The official `agy` CLI is installed and signed in with the intended account.
2. The model slug comes from that CLI's `agy models`, not a guessed model name.
3. Use a disposable/dedicated working directory without credentials or unrelated
   files. The launcher is not an OS-level sandbox.
4. Keep requests, native transcripts, and receipts in a **private directory outside
   the worker workspace and published repository**.

The launcher finds `agy` on PATH, then checks the normal Windows
`%LOCALAPPDATA%/agy/bin/agy.exe` or Unix `~/.local/bin/agy` location. Supply
`--agy-path` if the installation is elsewhere. It never substitutes `gemini`.
It does not read or copy credential files.

## Invoke from another OpenCode session

Any OpenCode agent with permission to execute this local command can use it:

```powershell
python tools/agy_worker.py `
  --workspace "C:\path\to\dedicated-workspace" `
  --prompt-file "C:\private\request.txt" `
  --output-dir "C:\private\runs\new-unique-run" `
  --model "EXACT_SLUG_FROM_AGY_MODELS"
```

The prompt travels on **stdin**, not the process command line. The output
directory must be new: the launcher refuses to overwrite a previous run.
This prevents accidentally reusing a receipt directory; it is not an external
idempotency guarantee across different directories.

The default is native **plan mode**, with per-session rules denying agent shell
commands, file writes, web actions, and MCP calls. To permit ordinary workspace
file edits, add:

```text
--allow-workspace-edits
```

That requests native **accept-edits mode** with shell/web/MCP denial rules.
It never uses `--dangerously-skip-permissions`. Native settings/rules and hooks
still apply, but the workspace and prompt are not filesystem confinement:
independently check the actual tool paths and outputs. This launcher does not
claim hermetic isolation or full code-execution capability.

## Continue the exact native conversation

Read `conversation_id` from the previous private `receipt.json`, then use a **new**
output directory:

```powershell
$previous = Get-Content -Raw "C:\private\runs\original\receipt.json" | ConvertFrom-Json
python tools/agy_worker.py `
  --workspace "C:\path\to\dedicated-workspace" `
  --prompt-file "C:\private\followup.txt" `
  --output-dir "C:\private\runs\new-followup" `
  --model "EXACT_SLUG_FROM_AGY_MODELS" `
  --conversation $previous.conversation_id
```

Never use an implicit “most recent conversation” in a team: another worker may
have run since then. The launcher checks the returned native conversation ID.
There is **one submitted user message per invocation**, with no automatic
resubmission or synthesized external tool loop.

## Results, usage, and failures

Private artifacts include `intent.json`, `process.json`, `session-settings.json`,
native `stdout.jsonl`, `stderr.log`, and a final `receipt.json`.
Native stream events are written as the CLI runs; a caller can inspect its own
private capture for progress.

- `completed` means native process exit 0 plus one explicit native `SUCCESS`
  result. It does **not** prove the requested file/code is correct.
- Native headless permissions may soft-deny a tool while the CLI still exits 0.
  The lead must inspect the result and independently validate requested outcomes.
- Missing/ambiguous results, local interruption, or a resume identity mismatch
  are not successful tasks. Retain the original evidence and reconcile the native
  conversation before doing anything that might duplicate work.
- Token counters are copied from the native result. Missing usage stays unknown.
  They may be cumulative on resume; do not sum them as independent task totals.
- Account quota is separate. Use the supported native `agy usage --json`
  command; its JSON envelope can contain a text quota report, not a normalized
  scheduling API.
- API-key/Vertex environment overrides cause this subscription-route launcher
  to refuse the call. A native quota-command success is evidence of that command,
  not a full audit of Google billing or every account entitlement.

The native print timeout defaults to 180 seconds for this bounded proof. A local
wait interruption retains an unknown outcome and never retries automatically.
Cancellation/process-tree behavior has not been separately accepted.

## Verification commands

```powershell
python -m unittest discover -s tests -p test_agy_worker.py -v
```

The fixtures are synthetic and these tests make no model calls. Live proof
receipts stay private; only sanitized outcomes belong in source control.

## Upstream contracts

- [Official headless mode](https://antigravity.google/docs/cli/headless/)
- [Official ACP interface](https://antigravity.google/docs/cli/acp/)
- [Allowed use as a real agent/subagent](https://antigravity.google/docs/faq/)
- [Native permissions](https://antigravity.google/docs/permissions/)

Google distinguishes running its unmodified agent from repurposing its runtime
or credentials as a raw model proxy. This launcher follows the former interface.
