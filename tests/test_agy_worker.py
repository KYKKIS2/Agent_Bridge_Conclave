"""Offline launcher-contract checks. These do not launch an agent."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SPEC = importlib.util.spec_from_file_location(
    "agy_worker", Path(__file__).resolve().parents[1] / "tools/agy_worker.py"
)
worker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(worker)


def capture(status="SUCCESS", conversation="fixture-conversation", usage=None):
    return json.dumps({
        "event": "result",
        "result": {
            "status": status, "conversation_id": conversation,
            "response": "fixture answer", "usage": usage,
        },
    }).encode()


class NativeWorkerContract(unittest.TestCase):
    def test_native_command_has_one_agent_protocol_and_no_permission_bypass(self):
        argv = worker.build_command(Path("agy.exe"), Path("settings.json"), "fixture-model", None, False, 120)
        self.assertIn("--input-format", argv)
        self.assertIn("--output-format", argv)
        self.assertIn("stream-json", argv)
        self.assertNotIn("--dangerously-skip-permissions", argv)
        self.assertNotIn("--continue", argv)
        self.assertNotIn("-p", argv)
        self.assertEqual(argv[argv.index("--mode") + 1], "plan")

    def test_resume_uses_only_explicit_native_identity(self):
        argv = worker.build_command(Path("agy.exe"), Path("settings.json"), "fixture-model", "original", True, 120)
        self.assertEqual(argv[argv.index("--conversation") + 1], "original")
        self.assertEqual(argv[argv.index("--mode") + 1], "accept-edits")

    def test_read_only_default_denies_agent_writes_shell_network_and_mcp(self):
        denied = worker.session_settings(False)["permissions"]["deny"]
        for action in ("write_file(*)", "command(*)", "read_url(*)", "execute_url(*)", "mcp(*)"):
            self.assertIn(action, denied)

    def test_edit_option_does_not_enable_shell_network_or_mcp(self):
        denied = worker.session_settings(True)["permissions"]["deny"]
        self.assertNotIn("write_file(*)", denied)
        self.assertIn("command(*)", denied)
        self.assertIn("mcp(*)", denied)

    def test_success_keeps_native_usage_without_fabrication(self):
        usage = {"input_tokens": 17, "output_tokens": 3}
        parsed = worker.parse_capture(capture(usage=usage))
        self.assertEqual(parsed["usage"], usage)
        self.assertEqual(parsed["native_status"], "SUCCESS")

    def test_missing_usage_is_unknown_not_zero(self):
        self.assertIsNone(worker.parse_capture(capture())["usage"])

    def test_non_success_is_not_rewritten_as_success(self):
        self.assertEqual(worker.parse_capture(capture(status="WAITING"))["native_status"], "WAITING")

    def test_missing_terminal_result_refused(self):
        with self.assertRaises(ValueError):
            worker.parse_capture(b'{"event":"init"}\n')

    def test_duplicate_terminal_results_refused(self):
        with self.assertRaises(ValueError):
            worker.parse_capture(capture() + b"\n" + capture())

    def test_resume_identity_mismatch_refused(self):
        with self.assertRaises(ValueError):
            worker.parse_capture(capture(conversation="different"), "original")

    def test_invalid_json_and_non_object_event_refused(self):
        for data in (b"not-json", b"[]"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                worker.parse_capture(data)

    def test_existing_receipt_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "intent.json"
            worker.write_json(path, {"original": True})
            with self.assertRaises(FileExistsError):
                worker.write_json(path, {"original": False})
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"original": True})


if __name__ == "__main__":
    unittest.main()
