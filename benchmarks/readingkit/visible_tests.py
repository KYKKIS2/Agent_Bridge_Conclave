import unittest
from datetime import datetime, timezone

from readingkit.model import Reading
from readingkit.records import parse_batch, parse_record
from readingkit.windows import summarize
from readingkit.pipeline import build_report


def row(identifier="a", value=2, quality="good", timestamp="2026-01-01T00:00:01Z"):
    return {"id": identifier, "timestamp": timestamp, "value": value, "quality": quality}


class RecordsVisibleTests(unittest.TestCase):
    def test_numeric_record(self):
        parsed = parse_record(row())
        self.assertEqual(parsed, Reading("a", datetime(2026, 1, 1, 0, 0, 1, tzinfo=timezone.utc), 2.0, "good"))

    def test_bad_none_and_duplicate(self):
        self.assertIsNone(parse_record(row(value=None, quality="bad")).value)
        self.assertEqual(len(parse_batch([row(), row()])), 1)

    def test_conflict(self):
        with self.assertRaises(ValueError):
            parse_batch([row(), row(value=3)])


class WindowsVisibleTests(unittest.TestCase):
    def test_basic_window(self):
        result = summarize([
            Reading("a", datetime(2026, 1, 1, 0, 0, 1, tzinfo=timezone.utc), 2.0, "good"),
            Reading("b", datetime(2026, 1, 1, 0, 0, 9, tzinfo=timezone.utc), 4.0, "good"),
        ], 10)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["start"], "2026-01-01T00:00:00Z")
        self.assertEqual(result[0]["mean"], 3.0)
        self.assertEqual(result[0]["good_count"], 2)


class PipelineVisibleTests(unittest.TestCase):
    def test_basic_report(self):
        result = build_report([row(), row(), row("b", None, "missing")], 10)
        self.assertEqual(result["record_count"], 2)
        self.assertEqual(result["coverage"], {"good": 1, "bad": 0, "missing": 1})
        self.assertEqual(result["windows"][0]["mean"], 2.0)

    def test_empty(self):
        self.assertEqual(build_report([], 10), {
            "record_count": 0, "coverage": {"good": 0, "bad": 0, "missing": 0}, "windows": []
        })
