# Worker task brief

Use only the fields needed for this task; keep context concise.

```text
Objective:
Approved provider/model:
Why this role/model is useful for this subtask:
Relevant findings already established:
Workspace and ownership:
Dependency interfaces / ready inputs / missing dependencies:
Permitted input/output paths:
Allowed actions:
Forbidden actions:
Deliverable:
Independent success checks:
Concurrency/deadline/budget constraints:
What to do if blocked or outcome is unknown:
When to stop (acceptance or bounded blocker):
Return: actual changes, verification, limitations, and session usage if available.
```

Default worker rules: do not delegate further, do not modify unrelated paths,
do not read credentials, do not commit/push/deploy, and do not claim a test passed
without observing its result. Override these defaults only with explicit task
authorization and compatible host permissions.

For advice, name the exact question, request a bounded list of concrete claims
and executable test vectors, and separate required fixes from optional ideas.
Keep an independent evaluation's inputs withheld until its initial score is
recorded; new advice-driven checks must be labelled as post-advice diagnostics.
