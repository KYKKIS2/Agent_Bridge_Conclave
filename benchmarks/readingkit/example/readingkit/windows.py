import math
from datetime import datetime, timedelta, timezone


_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_MICROSECONDS_PER_SECOND = 1_000_000


def _format_utc(moment):
    return (
        f"{moment.year:04d}-{moment.month:02d}-{moment.day:02d}"
        f"T{moment.hour:02d}:{moment.minute:02d}:{moment.second:02d}Z"
    )


def _finite_mean(values):
    scale = max(abs(value) for value in values)
    if scale == 0.0:
        return 0.0
    scaled_sum = math.fsum(value / scale for value in values)
    return (scaled_sum / len(values)) * scale


def summarize(readings, interval_seconds):
    if type(interval_seconds) is not int or interval_seconds <= 0:
        raise ValueError("interval_seconds must be a positive int")
    interval_us = interval_seconds * _MICROSECONDS_PER_SECOND

    windows = {}
    for reading in readings:
        moment = reading.timestamp
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)
        else:
            moment = moment.astimezone(timezone.utc)
        delta = moment - _EPOCH
        elapsed_us = (
            (delta.days * 86_400 + delta.seconds) * _MICROSECONDS_PER_SECOND
            + delta.microseconds
        )
        index = elapsed_us // interval_us

        bucket = windows.get(index)
        if bucket is None:
            bucket = {
                "total_count": 0,
                "good_count": 0,
                "bad_count": 0,
                "missing_count": 0,
                "values": [],
            }
            windows[index] = bucket

        bucket["total_count"] += 1
        quality = reading.quality
        if quality == "good":
            bucket["good_count"] += 1
            bucket["values"].append(float(reading.value))
        elif quality == "bad":
            bucket["bad_count"] += 1
        elif quality == "missing":
            bucket["missing_count"] += 1

    result = []
    for index in sorted(windows):
        bucket = windows[index]
        start = _EPOCH + timedelta(microseconds=index * interval_us)
        end = start + timedelta(seconds=interval_seconds)
        values = bucket["values"]
        if values:
            minimum = min(values)
            maximum = max(values)
            mean = _finite_mean(values)
        else:
            minimum = None
            maximum = None
            mean = None
        result.append(
            {
                "start": _format_utc(start),
                "end": _format_utc(end),
                "total_count": bucket["total_count"],
                "good_count": bucket["good_count"],
                "bad_count": bucket["bad_count"],
                "missing_count": bucket["missing_count"],
                "minimum": minimum,
                "maximum": maximum,
                "mean": mean,
            }
        )
    return result
