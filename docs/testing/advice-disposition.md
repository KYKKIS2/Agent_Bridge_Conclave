# Campaign 1 — disposition of independent advice

Both reports were specification-only reviews, written before candidate access.
The lead read them only after the original team snapshot passed the frozen
tests. Their 20 and 29 headings are **not counts of confirmed defects**.

## What changed

Antigravity Claude's F2 highlighted `defaultdict` and mutation through missing-key
lookups. Its example used optional quality, which both candidates already handled
correctly. The lead extended that insight to **required** keys and reproduced a
real defect in both initial candidates: missing id/timestamp/value was inserted
and accepted. The original records child fixed only presence checks; independent
new tests and the original contract passed on its successor.

Fourteen new diagnostic methods were added **after** advice and run on both
original candidates. Thirteen passed; one failed on three required-key subtests.
The original 24-method acceptance suite was not changed or relabelled.

## Incorrect or over-broad advice rejected

- Sonnet F15 incorrectly grouped `statistics.mean` with overflow-prone `fmean`.
  The installed stdlib `statistics.mean([1e308] * 3)` returns finite `1e308`.
  No unnecessary replacement of the baseline's correct implementation.
- Sonnet F12's `2024-01-01T02:30:00+02:00` example converts to **00:30 UTC**,
  not the previous day's 22:30. Its hour window starts at 00:00 UTC.
- Antigravity F17's 2024 example with a billion-second interval starts at
  **2001-09-09T01:46:40Z**, ending 2033-05-18T03:33:20Z. Its proposed
  1970–2001 window does not contain a 2024 reading.
- Sonnet F16 says “nine keys” but enumerates **ten**. The actual contract's
  enumerated set, not the review's prose count, is authoritative.
- Arbitrary ISO syntax restrictions, a new all-input-error policy, boundary
  clamping, and defensive handling of non-normalized `Reading` objects were not
  silently added. Some are optional or unresolved contract questions, not bugs.

Corrected date vectors became executable diagnostics; none altered the original
specification.

## Full heading disposition

“Covered/checked” means accepted as a relevant contract concern, not a new defect.
An item can contain sound guidance alongside a rejected subclaim.

### Copilot Claude Sonnet

| Items | Decision and verification |
| --- | --- |
| F1 | Covered/checked: malformed mapping, unhashable quality, huge int; no new fix needed for those vectors. |
| F2 | Covered/checked: identifiers, Unicode whitespace, internal spaces. |
| F3 | Core timestamp rules accepted; optional syntax narrowing deferred. |
| F4 | Checked UTC overflow → ValueError. |
| F5 | Covered/checked: absent vs present invalid quality; None is invalid under the contract. |
| F6 | Checked exact built-in types, large ints, signed zero. |
| F7 | Covered: quality/value rules, no missing-as-zero. |
| F8 | Covered/checked: normalized dedup, conflict, validate invalid duplicates. |
| F9 | Checked single-iteration and preservation; outside-contract iterable hardening deferred. |
| F10 | Covered/checked: deterministic timestamp/id sorting. |
| F11 | Covered: exact positive int interval even with empty input. |
| F12 | Integer-floor/epoch guidance accepted; incorrect offset vector corrected and tested. |
| F13 | Checked far-future fraction and early-year formatting. |
| F14 | Unrepresentable window boundary policy deferred; no silent clamp/new requirement. |
| F15 | Overflow concern accepted and checked; false `statistics.mean` claim rejected. |
| F16 | Exact shape accepted; incorrect prose key count rejected. |
| F17 | Order/preservation accepted and checked; non-normalized-input hardening deferred. |
| F18 | Composition, counts, and propagation covered/checked. |
| F19 | Stdlib/shared model/immutable sources verified; no runtime-version guarantee inferred. |
| F20 | Relevant vectors added to the 14 new diagnostics; no blanket adoption of optional restrictions. |

### Real Antigravity Claude

| Items | Decision and verification |
| --- | --- |
| F1 | Non-mapping rejection covered. |
| F2 | Accepted insight; optional-quality vector already correct; required-key extension reproduced and repaired. |
| F3 | Identifier rules checked, including Unicode whitespace. |
| F4 | Core timestamps covered; stricter regex/version normalization deferred. |
| F5 | UTC overflow checked; correct existing behavior. |
| F6 | Invalid/unhashable quality checked. |
| F7 | Exact numeric types/overflow checked. |
| F8 | Required value presence retained; no implicit missing-as-None. |
| F9 | Extra fields/shared dataclass covered. |
| F10 | Relevant exception types checked; no blanket wrapping of every possible external exception. |
| F11 | Single-iteration and preservation checked. |
| F12 | Normalized dedup and signed zero checked. |
| F13 | Invalid duplicate checked; non-iterable API hardening remains optional. |
| F14 | Deterministic sorting covered/checked. |
| F15 | Exact interval checks covered. |
| F16 | Integer epoch flooring checked, including far-future microseconds. |
| F17 | Out-of-range policy deferred; wrong billion-second example corrected and tested. |
| F18 | Formatting checked, including year padding. |
| F19 | Exact keys/counts and no gap filling covered. |
| F20 | Good-only/None statistics covered. |
| F21 | Stable finite mean checked; advice correctly identified `statistics.mean` as suitable. |
| F22 | Ordering/single-pass/preservation checked. |
| F23 | Defensive non-normalized inputs deferred, outside current input contract. |
| F24 | Single consumption/composition checked. |
| F25 | Empty/invalid interval covered. |
| F26 | Deduplicated coverage/report consistency checked. |
| F27 | Shared module contracts and immutable source verified. |
| F28 | Broader Python-version determinism deferred; only installed runtime exercised. |
| F29 | Permutation/idempotence/coverage consistency added; no property-suite completeness claim. |
