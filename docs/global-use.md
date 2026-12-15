# Global OpenCode use

OpenCode can discover this skill in **every project for the current OS user**.
No provider proxy, service, global agent replacement, or permission override is
needed.

## Registration

For an agent-guided fresh install, follow [the setup checklist](setup.md).
The portable command preserves JSONC comments and existing entries:

```text
opencode debug paths config
python tools/setup_conclave.py --install --config-dir "<reported directory>"
```

The command registers only the skill/guidance; provider sign-in and native
discovery are separate, user-visible steps.

### Manual equivalent

Add these two entries to the existing global `opencode.json(c)`, preserving all
other fields and existing array entries:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["/absolute/path/Agent_Bridge_Conclave/.opencode/skills"],
  "instructions": ["/absolute/path/Agent_Bridge_Conclave/docs/global-guidance.md"]
}
```

Replace the example paths with the actual checkout location; Windows absolute
paths such as `C:/work/Agent_Bridge_Conclave/...` are also supported. Use
`opencode debug paths config` to find the active global config directory.

The `skills` entry makes the skill globally discoverable while retaining its
real repository base directory. The small `instructions` entry encourages
appropriate automatic use and explains why: parallel speed, independent model
advice, potential main-GPT-plan efficiency, and verified integration.

This is a **global registration of the canonical checkout**, not a second copied
skill or a global installation of provider credentials. Keep that checkout in
place, or update the paths if it moves. New checkouts on other machines are
project-local until their users register them globally.

Do not blindly copy just `SKILL.md` into the global skills folder: its supporting
references and repository-relative launcher/docs must still resolve.

## Preserve existing instructions

Do not create a global `AGENTS.md` just to install this preference. On a setup
using the `~/.claude/CLAUDE.md` fallback, that could replace existing guidance.
An additive configured instruction preserves the existing discovery/fallback.
Do not change models, provider connections, billing, permissions, or other skills.

OpenCode watches configuration changes. New sessions pick up the registration;
an existing session can use `/reload` if its discovery has not refreshed. No
server restart or new account sign-in is required.

## Use

For appropriate authorized engineering tasks, the global preference tells GPT
leads to load the skill without waiting for a manual mention and actively prefer
Antigravity (`agy`), GitHub Copilot, and OpenCode free models for useful workers
and advisors. GPT-only delegation by habit is not the intended workflow.
Explicit use still works anywhere it is permitted:

```text
@agent-conclave Implement <defined task> using my approved connected providers.
Delegate useful independent work, verify the results, and integrate safely.
```

This is guidance, not a guarantee that every model will invoke it or that a team
always wins. Provider availability and permissions remain location-specific.
OpenAI children do not create more GPT-plan quota; other workers use their own
allowances. Do not equate lower main-plan work with lower total cost.

[Dated registration evidence](evidence/2026-12-15-global-registration.json)
records discovery from an unrelated directory and the additive configuration
checks, without publishing machine-specific paths or configuration.
The [cross-provider preference followup](evidence/2026-12-15-cross-provider-guidance.json)
records the stronger routing guidance and its updated instruction identities.

## Remove

Remove only these two added entries from the global `skills` and `instructions`
arrays. Leave unrelated settings and the project-local skill intact.

Official references: [skills](https://opencode.ai/docs/skills),
[configuration](https://opencode.ai/docs/config),
[instructions](https://opencode.ai/docs/instructions).
