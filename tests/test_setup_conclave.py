"""Offline setup contracts using disposable repos/configs, never real sign-ins."""

import importlib.util
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock


MODULE_PATH = Path(__file__).resolve().parents[1] / "tools/setup_conclave.py"
REQUIRED_ASSETS = (
    ".opencode/skills/agent-conclave/SKILL.md",
    "docs/global-guidance.md",
    "tools/agy_worker.py",
)


def tree_snapshot(root):
    """Include bytes and write metadata, but never follow a fixture symlink."""
    if not root.exists():
        return None
    result = {}
    for path in sorted(root.rglob("*")):
        info = path.lstat()
        identity = (stat.S_IMODE(info.st_mode), info.st_size, info.st_mtime_ns)
        if path.is_symlink():
            contents = ("symlink", os.readlink(path))
        elif path.is_file():
            contents = ("file", path.read_bytes())
        else:
            contents = ("directory",)
        result[path.relative_to(root).as_posix()] = (identity, contents)
    return result


class SetupFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # A missing implementation is an execution blocker, not a skipped pass.
        spec = importlib.util.spec_from_file_location("setup_conclave_contract", MODULE_PATH)
        cls.setup = importlib.util.module_from_spec(spec)
        with mock.patch("socket.socket", side_effect=AssertionError("network forbidden")), \
                mock.patch("subprocess.Popen", side_effect=AssertionError("process launch forbidden")):
            spec.loader.exec_module(cls.setup)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="conclave-setup-contract-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.repo = self.make_repo("Checkout école Ω 漢字 with spaces")
        self.config = self.root / "Config 配置 with spaces"
        self.backups = self.root / "Private backups Ω"
        # Even an accidental environment-based lookup remains in this fixture.
        fake_home = self.root / "Unused fake home"
        environment = {
            key: str(fake_home / key)
            for key in (
                "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
                "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME",
                "XDG_CACHE_HOME",
            )
        }
        patches = (
            mock.patch.dict(os.environ, environment),
            mock.patch("socket.socket", side_effect=AssertionError("network forbidden")),
            mock.patch("subprocess.Popen", side_effect=AssertionError("process launch forbidden")),
        )
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    def make_repo(self, name):
        repo = self.root / name
        for relative in REQUIRED_ASSETS:
            asset = repo / relative
            asset.parent.mkdir(parents=True, exist_ok=True)
            asset.write_text("# Inert fixture asset only\n", encoding="utf-8")
        return repo

    def expected_paths(self, repo=None):
        repo = self.repo if repo is None else repo
        return (
            (repo / ".opencode/skills").resolve(),
            (repo / "docs/global-guidance.md").resolve(),
        )

    def registered_document(self, repo=None):
        skills, instructions = self.expected_paths(repo)
        return {"skills": [str(skills)], "instructions": [str(instructions)]}

    def write_config(self, text, name="opencode.jsonc"):
        self.config.mkdir(parents=True, exist_ok=True)
        path = self.config / name
        path.write_bytes(text.encode("utf-8"))
        return path

    def assert_paths(self, document, repo=None):
        skills, instructions = self.expected_paths(repo)
        for key, expected in (("skills", skills), ("instructions", instructions)):
            self.assertIsInstance(document[key], list)
            self.assertTrue(all(isinstance(value, str) for value in document[key]))
            matches = [
                value for value in document[key]
                if Path(value).is_absolute() and Path(value).resolve() == expected
            ]
            self.assertEqual(len(matches), 1, (key, document[key]))

    def assert_install_result(self, result, path, *, changed, backup):
        self.assertIsInstance(result, dict)
        self.assertIs(result["changed"], changed)
        self.assertIs(result["registered"], True)
        self.assertIs(result["providers_verified"], False)
        self.assertIsInstance(result["config_file"], str)
        self.assertEqual(Path(result["config_file"]).resolve(), path.resolve())
        if backup:
            self.assertIsInstance(result["backup_file"], str)
            backup_path = Path(result["backup_file"])
            self.assertTrue(backup_path.is_file())
            self.assertIn(self.backups.resolve(), backup_path.resolve().parents)
            if os.name != "nt":
                self.assertEqual(stat.S_IMODE(backup_path.stat().st_mode) & 0o077, 0)
            return backup_path
        self.assertIsNone(result["backup_file"])
        return None

    def assert_install_refused_without_writes(self):
        before = tree_snapshot(self.root)
        # The frozen API does not prescribe a particular refusal exception type.
        with self.assertRaises(Exception):
            self.setup.install_registration(
                self.repo, self.config, backup_dir=self.backups
            )
        self.assertEqual(tree_snapshot(self.root), before)


