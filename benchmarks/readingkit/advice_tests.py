"""Post-advice diagnostics, not the frozen pre-run acceptance suite.

These vectors were selected after reading both independent reports. Original
acceptance results remain unchanged; run these against both initial candidates.
"""

import copy
import math
import unittest
from collections import defaultdict
from datetime import datetime, timezone
from enum import IntEnum

from readingkit.model import Reading
from readingkit.pipeline import build_report
from readingkit.records import parse_batch, parse_record
from readingkit.windows import summarize


def row(**overrides):
    value = {"id": "a", "timestamp": "2024-01-01T00:00:00Z", "value": 1}
    value.update(overrides)
    return value


class AdviceDiagnostics(unittest.TestCase):
    def test_missing_required_defaultdict_keys_rejected_without_mutation(self):
        for field, default in (("id", "generated"), ("timestamp", "2024-01-01T00:00:00Z"), ("value", 42)):
            item = row()
            del item[field]
            source = defaultdict(lambda: default, item)
            before = dict(source)
            with self.subTest(field=field):
                try:
                    parse_record(source)
                except ValueError:
                    rejected = True
                else:
                    rejected = False
                self.assertEqual(dict(source), before, "Lookup must not insert a missing required key.")
                self.assertTrue(rejected, "Missing fields must not be manufactured by __missing__.")

    def test_absent_optional_quality_defaultdict_not_touched(self):
        source = defaultdict(lambda: "bad", row())
        before = dict(source)
        self.assertEqual(parse_record(source).quality, "good")
        self.assertEqual(dict(source), before)

    def test_unhashable_quality_and_overlarge_int_are_value_errors(self):
        for override in ({"quality": []}, {"quality": {}}, {"value": 10**400}):
            with self.subTest(override=list(override)), self.assertRaises(ValueError):
                parse_record(row(**override))

    def test_utc_normalization_overflow_is_value_error(self):
        for text in ("0001-01-01T00:30:00+01:00", "9999-12-31T23:30:00-01:00"):
            with self.subTest(timestamp=text), self.assertRaises(ValueError):
                parse_record(row(timestamp=text))

    def test_exact_numeric_types(self):
        class Number(IntEnum):
            ONE = 1

        class FloatSubclass(float):
            pass

        for value in (Number.ONE, FloatSubclass(1.0)):
            with self.subTest(value_type=type(value).__name__), self.assertRaises(ValueError):
                parse_record(row(value=value))

    def test_invalid_duplicate_is_still_validated(self):
        with self.assertRaises(ValueError):
            parse_batch([row(), row(), row(value=True)])

    def test_one_iteration_objects(self):
        class Once:
            def __init__(self, values):
                self.values = values
                self.iterations = 0

            def __iter__(self):
                self.iterations += 1
                if self.iterations != 1:
                    raise AssertionError("Original input was iterated twice.")
                return iter(self.values)

        values = Once([row(), row()])
        self.assertEqual(build_report(values, 60)["record_count"], 1)
        self.assertEqual(values.iterations, 1)

    def test_unicode_inner_whitespace_and_signed_zero(self):
        self.assertEqual(parse_record(row(id="alpha beta")).id, "alpha beta")
        self.assertEqual(parse_record(row(id="\u03b1")).id, "\u03b1")
        for identifier in ("\u00a0a", "a\n"):
            with self.subTest(identifier=repr(identifier)), self.assertRaises(ValueError):
                parse_record(row(id=identifier))
        self.assertEqual(len(parse_batch([row(value=0.0), row(value=-0.0)])), 1)

    def test_large_positive_negative_means(self):
        for values in ([1e308] * 3, [-1e308] * 3, [1e308, -1e308], [1e308, 1e308, -1e308]):
            readings = [parse_record(row(id=str(index), value=value)) for index, value in enumerate(values)]
            result = summarize(readings, 60)[0]
            expected = 0.0 if len(values) == 2 else values[0] if values.count(values[0]) == len(values) else 1e308 / 3
            self.assertTrue(math.isfinite(result["mean"]))
            self.assertTrue(math.isclose(result["mean"], expected, rel_tol=1e-14, abs_tol=0.0))

    def test_pre_epoch_and_noncalendar_seven_second_windows(self):
        expected = (
            ("1969-12-31T23:59:59Z", "1969-12-31T23:59:53Z"),
            ("2024-01-01T00:00:00Z", "2023-12-31T23:59:57Z"),
        )
        for timestamp, start in expected:
            result = summarize([parse_record(row(timestamp=timestamp))], 7)
            self.assertEqual(result[0]["start"], start)

    def test_corrected_advisor_offset_vector(self):
        result = summarize([parse_record(row(timestamp="2024-01-01T02:30:00+02:00"))], 3600)
        self.assertEqual(result[0]["start"], "2024-01-01T00:00:00Z")
        self.assertEqual(result[0]["end"], "2024-01-01T01:00:00Z")

    def test_corrected_advisor_large_interval_vector(self):
        result = summarize([parse_record(row(timestamp="2024-01-01T00:00:00Z"))], 1_000_000_000)
        self.assertEqual(result[0]["start"], "2001-09-09T01:46:40Z")
        self.assertEqual(result[0]["end"], "2033-05-18T03:33:20Z")

    def test_far_future_fraction_and_early_year_padding(self):
        for timestamp, start in (
            ("9999-12-31T22:59:59.999999Z", "9999-12-31T22:00:00Z"),
            ("0050-01-01T12:15:00Z", "0050-01-01T12:00:00Z"),
        ):
            result = summarize([parse_record(row(timestamp=timestamp))], 3600)
            self.assertEqual(result[0]["start"], start)

    def test_permutation_and_report_consistency(self):
        values = [
            row(id="b", value=None, quality="missing"),
            row(),
            row(id="c", value=99, quality="bad"),
            row(),
        ]
        before = copy.deepcopy(values)
        report = build_report(values, 60)
        self.assertEqual(report, build_report(reversed(values), 60))
        self.assertEqual(values, before)
        self.assertEqual(sum(report["coverage"].values()), report["record_count"])
        self.assertEqual(sum(window["total_count"] for window in report["windows"]), report["record_count"])


if __name__ == "__main__":
    unittest.main()
