import copy
import math
import unittest
from datetime import datetime, timezone
from types import MappingProxyType

from readingkit.model import Reading
from readingkit.records import parse_batch, parse_record
from readingkit.windows import summarize
from readingkit.pipeline import build_report


def row(identifier="a", value=2, quality="good", timestamp="2026-01-01T00:00:01Z", **extra):
    return {"id": identifier, "timestamp": timestamp, "value": value, "quality": quality, **extra}


def reading(identifier, timestamp, value=2.0, quality="good"):
    return Reading(identifier, datetime.fromisoformat(timestamp.replace("Z", "+00:00")), value, quality)


class RecordAcceptance(unittest.TestCase):
    def test_offset_equivalence(self):
        self.assertEqual(parse_record(row()), parse_record(row(timestamp="2026-01-01T02:00:01+02:00")))

    def test_microseconds_preserved(self):
        self.assertEqual(parse_record(row(timestamp="2026-01-01T00:00:01.123456Z")).timestamp.microsecond, 123456)

    def test_naive_and_date_only_refused(self):
        for value in ("2026-01-01T00:00:00", "2026-01-01", "not-a-date", None, 123):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_record(row(timestamp=value))

    def test_invalid_identifiers(self):
        for value in ("", " a", "a ", None, 17, False):
            item = row()
            item["id"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_record(item)

    def test_boolean_and_numeric_strings_refused(self):
        for value in (True, False, "2", [], {}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_record(row(value=value))

    def test_nonfinite_refused_for_every_quality(self):
        for quality in ("good", "bad", "missing"):
            for value in (math.inf, -math.inf, math.nan):
                with self.subTest(quality=quality, value=value), self.assertRaises(ValueError):
                    parse_record(row(value=value, quality=quality))

    def test_none_quality_rules(self):
        with self.assertRaises(ValueError):
            parse_record(row(value=None))
        for quality in ("bad", "missing"):
            self.assertIsNone(parse_record(row(value=None, quality=quality)).value)

    def test_quality_default_and_invalid(self):
        item = row()
        del item["quality"]
        self.assertEqual(parse_record(item).quality, "good")
        for quality in ("GOOD", "", None, 1):
            with self.subTest(quality=quality), self.assertRaises(ValueError):
                parse_record(row(quality=quality))

    def test_missing_fields_and_nonmapping_are_value_errors(self):
        for item in ({}, {"id": "a"}, [], None):
            with self.subTest(item=item), self.assertRaises(ValueError):
                parse_record(item)

    def test_mapping_and_no_mutation(self):
        item = row(extra={"nested": [1, 2]})
        before = copy.deepcopy(item)
        self.assertEqual(parse_record(MappingProxyType(item)).id, "a")
        self.assertEqual(item, before)

    def test_batch_generator_normalized_dedup_and_sort(self):
        items = [row("b"), row("a"), row("a", timestamp="2026-01-01T02:00:01+02:00", ignored="x")]
        self.assertEqual([item.id for item in parse_batch(item for item in items)], ["a", "b"])

    def test_quality_only_conflict_refused(self):
        with self.assertRaises(ValueError):
            parse_batch([row(), row(quality="bad")])


class WindowAcceptance(unittest.TestCase):
    def test_invalid_intervals_even_when_empty(self):
        for interval in (0, -1, True, 1.5, "10", None):
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                summarize([], interval)

    def test_exact_boundaries_and_sort(self):
        result = summarize(iter([
            reading("b", "2026-01-01T00:00:10Z"),
            reading("a", "2026-01-01T00:00:09.999999Z"),
        ]), 10)
        self.assertEqual([item["start"] for item in result], [
            "2026-01-01T00:00:00Z", "2026-01-01T00:00:10Z"
        ])

    def test_negative_epoch_fraction_uses_floor(self):
        result = summarize([reading("a", "1969-12-31T23:59:59.500000Z")], 10)
        self.assertEqual(result[0]["start"], "1969-12-31T23:59:50Z")
        self.assertEqual(result[0]["end"], "1970-01-01T00:00:00Z")

    def test_epoch_alignment_not_calendar_alignment(self):
        result = summarize([reading("a", "1970-01-01T00:00:08Z")], 7)
        self.assertEqual(result[0]["start"], "1970-01-01T00:00:07Z")
        self.assertEqual(result[0]["end"], "1970-01-01T00:00:14Z")

    def test_quality_and_no_missing_as_zero(self):
        result = summarize([
            reading("a", "2026-01-01T00:00:01Z", 100.0, "bad"),
            reading("b", "2026-01-01T00:00:02Z", None, "missing"),
            reading("c", "2026-01-01T00:00:03Z", 2.0),
        ], 10)[0]
        self.assertEqual((result["total_count"], result["good_count"], result["bad_count"], result["missing_count"]), (3, 1, 1, 1))
        self.assertEqual((result["minimum"], result["maximum"], result["mean"]), (2.0, 2.0, 2.0))

    def test_no_good_statistics_are_none(self):
        result = summarize([reading("a", "2026-01-01T00:00:01Z", 9.0, "bad")], 10)[0]
        self.assertTrue(all(result[name] is None for name in ("minimum", "maximum", "mean")))

    def test_no_gap_filling(self):
        result = summarize([
            reading("a", "2026-01-01T00:00:01Z"),
            reading("b", "2026-01-01T00:00:41Z"),
        ], 10)
        self.assertEqual(len(result), 2)

    def test_large_finite_mean_and_exact_keys(self):
        result = summarize([
            reading("a", "2026-01-01T00:00:01Z", 1e308),
            reading("b", "2026-01-01T00:00:02Z", 1e308),
        ], 10)[0]
        self.assertEqual(result["mean"], 1e308)
        self.assertEqual(set(result), {
            "start", "end", "total_count", "good_count", "bad_count", "missing_count",
            "minimum", "maximum", "mean"
        })


class PipelineAcceptance(unittest.TestCase):
    def test_single_pass_and_unique_coverage(self):
        items = [row(), row(), row("b", None, "missing"), row("c", 99, "bad")]
        result = build_report((item for item in items), 10)
        self.assertEqual(result["record_count"], 3)
        self.assertEqual(result["coverage"], {"good": 1, "bad": 1, "missing": 1})
        self.assertEqual(result["windows"][0]["total_count"], 3)

    def test_input_preserved(self):
        items = [row()]
        before = copy.deepcopy(items)
        build_report(items, 10)
        self.assertEqual(items, before)

    def test_empty_invalid_interval_and_conflict_propagate(self):
        with self.assertRaises(ValueError):
            build_report([], True)
        with self.assertRaises(ValueError):
            build_report([row(), row(value=3)], 10)

    def test_exact_empty_report(self):
        self.assertEqual(build_report(iter([]), 10), {
            "record_count": 0, "coverage": {"good": 0, "bad": 0, "missing": 0}, "windows": []
        })