class JsoncContracts(SetupFixture):
    def test_required_asset_constant_matches_the_frozen_contract(self):
        self.assertEqual(self.setup.REQUIRED_ASSETS, REQUIRED_ASSETS)

    def test_bom_line_block_comments_and_trailing_commas(self):
        text = '\ufeff{\r\n// line comment\r\n"a": [1, 2,], /* block */ "b": {},\r\n}'
        self.assertEqual(self.setup.parse_jsonc(text), {"a": [1, 2], "b": {}})

    def test_strings_urls_escapes_and_nested_names_are_not_comments_or_targets(self):
        text = r'''{
            "url": "https://example.invalid/a//b?x=/*literal*/",
            "escaped": "backslash \\ and \"quoted\" // /* still text */",
            "nested": {
                "skills": ["leave nested skills"],
                "instructions": ["leave nested instructions"],
            },
            "items": [{"note": "literal }, and ],",},],
        }'''
        parsed = self.setup.parse_jsonc(text)
        self.assertEqual(parsed["url"], "https://example.invalid/a//b?x=/*literal*/")
        self.assertEqual(parsed["escaped"], 'backslash \\ and "quoted" // /* still text */')
        self.assertEqual(parsed["nested"]["skills"], ["leave nested skills"])
        self.assertEqual(parsed["items"], [{"note": "literal }, and ],"}])

    def test_malformed_json_and_unterminated_comments_are_refused(self):
        invalid = (
            "", "/* only a comment */", '{"x":', '{"x":1,,}',
            '{"x":"unfinished}', '{"x":1} trailing', '{"x":1} /* unfinished',
            '{"x":tr/* cannot join tokens */ue}',
            '{"x":1/* cannot join numbers */2}',
        )
        for text in invalid:
            with self.subTest(text=text), self.assertRaises(Exception):
                self.setup.parse_jsonc(text)

    def test_non_object_roots_are_refused(self):
        for text in ("[]", "[{}]", "null", "true", "3", '"object-looking {}"'):
            with self.subTest(text=text), self.assertRaises(Exception):
                self.setup.parse_jsonc(text)

    def test_duplicate_keys_at_any_depth_including_escaped_keys_are_refused(self):
        for text in (
            '{"skills": [], "skills": []}',
            r'{"skills": [], "\u0073kills": []}',
            '{"nested": {"x": 1, "x": 2}}',
            '{"items": [{"x": 1, "x": 2}]}',
        ):
            with self.subTest(text=text), self.assertRaises(Exception):
                self.setup.parse_jsonc(text)

    def test_non_json_numeric_constants_are_refused(self):
        for constant in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(constant=constant), self.assertRaises(Exception):
                self.setup.parse_jsonc('{"value":' + constant + "}")


