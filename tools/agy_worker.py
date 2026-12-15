"""Call the unmodified Antigravity agent once, using its native headless protocol.

No provider proxy, credential reader, custom agent loop, or automatic retry.
Run artifacts contain task data and must stay outside the published source tree.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


MAX_CAPTURE_BYTES = 16 * 1024 * 1024
API_ENVIRONMENT = (
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GOOGLE_GENAI_USE_VERTEXAI",
    "GOOGLE_GENAI_USE_ENTERPRISE",
)


def discover_binary(explicit=None):
    """Resolve the actual agy binary, never the legacy gemini command."""
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    else:
        on_path = shutil.which("agy")
        if on_path:
            candidates.append(Path(on_path))
        if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
            candidates.append(Path(os.environ["LOCALAPPDATA"]) / "agy/bin/agy.exe")
        candidates.append(Path.home() / ".local/bin/agy")
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise ValueError("agy was not found. Supply --agy-path to the existing official CLI.")


def session_settings(allow_edits):
    denied = ["command(*)", "read_url(*)", "execute_url(*)", "mcp(*)"]
    if not allow_edits:
        denied.append("write_file(*)")
    return {"permissions": {"deny": denied}}


def build_command(binary, settings_path, model, conversation, allow_edits, timeout):
    argv = [
        str(binary),
        "--model", model,
        "--mode", "accept-edits" if allow_edits else "plan",
        "--settings", str(settings_path),
        "--disable-slash-commands",
        "--print-timeout", f"{timeout}s",
        "--input-format", "stream-json",
        "--output-format", "stream-json",
    ]
    if conversation:
        argv.extend(["--conversation", conversation])
    return argv


def parse_capture(raw, expected_conversation=None):
    """Accept one explicit native terminal result, never merely a process exit."""
    if len(raw) > MAX_CAPTURE_BYTES:
        raise ValueError("Native output exceeds the capture parsing limit.")
    events = [json.loads(line) for line in raw.splitlines() if line.strip()]
    if any(not isinstance(event, dict) for event in events):
        raise ValueError("Native event is not an object.")
    results = [event.get("result") for event in events if event.get("event") == "result"]
    if len(results) != 1 or not isinstance(results[0], dict):
        raise ValueError("Expected exactly one native result; reconcile, do not replay.")
    result = results[0]
    conversation = result.get("conversation_id")
    if not isinstance(conversation, str) or not conversation:
        raise ValueError("Native result is missing its conversation identity.")
    if expected_conversation and conversation != expected_conversation:
        raise ValueError("Native resume changed conversation; reconcile, do not replay.")
    tools = sorted({
        step["tool_name"]
        for event in events
        if isinstance(step := event.get("step_update"), dict)
        and step.get("step_type") == "tool"
        and isinstance(step.get("tool_name"), str)
    })
    return {
        "native_status": result.get("status"),
        "conversation_id": conversation,
        "response": result.get("response"),
        "usage": result.get("usage"),
        "usage_scope": "Native counters, potentially cumulative on resume; do not sum blindly.",
        "native_duration_seconds": result.get("duration_seconds"),
        "native_num_turns": result.get("num_turns"),
        "event_count": len(events),
        "tool_names": tools,
    }


def write_json(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2)
        handle.write("\n")


def run_worker(args):
    if args.timeout_seconds < 1:
        raise ValueError("--timeout-seconds must be positive.")
    if any(os.environ.get(name) for name in API_ENVIRONMENT):
        raise ValueError("API/Vertex environment override present; subscription test refused.")
    binary = discover_binary(args.agy_path)
    workspace = args.workspace.resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError("--workspace must be a directory.")
    prompt = args.prompt_file.read_text(encoding="utf-8")
    if not prompt.strip():
        raise ValueError("The prompt file is empty.")
    output = args.output_dir.resolve()
    if output == workspace or workspace in output.parents:
        raise ValueError("Store private run artifacts outside the worker workspace.")
    output.mkdir(parents=True, exist_ok=False)
    settings_path = output / "session-settings.json"
    write_json(settings_path, session_settings(args.allow_workspace_edits))
    argv = build_command(
        binary, settings_path, args.model, args.conversation,
        args.allow_workspace_edits, args.timeout_seconds,
    )
    write_json(output / "intent.json", {
        "schema_version": 1,
        "binary": str(binary),
        "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "workspace": str(workspace),
        "model": args.model,
        "conversation": args.conversation,
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "mode": "accept-edits" if args.allow_workspace_edits else "plan",
        "automatic_retries": 0,
    })
    receipt = {"schema_version": 1, "state": "not-started", "output_dir": str(output)}
    with (output / "stdout.jsonl").open("xb") as stdout, (output / "stderr.log").open("xb") as stderr:
        process = subprocess.Popen(
            argv, cwd=workspace, stdin=subprocess.PIPE, stdout=stdout, stderr=stderr,
            shell=False,
        )
        write_json(output / "process.json", {"pid": process.pid})
        message = json.dumps({"event": "user", "message": {"content": prompt}}) + "\n"
        print(f"Native agy started; private receipts: {output}", file=sys.stderr, flush=True)
        try:
            process.communicate(message.encode("utf-8"), timeout=args.timeout_seconds + 30)
            receipt["process_exit_code"] = process.returncode
            receipt["state"] = "process-exited"
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            process.kill()
            process.wait()
            receipt["process_exit_code"] = process.returncode
            receipt["state"] = "unknown"
            receipt["reason"] = "Local wait interrupted. Reconcile this run; do not resubmit."
    if receipt["state"] == "process-exited":
        try:
            capture = output / "stdout.jsonl"
            if capture.stat().st_size > MAX_CAPTURE_BYTES:
                raise ValueError("Native output exceeds the capture parsing limit.")
            receipt.update(parse_capture(capture.read_bytes(), args.conversation))
            receipt["state"] = (
                "completed"
                if receipt["process_exit_code"] == 0 and receipt["native_status"] == "SUCCESS"
                else "native-failure"
            )
        except (ValueError, UnicodeDecodeError) as error:
            receipt["state"] = "unknown"
            receipt["reason"] = str(error)
    write_json(output / "receipt.json", receipt)
    print(json.dumps(receipt, indent=2, ensure_ascii=True))
    return 0 if receipt["state"] == "completed" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--prompt-file", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True, help="New private directory, outside workspace.")
    parser.add_argument("--model", required=True, help="Exact slug discovered with agy models.")
    parser.add_argument("--conversation", help="Explicit native conversation ID; never implicit --continue.")
    parser.add_argument("--agy-path", type=Path)
    parser.add_argument("--allow-workspace-edits", action="store_true")
    parser.add_argument("--timeout-seconds", type=int, default=180)
    args = parser.parse_args()
    try:
        return run_worker(args)
    except (OSError, ValueError) as error:
        print(f"Worker invocation refused or could not start: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
