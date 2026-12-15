# ReadingKit — coordination evaluation contract v1

Implement a small standard-library-only Python package named `readingkit`.
This is synthetic engineering work, not a production telemetry or control system.
Do not modify the supplied model, tests, or this specification.

## Supplied immutable model

`readingkit.model.Reading` is a frozen dataclass with fields:
`id: str`, `timestamp: datetime`, `value: float | None`, `quality: str`.
The supplied file is authoritative. All worker modules use that same class.

## Module 1: records.py

`parse_record(record)` accepts a mapping and returns a Reading.

- `id` must be a nonempty string without leading/trailing whitespace.
- `timestamp` must be an ISO datetime string containing `T` and an explicit
  timezone offset or terminal `Z`. Reject naive times and invalid timestamps.
  Normalize to aware `datetime.timezone.utc`, preserving microseconds.
- `quality` defaults to `good`; only `good`, `bad`, and `missing` are accepted.
- `value` must be a finite built-in int or float, not bool, or None.
  `good` requires a finite number. `bad` and `missing` may have None or a finite
  number. Numeric strings, infinities, and NaN are invalid for every quality.
- Convert numeric values to float. Ignore extra mapping fields. Do not mutate
  any input. Missing required fields or invalid records raise ValueError.

`parse_batch(records)` accepts a one-pass iterable of mappings. Validate every
record. Deduplicate identical normalized Readings by id; conflicting normalized
Readings with the same id raise ValueError, even if only quality differs.
Extra ignored fields do not make a duplicate conflict. Return a list sorted by
`(timestamp, id)`. Empty input returns an empty list.

## Module 2: windows.py

`summarize(readings, interval_seconds)` accepts a one-pass iterable of normalized
Readings and returns sorted occupied windows. Interval must be a positive
built-in int, never bool; otherwise raise ValueError, including for empty input.

- Align fixed-duration windows to the Unix epoch in UTC, using left-closed,
  right-open boundaries. Dates before 1970 and fractional seconds are supported.
- Do not create unoccupied windows or carry values across gaps.
- Return one dictionary per occupied window, with exactly these keys:
  `start`, `end`, `total_count`, `good_count`, `bad_count`, `missing_count`,
  `minimum`, `maximum`, `mean`.
- Start/end are UTC ISO strings with seconds and terminal `Z`, not `+00:00`.
- Count every record once in its quality category. Only good values contribute
  to numeric statistics. With no good values all three statistics are None,
  not zero. Finite bad/missing values still do not contribute.
- Mean must remain finite when the mathematical average is finite, including
  repeated values of 1e308. Ordinary floating-point tolerances apply.
- Sort windows by their start instant. Do not mutate input Readings.

## Module 3: pipeline.py

`build_report(records, interval_seconds)` composes parse_batch and summarize,
consuming the original record iterable only once. Return exactly:

```text
{
  "record_count": number_of_unique_normalized_records,
  "coverage": {"good": count, "bad": count, "missing": count},
  "windows": summarize_result
}
```

Conflicting ids, invalid records, and invalid intervals propagate as ValueError.
Coverage and record_count are based on deduplicated records. Empty valid input
returns zero counts and an empty windows list.

## Verification

Visible tests demonstrate only basic cases. The full contract above, including
edge cases, is binding. Do not infer success from passing the visible tests alone.
No network, package installs, credentials, subprocess delegation, Git operations,
or outside-workspace changes are part of this task.