class RegistrationTextContracts(SetupFixture):
    def test_empty_object_gets_only_the_two_registration_keys(self):
        rendered = self.setup.registration_text("{}", self.repo)
        parsed = self.setup.parse_jsonc(rendered)
        self.assertEqual(set(parsed), {"skills", "instructions"})
        self.assert_paths(parsed)

    def test_appends_absolute_unicode_paths_and_preserves_existing_entry_order(self):
        original = {
            "skills": ["./existing skills", "C:/fixture-only/other skills"],
            "instructions": ["AGENTS.md", "notes Ω.md"],
        }
        parsed = self.setup.parse_jsonc(self.setup.registration_text(
            json.dumps(original, ensure_ascii=False), self.repo
        ))
        self.assertEqual(parsed["skills"][:-1], original["skills"])
        self.assertEqual(parsed["instructions"][:-1], original["instructions"])
        self.assert_paths(parsed)

    def test_comments_nested_arrays_and_unrelated_settings_survive(self):
        text = r'''{
  // Keep this top-level comment Ω.
  "model": "fixture-provider/fixture-model",
  "provider": {"fixture-provider": {
    "options": {"baseURL": "https://example.invalid/v1//path?x=/*text*/"}
  }},
  "permission": {"edit": "deny", "read": "ask"},
  "auth": {"fixture": "not-a-credential"},
  "billing": {"fixtureOnly": true, "additionalUsage": false},
  "nested": {"skills": ["nested only"], "instructions": ["nested only"]},
  "skills": [
    "old skill", // Keep skills comment.
  ],
  /* Keep instructions comment. */
  "instructions": ["old guide",],
  "escaped": "a \"quote\" and \\ slash // not a comment",
}'''
        original = self.setup.parse_jsonc(text)
        rendered = self.setup.registration_text(text, self.repo)
        parsed = self.setup.parse_jsonc(rendered)
        for comment in (
            "// Keep this top-level comment Ω.",
            "// Keep skills comment.",
            "/* Keep instructions comment. */",
        ):
            self.assertIn(comment, rendered)
        for key in set(original) - {"skills", "instructions"}:
            self.assertEqual(parsed[key], original[key], key)
        self.assertEqual(parsed["skills"][:-1], original["skills"])
        self.assertEqual(parsed["instructions"][:-1], original["instructions"])
        self.assert_paths(parsed)

    def test_missing_top_level_arrays_do_not_modify_nested_names(self):
        nested = {"skills": ["nested skill"], "instructions": ["nested guide"]}
        text = json.dumps({"extension": nested, "label": "skills instructions"})
        parsed = self.setup.parse_jsonc(self.setup.registration_text(text, self.repo))
        self.assertEqual(parsed["extension"], nested)
        self.assert_paths(parsed)

    def test_partial_registration_adds_only_the_missing_entry(self):
        complete = self.registered_document()
        for present in ("skills", "instructions"):
            with self.subTest(present=present):
                original = {present: complete[present], "model": "fixture/model"}
                parsed = self.setup.parse_jsonc(self.setup.registration_text(
                    json.dumps(original), self.repo
                ))
                self.assertEqual(parsed[present], original[present])
                self.assertEqual(parsed["model"], original["model"])
                self.assert_paths(parsed)

    def test_already_registered_crlf_bom_comments_are_byte_identical(self):
        skills, instructions = self.expected_paths()
        text = (
            '\ufeff{\r\n  // Keep exact no-op bytes Ω.\r\n'
            '  "skills": [' + json.dumps(str(skills)) + ',],\r\n'
            '  "instructions": [' + json.dumps(str(instructions)) + ',],\r\n'
            '  "model": "fixture/model", /* keep */\r\n}\r\n'
        )
        self.assertEqual(self.setup.registration_text(text, self.repo), text)

    def test_changed_text_is_byte_identical_on_second_registration(self):
        text = '{/* keep */"instructions":["existing guide"],"skills":[],}'
        first = self.setup.registration_text(text, self.repo)
        second = self.setup.registration_text(first, self.repo)
        self.assertEqual(second, first)
        self.assert_paths(self.setup.parse_jsonc(second))

    def test_empty_existing_target_arrays_and_their_comments_survive(self):
        text = '{"skills":[/* skills empty */],"instructions":[// guide empty\n],}'
        rendered = self.setup.registration_text(text, self.repo)
        self.assertIn("/* skills empty */", rendered)
        self.assertIn("// guide empty", rendered)
        self.assert_paths(self.setup.parse_jsonc(rendered))

    def test_wrong_target_types_or_non_string_array_members_are_refused(self):
        for key in ("skills", "instructions"):
            for value in (None, "", 1, True, {}, [None], [1], [True], [{}], ["ok", []]):
                with self.subTest(key=key, value=value), self.assertRaises(Exception):
                    self.setup.registration_text(json.dumps({key: value}), self.repo)

    def test_invalid_or_duplicate_documents_are_not_silently_replaced(self):
        for text in ('{"model":', "[]", '{"skills": [], "skills": []}'):
            with self.subTest(text=text), self.assertRaises(Exception):
                self.setup.registration_text(text, self.repo)


