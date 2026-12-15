from collections.abc import Mapping
from datetime import datetime, timezone
import math

from .model import Reading


def _parse_timestamp(raw):
    if not isinstance(raw, str) or "T" not in raw:
        raise ValueError("timestamp must be an ISO datetime string containing T")

    text = raw[:-1] + "+00:00" if raw.endswith("Z") else raw
    try:
        parsed = datetime.fromisoformat(text)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("invalid timestamp")

    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include an explicit timezone")

    try:
        normalized = parsed.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("invalid timestamp")
    return normalized


def parse_record(record):
    if not isinstance(record, Mapping):
        raise ValueError("record must be a mapping")

    present_keys = record.keys()
    if any(field not in present_keys for field in ("id", "timestamp", "value")):
        raise ValueError("missing required record field")

    try:
        identifier = record["id"]
        timestamp_raw = record["timestamp"]
        value_raw = record["value"]
    except KeyError:
        raise ValueError("missing required record field")

    if not isinstance(identifier, str) or not identifier or identifier != identifier.strip():
        raise ValueError("id must be a nonempty trimmed string")

    timestamp = _parse_timestamp(timestamp_raw)

    quality = record["quality"] if "quality" in present_keys else "good"
    if not isinstance(quality, str) or quality not in ("good", "bad", "missing"):
        raise ValueError("invalid quality")

    if value_raw is None:
        value = None
    elif type(value_raw) in (int, float):
        try:
            value = float(value_raw)
        except (TypeError, ValueError, OverflowError):
            raise ValueError("invalid value")
        if not math.isfinite(value):
            raise ValueError("value must be finite")
    else:
        raise ValueError("value must be a finite number or None")

    if quality == "good" and value is None:
        raise ValueError("good records require a finite value")

    return Reading(identifier, timestamp, value, quality)


def parse_batch(records):
    if isinstance(records, (str, bytes, bytearray, Mapping)):
        raise ValueError("records must be a one-pass iterable of mappings")

    try:
        iterator = iter(records)
    except (TypeError, ValueError):
        raise ValueError("records must be a one-pass iterable of mappings")

    deduplicated = {}
    try:
        for record in iterator:
            parsed = parse_record(record)
            previous = deduplicated.get(parsed.id)
            if previous is not None and previous != parsed:
                raise ValueError("conflicting records with the same id")
            deduplicated[parsed.id] = parsed
    except (TypeError, ValueError) as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError("invalid records iterable")

    return sorted(deduplicated.values(), key=lambda reading: (reading.timestamp, reading.id))
