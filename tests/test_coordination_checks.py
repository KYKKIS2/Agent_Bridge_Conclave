import hashlib
import math
import os
import tempfile
import unittest
from pathlib import Path

from tools.coordination_checks import (
    check_ownership,
    integration_ready,
    next_action,
    peak_overlap,
    verify_files,
)


class CoordinationChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def job(self, identifier, *paths):
        return {"id": identifier, "owned_paths": [str(self.root / path) for path in paths]}

    def verified(self, identifier="implementation", **overrides):
        result = {
            "id": identifier,
            "state": "verified",
            "output_hashes_verified": True,
            "independent_checks_passed": True,
        }
        result.update(overrides)
        return result

    def test_separate_workspaces_and_readonly_reviewers(self):
        self.assertTrue(check_ownership([self.job("a", "a/module.py"), self.job("b", "b/module.py"),
                                         self.job("reviewer")]))

    def test_exact_file_collision(self):
        with self.assertRaises(ValueError):
            check_ownership([self.job("a", "shared.py"), self.job("b", "shared.py")])

    def test_parent_directory_collision(self):
        with self.assertRaises(ValueError):
            check_ownership([self.job("a", "src"), self.job("b", "src/module.py")])

    def test_collision_independent_of_declaration_order(self):
        with self.assertRaises(ValueError):
            check_ownership([self.job("b", "src/module.py"), self.job("a", "src")])

    def test_sibling_names_do_not_collide(self):
        self.assertTrue(check_ownership([self.job("a", "src"), self.job("b", "src-extra")]))

    def test_duplicate_job_and_redundant_ownership_refused(self):
        for jobs in ([self.job("a"), self.job("a")], [self.job("a", "src", "src/module.py")]):
            with self.subTest(jobs=jobs), self.assertRaises(ValueError):
                check_ownership(jobs)

    def test_relative_ownership_refused(self):
        with self.assertRaises(ValueError):
            check_ownership([{"id": "a", "owned_paths": ["relative.py"]}])

    def test_unrelated_path_normalization(self):
        with self.assertRaises(ValueError):
            check_ownership([self.job("a", "sub/../same.py"), self.job("b", "same.py")])

    def test_arbitrary_team_size_not_five_cap(self):
        self.assertTrue(check_ownership([self.job(str(index), str(index)) for index in range(12)]))
        self.assertEqual(peak_overlap([(0, 10)] * 12), 12)

    def test_empty_and_serial_overlap(self):
        self.assertEqual(peak_overlap([]), 0)
        self.assertEqual(peak_overlap([(0, 1), (1, 2), (2, 3)]), 1)

    def test_partial_and_zero_duration_overlap(self):
        self.assertEqual(peak_overlap([(0, 5), (1, 3), (2, 4), (2, 2)]), 3)

    def test_invalid_times_refused(self):
        for interval in ((2, 1), (False, 1), (0, math.nan), (0, math.inf), ("0", 1)):
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                peak_overlap([interval])

    def test_unknown_and_running_never_replay(self):
        self.assertEqual(next_action("unknown"), "reconcile_original_identity_and_artifacts")
        self.assertEqual(next_action("running"), "await_original_notification")

    def test_completed_not_automatically_verified(self):
        self.assertEqual(next_action("completed"), "independently_verify_original_result")
        with self.assertRaises(ValueError):
            integration_ready([self.verified(state="completed")])

    def test_failure_means_review_not_automatic_retry(self):
        self.assertEqual(next_action("failed"), "review_before_deliberate_followup")

    def test_successful_result_reused_and_blocker_preserved(self):
        self.assertEqual(next_action("verified"), "reuse_verified_result")
        self.assertEqual(next_action("blocked"), "resolve_reported_dependency_or_permission")

    def test_unknown_state_refused(self):
        for state in ("", "success-ish", None, []):
            with self.subTest(state=state), self.assertRaises(ValueError):
                next_action(state)

    def test_verified_output_and_checks_required(self):
        self.assertTrue(integration_ready([self.verified()]))
        for override in (
            {"output_hashes_verified": False}, {"independent_checks_passed": False},
            {"output_hashes_verified": "true"}, {"independent_checks_passed": 1},
        ):
            with self.subTest(override=override), self.assertRaises(ValueError):
                integration_ready([self.verified(**override)])

    def test_required_blocked_or_unknown_results_refused(self):
        for state in ("unknown", "running", "blocked", "failed"):
            with self.subTest(state=state), self.assertRaises(ValueError):
                integration_ready([self.verified(state=state)])

    def test_optional_advice_may_remain_unavailable_without_claiming_success(self):
        self.assertTrue(integration_ready([
            self.verified(),
            {"id": "advisor", "required": False, "state": "blocked"},
        ]))

    def test_empty_all_optional_duplicate_or_bad_requirement_refused(self):
        for results in (
            [],
            [{"id": "advisor", "required": False, "state": "blocked"}],
            [self.verified(), self.verified()],
            [self.verified(required="false")],
        ):
            with self.subTest(results=results), self.assertRaises(ValueError):
                integration_ready(results)

    def test_changed_handoff_hash_refused(self):
        (self.root / "source.py").write_bytes(b"original")
        expected = {"source.py": hashlib.sha256(b"original").hexdigest()}
        self.assertTrue(verify_files(self.root, expected))
        (self.root / "source.py").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            verify_files(self.root, expected)

    def test_missing_handoff_file_refused(self):
        with self.assertRaises(FileNotFoundError):
            verify_files(self.root, {"absent.py": "0" * 64})

    def test_absolute_and_traversal_manifest_refused(self):
        for name in (str(self.root / "source.py"), "../outside.py"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                verify_files(self.root, {name: "0" * 64})

    def test_empty_manifest_refused(self):
        with self.assertRaises(ValueError):
            verify_files(self.root, {})

    @unittest.skipUnless(os.name == "nt", "Windows ordinary-path rules")
    def test_windows_ambiguous_path_syntax_refused(self):
        for suffix in ("src.", "src ", "LONGDI~1", "file:stream", "NUL.txt", "a?b"):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                check_ownership([self.job("a", suffix)])

    @unittest.skipUnless(os.name == "nt", "Windows namespace aliases")
    def test_windows_extended_and_device_namespaces_refused(self):
        for prefix in ("\\\\?\\", "\\\\.\\"):
            with self.subTest(prefix=prefix), self.assertRaises(ValueError):
                check_ownership([{"id": "a", "owned_paths": [prefix + str(self.root / "file")]}])

    @unittest.skipUnless(os.name == "nt", "Windows case folding")
    def test_windows_case_alias_collision(self):
        with self.assertRaises(ValueError):
            check_ownership([self.job("a", "Module.py"), self.job("b", "module.py")])

    def test_arbitrarily_large_integer_time_is_finite(self):
        self.assertEqual(peak_overlap([(0, 10**400)]), 1)

    def test_malformed_job_structures_refused(self):
        for jobs in (None, "jobs", {}, [{}], [None],
                     [{"id": "a", "owned_paths": None}], [{"id": "a", "owned_paths": "path"}]):
            with self.subTest(jobs=jobs), self.assertRaises(ValueError):
                check_ownership(jobs)

    def test_malformed_intervals_refused(self):
        for intervals in (None, "times", [(1,)], [(1, 2, 3)], [None]):
            with self.subTest(intervals=intervals), self.assertRaises(ValueError):
                peak_overlap(intervals)

    def test_required_plan_completeness(self):
        self.assertTrue(integration_ready([self.verified()], expected_required_ids=["implementation"]))
        for expected in (["implementation", "omitted"], ["different"]):
            with self.subTest(expected=expected), self.assertRaises(ValueError):
                integration_ready([self.verified()], expected_required_ids=expected)

    def test_required_job_cannot_be_downgraded_to_optional(self):
        with self.assertRaises(ValueError):
            integration_ready([
                self.verified(),
                {"id": "required-review", "required": False, "state": "blocked"},
            ], expected_required_ids=["implementation", "required-review"])

    def test_bad_expected_plan_refused(self):
        for expected in ([], "", "implementation", ["implementation", "implementation"], [None]):
            with self.subTest(expected=expected), self.assertRaises(ValueError):
                integration_ready([self.verified()], expected_required_ids=expected)

    def test_malformed_result_structures_refused(self):
        for results in (None, "results", {}, [None], ["result"]):
            with self.subTest(results=results), self.assertRaises(ValueError):
                integration_ready(results)

    def test_malformed_manifest_and_digest_refused(self):
        for expected in (["file"], {5: "0" * 64}, {"": "0" * 64}, {".": "0" * 64},
                         {"file": "bad"}, {"file": 1}, {"file": "A" * 64}):
            with self.subTest(expected=expected), self.assertRaises(ValueError):
                verify_files(self.root, expected)

    def test_manifest_directory_and_windows_drive_paths_refused(self):
        (self.root / "directory").mkdir()
        for relative in ("directory", "C:file.py", "\\rooted.py", "C:\\outside.py"):
            with self.subTest(relative=relative), self.assertRaises(ValueError):
                verify_files(self.root, {relative: "0" * 64})

    def test_unlisted_files_are_explicitly_outside_hash_manifest(self):
        (self.root / "source.py").write_bytes(b"original")
        (self.root / "additional.py").write_bytes(b"not in manifest")
        self.assertTrue(verify_files(self.root, {"source.py": hashlib.sha256(b"original").hexdigest()}))


if __name__ == "__main__":
    unittest.main()