class InstallRegistrationContracts(SetupFixture):
    def test_new_config_is_jsonc_with_schema_registration_and_no_provider_claim(self):
        result = self.setup.install_registration(
            self.repo, self.config, backup_dir=self.backups
        )
        path = self.config / "opencode.jsonc"
        self.assert_install_result(result, path, changed=True, backup=False)
        parsed = self.setup.parse_jsonc(path.read_text(encoding="utf-8"))
        self.assertEqual(set(parsed), {"$schema", "skills", "instructions"})
        self.assertIsInstance(parsed["$schema"], str)
        self.assertTrue(parsed["$schema"])
        self.assert_paths(parsed)
        self.assertFalse((self.config / "opencode.json").exists())
        self.assertFalse(self.backups.exists())

    def test_existing_json_and_jsonc_are_used_without_creating_the_alternative(self):
        for name in ("opencode.json", "opencode.jsonc"):
            with self.subTest(name=name):
                self.config = self.root / ("Config for " + name)
                self.backups = self.root / ("Backups for " + name)
                path = self.write_config('{"model":"fixture/model"}', name)
                original = path.read_bytes()
                result = self.setup.install_registration(
                    self.repo, self.config, backup_dir=self.backups
                )
                backup = self.assert_install_result(result, path, changed=True, backup=True)
                self.assertEqual(backup.read_bytes(), original)
                parsed = self.setup.parse_jsonc(path.read_text(encoding="utf-8"))
                self.assertEqual(parsed["model"], "fixture/model")
                self.assert_paths(parsed)
                alternative = "opencode.jsonc" if name.endswith(".json") else "opencode.json"
                self.assertFalse((self.config / alternative).exists())

    def test_changed_existing_file_backup_is_exact_original_bom_crlf_unicode_bytes(self):
        text = '\ufeff{\r\n// Preserve original Ω 漢字.\r\n"skills": [],\r\n}\r\n'
        path = self.write_config(text)
        original = path.read_bytes()
        result = self.setup.install_registration(
            self.repo, self.config, backup_dir=self.backups
        )
        backup = self.assert_install_result(result, path, changed=True, backup=True)
        self.assertEqual(backup.read_bytes(), original)
        rendered = path.read_bytes().decode("utf-8")
        self.assertIn("// Preserve original Ω 漢字.", rendered)
        self.assert_paths(self.setup.parse_jsonc(rendered))

    def test_noop_preserves_file_bytes_metadata_and_creates_no_backup(self):
        text = json.dumps(self.registered_document(), ensure_ascii=False, indent=3)
        path = self.write_config("\ufeff// Keep bytes exactly Ω.\r\n" + text + "\r\n")
        before = tree_snapshot(self.root)
        result = self.setup.install_registration(
            self.repo, self.config, backup_dir=self.backups
        )
        self.assert_install_result(result, path, changed=False, backup=False)
        self.assertEqual(tree_snapshot(self.root), before)

    def test_second_install_is_noop_without_another_backup(self):
        path = self.write_config('{// retain\n"model":"fixture/model",}')
        first = self.setup.install_registration(
            self.repo, self.config, backup_dir=self.backups
        )
        self.assert_install_result(first, path, changed=True, backup=True)
        before = tree_snapshot(self.root)
        second = self.setup.install_registration(
            self.repo, self.config, backup_dir=self.backups
        )
        self.assert_install_result(second, path, changed=False, backup=False)
        self.assertEqual(tree_snapshot(self.root), before)

    def test_two_distinct_changes_never_overwrite_an_existing_backup(self):
        self.backups.mkdir()
        sentinel = self.backups / "opencode.jsonc.bak"
        sentinel.write_bytes(b"Pre-existing unrelated backup; preserve verbatim.")
        path = self.write_config('{"model":"fixture/first"}')
        original_first = path.read_bytes()
        first = self.setup.install_registration(
            self.repo, self.config, backup_dir=self.backups
        )
        backup_first = self.assert_install_result(first, path, changed=True, backup=True)
        original_second = b'{/* distinct original */"model":"fixture/second"}\r\n'
        path.write_bytes(original_second)
        second = self.setup.install_registration(
            self.repo, self.config, backup_dir=self.backups
        )
        backup_second = self.assert_install_result(second, path, changed=True, backup=True)
        self.assertNotEqual(backup_first.resolve(), backup_second.resolve())
        self.assertEqual(backup_first.read_bytes(), original_first)
        self.assertEqual(backup_second.read_bytes(), original_second)
        self.assertEqual(
            sentinel.read_bytes(), b"Pre-existing unrelated backup; preserve verbatim."
        )

    def test_both_config_names_are_refused_without_backups_or_modifications(self):
        self.write_config('{"fixture":"json"}', "opencode.json")
        self.write_config('{"fixture":"jsonc"}', "opencode.jsonc")
        self.assert_install_refused_without_writes()

    def test_malformed_documents_are_refused_before_any_file_or_backup_change(self):
        for index, text in enumerate((
            "", '{"model":', "[]", '{"skills":[],"skills":[]}',
            '{"instructions":[false]}', '{"skills":null}',
        )):
            with self.subTest(text=text):
                self.config = self.root / ("Invalid document " + str(index))
                self.write_config(text)
                self.assert_install_refused_without_writes()

    def test_missing_each_required_asset_is_refused_before_creating_config(self):
        for index, relative in enumerate(REQUIRED_ASSETS):
            with self.subTest(asset=relative):
                self.repo = self.make_repo("Incomplete checkout " + str(index))
                (self.repo / relative).unlink()
                self.config = self.root / ("Uncreated config " + str(index))
                self.assert_install_refused_without_writes()
                self.assertFalse(self.config.exists())

    def test_missing_asset_also_preserves_an_existing_config_verbatim(self):
        self.write_config('{"model":"fixture/untouched"}')
        (self.repo / "tools/agy_worker.py").unlink()
        self.assert_install_refused_without_writes()

    def test_nonregular_config_directories_are_refused_without_changes(self):
        for name in ("opencode.json", "opencode.jsonc"):
            with self.subTest(name=name):
                self.config = self.root / ("Nonregular " + name)
                (self.config / name).mkdir(parents=True)
                self.assert_install_refused_without_writes()

    def test_symlink_config_is_refused_even_when_its_target_is_valid(self):
        target = self.root / "Untouched symlink target.json"
        target.write_text('{"model":"fixture/untouched"}', encoding="utf-8")
        self.config.mkdir()
        path = self.config / "opencode.jsonc"
        try:
            path.symlink_to(target)
        except (OSError, NotImplementedError) as error:
            self.skipTest("Platform cannot create fixture symlinks: " + type(error).__name__)
        self.assert_install_refused_without_writes()
        self.assertTrue(path.is_symlink())

    def test_dangling_symlink_is_not_treated_as_an_absent_config(self):
        self.config.mkdir()
        path = self.config / "opencode.json"
        target = self.root / "Must remain absent.json"
        try:
            path.symlink_to(target)
        except (OSError, NotImplementedError) as error:
            self.skipTest("Platform cannot create fixture symlinks: " + type(error).__name__)
        self.assert_install_refused_without_writes()
        self.assertFalse(target.exists())
        self.assertTrue(path.is_symlink())

    def test_relocated_checkout_registers_its_own_paths_in_an_independent_config(self):
        first_repo = self.repo
        self.setup.install_registration(first_repo, self.config, backup_dir=self.backups)
        first_snapshot = tree_snapshot(self.config)
        second_repo = self.make_repo("Relocated checkout 新 Ω")
        second_config = self.root / "Independent relocated config"
        result = self.setup.install_registration(
            second_repo, second_config, backup_dir=self.root / "Unused second backups"
        )
        self.assertIs(result["providers_verified"], False)
        second = self.setup.parse_jsonc(
            (second_config / "opencode.jsonc").read_text(encoding="utf-8")
        )
        self.assert_paths(second, second_repo)
        first_paths = {str(path) for path in self.expected_paths(first_repo)}
        self.assertFalse(first_paths.intersection(second["skills"] + second["instructions"]))
        self.assertEqual(tree_snapshot(self.config), first_snapshot)


