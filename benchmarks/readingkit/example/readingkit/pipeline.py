"""Compose normalized record parsing and occupied-window summaries."""

from .records import parse_batch
from .windows import summarize


def build_report(records, interval_seconds):
    """Build a report from unique normalized readings.

    Only ``parse_batch`` consumes the original iterable. Validation errors from
    either component are deliberately propagated, including interval errors
    when there are no readings.
    """
    readings = parse_batch(records)
    coverage = {"good": 0, "bad": 0, "missing": 0}
    for reading in readings:
        coverage[reading.quality] += 1

    return {
        "record_count": len(readings),
        "coverage": coverage,
        "windows": summarize(readings, interval_seconds),
    }
