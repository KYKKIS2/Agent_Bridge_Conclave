# Third-party reference source

These files are **inert, partial source snapshots for reuse preparation**. They
are not installed packages, a complete application, or a functioning bridge.
No imported file is automatically executed.

| Directory | Upstream / pinned commit | Imported material | License |
| --- | --- | --- | --- |
| `reference/cli-agent-orchestrator/` | [awslabs/cli-agent-orchestrator](https://github.com/awslabs/cli-agent-orchestrator/tree/0a3f403f7f698d5b0195480ef7d1813f0b496edf) | Delegation-edge model, original LICENSE and Amazon NOTICE | Apache-2.0 |
| `reference/agent-orchestrator/` | [OrchestratorInc/agent-orchestrator](https://github.com/OrchestratorInc/agent-orchestrator/tree/0be37c67d9472257536246a8e6c68fa310f236b1) | Quota-refusal parser, its upstream tests, original LICENSE | Apache-2.0 |
| `reference/CodexBar/` | [steipete/CodexBar](https://github.com/steipete/CodexBar/tree/1a9a8cba8b445d351b10a263bbe7317e8b0cd486) | Raw-versus-display percentage value type, original LICENSE | MIT |

All copied files are byte-identical to their pinned upstream Git blobs.
Only their locations differ. [sources.json](sources.json) records original paths,
commits, Git blob IDs, and SHA-256 hashes, including license files.

## Why these pieces

- **Delegation edges** make callbacks and responsibility explicit instead of
  relying on a chat transcript to remember who is waiting for whom.
- **Quota refusal parsing** keeps a provider failure separate from transport
  errors and preserves an unknown reset when the provider supplies insufficient
  information. Call it only on a trusted failed-turn error, never arbitrary
  assistant text. It does not measure remaining quota or cover every provider.
- **Usage percentages** preserve reported overage separately from a bounded
  visual meter. Validate missing/non-finite values at the ingestion boundary.

## Boundaries

- The CAO model needs Pydantic to execute; no dependency was installed.
- The Go parser is self-contained with the Go standard library, but Go was not
  available here. Its upstream tests were copied, not run.
- The Swift type depends on upstream's `Double.clamped(to:)` extension, not
  included in this partial snapshot. Swift was not available here. This file is
  a reference, not a standalone Swift package.
- No provider API clients, browser-cookie importers, OAuth token readers,
  installers, unrestricted worker defaults, telemetry services, or login
  automation were copied.
- No AGPL or custom-rider source was copied. That is a scope/licensing choice,
  not a claim that those projects are unusable.
- Imported licenses do not choose a license for this project's original code.
  Future modifications must retain applicable attribution and modification notices.

Offline integrity check:

```powershell
python tools/verify_references.py
```
