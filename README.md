# Agent Bridge Conclave

An OpenCode-led team of coding agents using the owner's existing model subscriptions.

**OpenCode is the agent manager; the current GPT/Codex model remains the lead.**
Use OpenCode's existing cross-provider subagents before adding another orchestrator.
The requested access is ChatGPT, GitHub Copilot, OpenCode free models, and
**Antigravity through `agy`, not the legacy `gemini` CLI**.

ChatGPT and Copilot use OpenCode's built-in sign-in integrations. Antigravity
uses the real `agy` agent through its official headless interface, not a raw
model proxy or a replacement for its runtime. OpenCode's ordinary Google API-key
connection is not the same thing as an Antigravity subscription.

## Clone, open OpenCode, and ask for setup

```text
git clone https://github.com/KYKKIS2/Agent_Bridge_Conclave.git
cd Agent_Bridge_Conclave
opencode
```

Then tell your agent:

> Set this up globally for me. Follow AGENTS.md and docs/setup.md, preserve my
> existing settings, guide me through provider sign-in, and verify readiness
> without purchases or model benchmarks.

The repository includes an agent setup checklist and a dependency-free,
idempotent registration command. With **OpenCode V2, Python 3.10+, and the
official `agy` CLI** already installed, you only need normal sign-in to the
provider accounts you choose. Cloning does not include anyone else's credentials
or grant model entitlements.
The agent reports missing prerequisites or sign-ins instead of claiming setup
is complete from registration alone.

[Setup guide and prerequisites](docs/setup.md) ·
[Global registration/removal](docs/global-use.md) ·
[Dated offline setup checks and limits](docs/evidence/2026-12-15-portable-setup.json)

## Intended behavior

- **Cross-provider work is the purpose:** GPT/Codex leads; Antigravity (`agy`),
  GitHub Copilot, and OpenCode free models are the preferred workers/advisors.
  The guidance actively discourages GPT-only delegation by habit.
- The lead delegates to OpenCode subagents with independently selected providers/models.
- Reuse an existing `agy` integration if needed; do not build a replacement CLI.
- Use existing session notifications, follow-ups, permissions, and worktree tools.
- Keep task tokens, provider quotas, and subscription billing distinct.
- Add functionality only for a demonstrated gap, not another management layer by default.
- Choose useful routes rather than forcing every provider into every task.
  Report actual contributions or a concrete reason for a GPT-only exception.

## Current status

**Dated maintainer validation, not inherited by a fresh clone:** all three
representative worker routes verified: real `agy`, a native
Copilot-backed OpenCode child, and an OpenCode free-model child. Each passed
file/tool use and same-conversation continuation checks. The project-local
**Agent Conclave** skill coordinates these existing tools.

```text
@agent-conclave Work on <defined objective> using my approved connected providers.
Delegate independent tasks, verify results, and preserve unrelated work.
```

For availability across projects and a short always-on preference encouraging
appropriate use, see [global OpenCode registration](docs/global-use.md).
The [guidance](docs/global-guidance.md) explains parallel speed, independent model
advice, and potential main-GPT-plan efficiency without promising lower total cost.

No standalone Codex CLI, provider proxy, or plugin installation was needed.
Global availability uses additive OpenCode configuration. These are bounded
proofs, not certification of every model or unlimited autonomous operation.

**First coordination campaign completed:** a single-worker baseline versus five
managed jobs, including stronger-model advice, independent checks, and a verified
same-child repair. Five was a test scenario, **not a team-size cap or default**.
The skill chooses parallelism from the work, dependencies, risk, and budget.

- [Measured outcomes, limitations, and reusable checks](docs/testing/coordination-results.md)
- [Coordination campaign and acceptance plan](docs/testing/coordination-campaign.md)
- [Provider workers and skill usage](docs/provider-workers.md)
- [Free-model quota differences and bounded fallback](.opencode/skills/agent-conclave/references/free-model-limits.md)
- [Real agy worker invocation](docs/agy-worker.md)
- [Current assessment: OpenCode first, Antigravity via agy](docs/research/2026-12-15-opencode-native.md)
- [Earlier project comparison — recommendation superseded](docs/research/2026-12-15-existing-projects.md)
- [Imported source references and license boundaries](third_party/README.md)
- [Pinned provenance and hashes](third_party/sources.json)
- [Project memory](claude.md)

The earlier imported references remain inert and are not required dependencies.
Private requests, transcripts, account configuration, and credentials are excluded.
Their licenses are retained independently; no license has yet been selected for
this project's original implementation.

Verify the reference copies offline:

```powershell
python tools/verify_references.py
```

Check source links, skill metadata, accepted launcher hashes, and common secret
patterns before publication (these checks do not replace manual review):

```powershell
python tools/verify_project.py
python tools/verify_project.py --staged
```

Run the local contract checks and the synthetic final example without making
provider calls:

```powershell
python -m unittest discover -s tests -v
python benchmarks/readingkit/check_example.py
```
