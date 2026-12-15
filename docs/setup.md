# Tell your agent to set it up

Clone the repository, open it in **OpenCode**, and tell your agent:

```text
Set up Agent Bridge Conclave globally for me using this checkout.
Follow AGENTS.md and docs/setup.md. Preserve my existing settings.
Guide me through normal sign-in for the providers I want, verify discovery,
and report anything still missing. Do not purchase anything, enable paid
overages, change permissions, or run model benchmarks during setup.
```

The root `AGENTS.md` makes this workflow discoverable to an agent in a fresh
clone. You do not need to recreate the developer's configuration by hand.

## Prerequisites

- **OpenCode V2** installed, with native subagents and skills.
- **Python 3.10+** for the small standard-library setup tool and agy launcher.
- The official **Antigravity `agy` CLI** if you want that route.
- Accounts/entitlements for the provider routes you choose.

No Python dependencies, Node packages, API keys, provider proxies, standalone
Codex CLI, or Copilot CLI are required by this repository. OpenCode itself still
needs to be installed; `agy` is a separate prerequisite, not supplied by cloning.
An agent should identify missing software and ask before installing it.

If those prerequisites are present, normal sign-in is the only account setup.
Available models, plan limits, geography, organization policies, and client
versions can still differ; cloning cannot grant provider access.

## Agent checklist

### 1. Check the environment without starting model tasks

Confirm OpenCode and Python versions. Discover paths using the user's normal
shell:

```text
opencode debug paths config
```

Use that exact directory below. Do not assume the maintainer's home directory,
installation path, OS, or provider accounts. Windows npm installs can expose an
`opencode.ps1` shell command that Python cannot directly execute: run OpenCode
metadata commands in the agent's normal shell rather than treating this as a
missing installation.

Check whether `agent-conclave` already resolves to a different source. Do not
silently replace another skill definition. Inspect the active client's documented
API/tool schema rather than guessing endpoints or model IDs.

### 2. Register this checkout

Use `python3` or `py -3` instead of `python` if that is the user's installed
Python command.

```text
python tools/setup_conclave.py --check --config-dir "<reported config directory>"
python tools/setup_conclave.py --install --config-dir "<reported config directory>"
```

The default without `--install` is read-only. Registration:

- Adds this checkout's skill source and `docs/global-guidance.md` globally.
- Preserves existing entries, comments, provider settings, permissions, and
  billing-related configuration.
- Uses the existing `opencode.json` **or** `opencode.jsonc`; creates
  `opencode.jsonc` only when neither exists.
- Saves the original bytes of a changed existing file under the private
  config directory's `agent-conclave-backups/` (or `--backup-dir`).
- Is idempotent: the same checkout needs no second change or backup.
- Never creates global `AGENTS.md`, replaces the `CLAUDE.md` fallback, reads
  authentication storage, installs packages, or starts provider requests.

The report deliberately says `providers_verified: false`. That field means the
installer has not checked sign-in; it is **not** a failed provider test.

Finish other configuration edits and close any program that is saving the
same config file before installing. The setup lock coordinates this installer,
not unrelated editors; it cannot provide an atomic compare-and-swap against
an arbitrary writer in the final check-to-replacement interval.

Keep the checkout in place, because the global registration points to it.
Backups can contain private existing configuration; do not commit or upload them.
Use a private per-user config directory, not a shared/public directory.

### 3. Guide normal sign-in

Use OpenCode's user-facing `/connect` and `/models`:

| Route | User action |
| --- | --- |
| Main GPT/ChatGPT | `/connect` → OpenAI → **Sign in with ChatGPT**, using an eligible plan. |
| Copilot workers and advisors | `/connect` → GitHub Copilot → normal device/browser sign-in. |
| OpenCode free models | `/connect` → OpenCode/Console → normal account sign-in, then select an available free model. |
| Antigravity workers/advisors | Launch the official `agy` CLI and complete its normal interactive sign-in. |

Use the current UI's available authentication methods. Do not manufacture an
API-key requirement for a subscription route, copy another CLI's tokens, open
credential databases, or automatically rotate accounts.

The user completes authentication in their own terminal/browser. Do not start
an interactive login through a hidden background shell whose URL/code the user
cannot see. Do not ask them to paste secrets into the agent conversation.

Missing sign-in should be reported as **awaiting sign-in**, not a software bug.
Users can choose fewer routes; report that scope instead of requiring a new
subscription or pretending every route is connected.

### 4. Verify discovery, then stop

Check native skill discovery from a directory outside this checkout; its source
must be this checkout's `.opencode/skills/agent-conclave/SKILL.md`. Verify the
global guidance is configured and the existing settings were preserved.

Use native provider integration/model metadata to check the selected OpenCode
routes. For agy, the normal `agy models` metadata command can confirm the
catalog; use a reported default installation location if PATH lookup misses it.
Do not use the legacy `gemini` CLI instead.

Return a short table with:

- Global skill/guidance: configured and discovered, or the precise blocker.
- Each selected provider: connected/catalog available, awaiting sign-in,
  missing CLI, or unavailable with the actual reported limitation.
- Remaining instructions or user action.

“Configured and connected; ready for an authorized first task” is different from
“all models/runtime workloads tested.” Do not repeat this repository's earlier
live proofs or run a chargeable smoke task without the user's approval.

## If setup refuses a change

- **Both config filenames exist:** identify the active configuration through the
  native client and review a minimal manual merge. Do not delete either file or
  guess precedence.
- **Invalid JSONC, duplicate keys, wrong field types, symlinks:** preserve the
  original and ask the agent to explain the exact ambiguity before a correction.
- **Existing setup lock or concurrent edit:** reconcile the original operation
  and actual configuration; do not delete locks or retry blindly.
- **Registration in another checkout:** confirm which canonical source the user
  wants before overriding it. Do not remove unrelated sources or guidance.

The installer serializes its own cooperating runs and rechecks the input before
replacement. It is not a lock against arbitrary external editors, an OS sandbox,
or a cross-platform security certification. A failed/interrupted operation should
be reconciled before another write.

## Start using it

```text
@agent-conclave Complete <defined engineering task> using my approved providers.
Split useful independent work, obtain advice when warranted, verify, and integrate.
```

The global preference also encourages appropriate automatic use without a manual
mention. There is no fixed worker count and no guarantee of lower elapsed time,
lower total usage, unlimited quotas, or access to every catalog model.

Official references: [OpenCode installation](https://opencode.ai/docs/),
[provider sign-in](https://opencode.ai/docs/cli/providers),
[Antigravity CLI setup](https://antigravity.google/docs/getting-started/),
[global registration/removal](global-use.md).