class CheckRegistrationContracts(SetupFixture):
    def test_missing_config_directory_is_not_created_and_is_not_registered(self):
        before = tree_snapshot(self.root)
        result = self.setup.check_registration(self.repo, self.config)
        self.assertIs(result["registered"], False)
        self.assertIs(result["providers_verified"], False)
        self.assertIn("config_file", result)
        self.assertFalse(self.config.exists())
        self.assertEqual(tree_snapshot(self.root), before)

    def test_existing_empty_config_directory_stays_empty_and_unregistered(self):
        self.config.mkdir()
        before = tree_snapshot(self.root)
        result = self.setup.check_registration(self.repo, self.config)
        self.assertIs(result["registered"], False)
        self.assertIs(result["providers_verified"], False)
        self.assertEqual(tree_snapshot(self.root), before)

    def test_complete_registration_is_detected_without_touching_any_files(self):
        path = self.write_config(
            "// read-only fixture Ω\n" + json.dumps(self.registered_document())
        )
        before = tree_snapshot(self.root)
        result = self.setup.check_registration(self.repo, self.config)
        self.assertIs(result["registered"], True)
        self.assertIs(result["providers_verified"], False)
        self.assertEqual(Path(result["config_file"]).resolve(), path.resolve())
        self.assertEqual(tree_snapshot(self.root), before)

    def test_partial_or_nested_only_registration_is_not_mistaken_for_complete(self):
        complete = self.registered_document()
        for index, document in enumerate((
            {"skills": complete["skills"]},
            {"instructions": complete["instructions"]},
            {"extension": complete},
            {"skills": ["./other skills"], "instructions": ["./other guide"]},
        )):
            with self.subTest(document=document):
                self.config = self.root / ("Partial config " + str(index))
                self.write_config(json.dumps(document))
                before = tree_snapshot(self.root)
                result = self.setup.check_registration(self.repo, self.config)
                self.assertIs(result["registered"], False)
                self.assertIs(result["providers_verified"], False)
                self.assertEqual(tree_snapshot(self.root), before)

    def test_registration_for_another_checkout_does_not_verify_this_checkout(self):
        other_repo = self.make_repo("Other checkout")
        self.write_config(json.dumps(self.registered_document(other_repo)))
        before = tree_snapshot(self.root)
        result = self.setup.check_registration(self.repo, self.config)
        self.assertIs(result["registered"], False)
        self.assertIs(result["providers_verified"], False)
        self.assertEqual(tree_snapshot(self.root), before)


