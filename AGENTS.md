# Agent Bridge Conclave

OpenCode is the manager; the current GPT/Codex lead uses its native provider
workers and the real official `agy` agent. Do not introduce a second orchestrator.

Cross-provider work is the purpose: for substantial authorized tasks with useful
delegable parts, prefer Antigravity via official `agy`, GitHub Copilot models,
and OpenCode free models as the worker/advisor pool. Do not silently default to
GPT-only children. Choose suitable available routes and report which actually
contributed; explain a GPT-only exception. Tiny changes can be done directly.
Respect task restrictions, provider budgets, host permissions, and user choices;
do not force all providers into every task or run demonstrations during setup.

## When the user says “set this up”

Read [docs/setup.md](docs/setup.md) and follow its agent checklist. Treat an
explicit setup request as authorization for the documented additive global
registration, not for software purchases, billing changes, provider proxies,
permission overrides, or automatic model tasks.

- Use the checked-in stdlib installer, not a bespoke config rewrite.
- Discover the user's actual OpenCode config directory in their normal shell.
- Preserve existing JSON/JSONC settings and comments. The installer backs up a
  changed existing file privately and refuses ambiguous/invalid configurations.
- Help the user complete normal provider sign-in; never ask for passwords,
  API keys, OAuth tokens, cookies, or captures in chat.
- Verify native skill discovery and available provider/model metadata. Do not
  call registration alone “all providers verified” or start a benchmark by default.
- A fresh clone does **not** inherit the maintainer's accounts, entitlements,
  global configuration, or earlier runtime acceptance.

If you are a bounded subagent, follow your assignment; do not bootstrap or spawn
additional workers unless that assignment explicitly permits it.

## Repository maintenance

Use the approved [coordination skill](.opencode/skills/agent-conclave/SKILL.md)
when useful, preserve unrelated work, and keep private state outside Git.
`claude.md` records development history, not another user's installation state;
earlier STOP/ACTIVE entries are historical unless the latest task says otherwise.
Record meaningful work there without credentials or personal account details.

```text
python -m unittest discover -s tests -v
python benchmarks/readingkit/check_example.py
python tools/verify_project.py
```

Do not rerun live provider/benchmark trials simply to recover context. Third-party
reference snapshots remain inert; retain their exact provenance/licenses.
Commit/push/deploy only when included in the user's scope.
