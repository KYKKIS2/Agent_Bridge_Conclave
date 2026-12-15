# OpenCode free-model limits and bounded fallback

## What the evidence supports — 15 December 2026

**One free model being limited does not establish that all OpenCode free models
are exhausted.** The user's DeepSeek-free request returned HTTP 429,
`FreeUsageLimitError`, projected by OpenCode as `provider.free-limit`. Its
message explicitly suggested **“or switch models.”** The user reported Big
Pickle still working; that success was not rerun as a quota probe.

Current official docs explicitly give **Muse Ember 1.1 Free** and **SubQ Savant
1.4 Free** their own daily request limits. Thus free-model conditions are not
universally identical. The published material and the retained DeepSeek error
do **not** reveal the exact DeepSeek/Big Pickle counter keys, sizes, or resets.
Do not turn this observation into “every free model has its own independent
daily quota” or promise unused allowance on another model.

Both `opencode/deepseek-v4.1-flash-free` and `opencode/big-pickle` were in the
native catalog with zero input/output/cache prices. **Big Pickle is free despite
not having `-free` in its ID.** A catalog listing is not proof of remaining quota.
Discover IDs, prices, tools, and context limits in the task's current location.

## When a worker hits a limit

1. **Classify the actual refusal.** Record the selected provider/model, error
   type/code, observation time, and any supplied scope or retry/reset hint.
   `provider.free-limit` / `FreeUsageLimitError` is different from a transient
   request-rate 429, authentication failure, workspace/model budget, or paid
   Go allowance. Status 429 alone does not identify which counter is exhausted.
2. **Pause the rejected route, not automatically the whole provider.** Honor
   its `retryAfterMs`/`Retry-After` or reset information when supplied. Do not
   hammer the same model, aliases, or variants to bypass the restriction.
   Missing scope or reset time remains unknown.
3. **Reconcile the unfinished assignment.** Preserve the failed session and
   inspect any earlier file edits/tool effects. A late refusal can follow
   successful work; do not replay the entire assignment blindly.
4. **Select an eligible alternative from the approved free pool.** Check actual
   current zero pricing, capabilities, context, and privacy—not a name suffix.
   Big Pickle is an example, not a mandatory or permanently available fallback.
   Never substitute a similarly named paid DeepSeek model, paid Go route, or
   provider key without the necessary budget authorization.
5. **Make a bounded deliberate handoff.** If the task already authorizes model
   choice within this pool, another normal model selection does not need a new
   approval merely because the first model is limited. Send the remaining work
   and concise verified context to the new model using native OpenCode tools.
   Keep the original refusal; this is a successor, not an original-run success.
   Try one eligible alternative before considering more. If that also returns
   a free-limit refusal, stop automatic fallback and report possible shared
   limits or use another already-approved provider. Do not cycle the catalog.
   This bounds recovery attempts for one failed assignment, not the number of
   useful free models or workers in an ordinary team.
6. **Keep the result's scope honest.** Another free model succeeding establishes
   its availability for that request, not the quota topology or future capacity.
   A shared workspace/account/policy denial must not be routed around.

This permits normal use of another model offered by the service; it does not
authorize account/IP/device rotation, new accounts, scraping tokens, bypassing
access restrictions, raising concurrency to defeat limits, or enabling billing.

## Parallel use

Different available free models can handle **ordinary independent assignments
at the same time** through native OpenCode children when the authorized task,
host, and service permit it. Use bounded concurrency appropriate to useful
work. This is not a guarantee of independent quotas or additive capacity:
models can still share account, network, provider, or service-level constraints.
Reduce concurrency and honor rate-limit signals instead of multiplying failures.
Do not duplicate a task across models simply to probe whose quota remains.

## Privacy and quota meters

- Free does not imply the same data policy. Official docs describe DeepSeek
  free as zero-retention/no training; Big Pickle's free period may collect data
  to improve the model. Fallback must stay within the task's approved privacy
  requirements; do not silently downgrade them or change workspace policies.
- The inspected native `/api/experimental/usage/limits` contract exposes **Go
  allowance and Console budgets**, not per-free-model remaining-request meters.
  Do not invent a free-model balance from token totals, context occupancy, a
  zero price, or that endpoint.
- **Paid Go models share one allowance**, according to current Go docs. Do not
  generalize the free-model observation into separate quotas for paid Go models.
- The retained DeepSeek refusal supplied `retryAfterMs: 4261000` (about 71
  minutes) **at that original failure**. It is not a current countdown, a
  universal reset period, or evidence that the limit was daily.

## Sources and scope

- [Official free models, pricing, and privacy](https://opencode.ai/docs/console/models/#free-models)
- [Official free-model selection rules](https://opencode.ai/docs/models/#free-models)
- [Official Go shared allowance](https://opencode.ai/docs/console/go/#usage-limits)
- [Official model-list metadata](https://opencode.ai/docs/console/api/models/)
- [Official client error mapping at the inspected revision](https://github.com/anomalyco/opencode/blob/dc4ba4223f5798f938e705fb236d14caf71a4e5f/packages/core/src/session/to-session-error.ts)
- [Native API usage-limit contract](https://opencode.ai/docs/build/api/#tag-usage)

The client source explains how the refusal is displayed, not the hosted quota
algorithm. No new inference request, limit-exhaustion experiment, authentication,
purchase, or billing change was performed for this investigation.