class StrictSetupFollowupContracts(SetupFixture):
    """New regressions only; keep the original 36-method evidence separate."""

    def test_new_empty_object_comma_is_invalid(self):
        for text in ("{,}", "{ /* empty object */ , // no member\n}"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.setup.parse_jsonc(text)

    def test_new_empty_array_comma_is_invalid(self):
        for text in ('{"x":[,]}', '{"x":[ /* no element */ , ]}'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.setup.parse_jsonc(text)

    def test_new_existing_setup_lock_is_preserved_and_refused(self):
        self.write_config('{"model":"fixture/original-lock-test"}')
        lock = self.config / ".agent-conclave-setup.lock"
        lock.write_bytes(b"fixture-other-setup-owns-this-lock\n")
        before = tree_snapshot(self.root)
        with self.assertRaises(ValueError):
            self.setup.install_registration(
                self.repo, self.config, backup_dir=self.backups
            )
        self.assertEqual(tree_snapshot(self.root), before)
        self.assertEqual(lock.read_bytes(), b"fixture-other-setup-owns-this-lock\n")
        self.assertFalse(self.backups.exists())

    def test_new_edit_during_backup_is_not_overwritten(self):
        path = self.write_config('{"model":"fixture/before-backup"}')
        original = path.read_bytes()
        competing = b'{"model":"fixture/concurrent-backup","permission":{"edit":"deny"}}\n'
        real_fsync = os.fsync
        interleaving = {"fired": False}

        def finish_backup_then_external_edit(descriptor):
            real_fsync(descriptor)
            if not interleaving["fired"]:
                interleaving["fired"] = True
                path.write_bytes(competing)

        with mock.patch.object(
            self.setup.os, "fsync", side_effect=finish_backup_then_external_edit
        ):
            with self.assertRaises(ValueError):
                self.setup.install_registration(
                    self.repo, self.config, backup_dir=self.backups
                )
        self.assertTrue(interleaving["fired"], "The backup interleaving did not execute.")
        self.assertEqual(path.read_bytes(), competing)
        saved = list(self.backups.glob("*.bak"))
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].read_bytes(), original)
        self.assertFalse((self.config / ".agent-conclave-setup.lock").exists())
        self.assertEqual(list(self.config.glob(".agent-conclave-*.tmp")), [])

    @unittest.expectedFailure
    def test_new_edit_at_replacement_boundary_is_not_overwritten(self):
        # Deliberately retain this exact adversarial assertion: portable os.replace
        # is NOT compare-and-swap against noncooperating editors. This is a known
        # unsupported-boundary probe, not a passed preservation guarantee.
        # See docs/setup.md; finish concurrent config editing before installation.
        path = self.write_config('{"model":"fixture/before-replacement"}')
        competing = b'{"model":"fixture/concurrent-replacement","permission":{"read":"deny"}}\n'
        real_replace = os.replace
        interleaving = {"fired": False}

        def external_edit_then_replace(source, destination):
            if Path(destination) == path:
                interleaving["fired"] = True
                path.write_bytes(competing)
            return real_replace(source, destination)

        failure = None
        with mock.patch.object(
            self.setup.os, "replace", side_effect=external_edit_then_replace
        ):
            try:
                self.setup.install_registration(
                    self.repo, self.config, backup_dir=self.backups
                )
            except Exception as error:
                failure = error
        self.assertTrue(interleaving["fired"], "The replacement interleaving did not execute.")
        self.assertEqual(
            path.read_bytes(), competing,
            "An external edit after the last snapshot must not be overwritten.",
        )
        self.assertIsNotNone(failure, "A concurrent replacement must be visibly refused.")

    def test_new_default_backup_stays_private_outside_checkout(self):
        path = self.write_config('{"model":"fixture/default-backup"}')
        original = path.read_bytes()
        repo_before = tree_snapshot(self.repo)
        result = self.setup.install_registration(self.repo, self.config)
        self.assertIs(result["changed"], True)
        self.assertIs(result["registered"], True)
        self.assertIs(result["providers_verified"], False)
        self.assertEqual(Path(result["config_file"]).resolve(), path.resolve())
        self.assertIsInstance(result["backup_file"], str)
        backup = Path(result["backup_file"]).resolve()
        self.assertIn(self.root.resolve(), backup.parents)
        self.assertNotIn(self.repo.resolve(), backup.parents)
        self.assertEqual(backup.read_bytes(), original)
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(backup.stat().st_mode) & 0o077, 0)
        self.assertEqual(tree_snapshot(self.repo), repo_before)
        self.assert_paths(self.setup.parse_jsonc(path.read_text(encoding="utf-8")))

    def test_new_backup_directory_inside_checkout_is_refused(self):
        self.write_config('{"model":"fixture/keep-private-backups-out"}')
        forbidden = self.repo / "must remain absent" / "private backups"
        before = tree_snapshot(self.root)
        with self.assertRaises(ValueError):
            self.setup.install_registration(
                self.repo, self.config, backup_dir=forbidden
            )
        self.assertEqual(tree_snapshot(self.root), before)
        self.assertFalse(forbidden.exists())


if __name__ == "__main__":
    unittest.main()
