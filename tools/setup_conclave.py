"""Register this checkout in OpenCode without installing dependencies or signing in.

The default is read-only. --install adds only skills/instructions, keeps JSONC
comments, backs up an existing changed document privately, and is idempotent.
Provider authentication and runtime verification remain native agent/user steps.
"""

import argparse
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import uuid
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_ASSETS = (
    ".opencode/skills/agent-conclave/SKILL.md",
    "docs/global-guidance.md",
    "tools/agy_worker.py",
)


@dataclass(frozen=True)
class Token:
    raw: str
    start: int
    end: int


def _tokens(text):
    tokens = []
    index = 1 if text.startswith("\ufeff") else 0
    decoder = json.JSONDecoder()
    while index < len(text):
        character = text[index]
        if character in " \t\r\n":
            index += 1
        elif text.startswith("//", index):
            newline = re.search(r"[\r\n]", text[index:])
            index = index + newline.start() if newline else len(text)
        elif text.startswith("/*", index):
            end = text.find("*/", index + 2)
            if end < 0:
                raise ValueError("Unterminated JSONC comment; configuration was not changed.")
            index = end + 2
        elif character == '"':
            try:
                _, end = decoder.raw_decode(text, index)
            except json.JSONDecodeError:
                raise ValueError("Invalid JSONC string; configuration was not changed.") from None
            tokens.append(Token(text[index:end], index, end))
            index = end
        elif character in "{}[]:,":
            tokens.append(Token(character, index, index + 1))
            index += 1
        else:
            end = index + 1
            while end < len(text) and text[end] not in ' \t\r\n{}[]:,"':
                if text.startswith(("//", "/*"), end):
                    break
                end += 1
            tokens.append(Token(text[index:end], index, end))
            index = end
    return tokens


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON property; refusing an ambiguous configuration.")
        result[key] = value
    return result


def _invalid_constant(_):
    raise ValueError("Non-JSON numeric constant; configuration was not changed.")


def _parse(text):
    if not isinstance(text, str):
        raise ValueError("Expected UTF-8 JSON/JSONC text.")
    tokens = _tokens(text)
    normalized = " ".join(
        token.raw for index, token in enumerate(tokens)
        if not (token.raw == "," and 0 < index < len(tokens) - 1
                and tokens[index + 1].raw in ("}", "]")
                and tokens[index - 1].raw not in ("{", "[", ",", ":"))
    )
    try:
        document = json.loads(normalized, object_pairs_hook=_unique_pairs, parse_constant=_invalid_constant)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON/JSONC configuration; no values were changed.") from None
    if not isinstance(document, dict):
        raise ValueError("The OpenCode configuration must be an object.")
    return document, tokens


def parse_jsonc(text):
    return _parse(text)[0]


def _root_spans(tokens):
    spans = {}
    index = 1
    while tokens[index].raw != "}":
        key = json.loads(tokens[index].raw)
        start = index + 2
        end = start
        if tokens[start].raw in ("{", "["):
            depth = 1
            while depth:
                end += 1
                if tokens[end].raw in ("{", "["):
                    depth += 1
                elif tokens[end].raw in ("}", "]"):
                    depth -= 1
        spans[key] = (start, end)
        index = end + 1
        if tokens[index].raw == ",":
            index += 1
    return spans


def _same_path(value, expected):
    if "://" in value or "{" in value:
        return False
    try:
        candidate = Path(value).expanduser()
        return candidate.is_absolute() and os.path.normcase(str(candidate.resolve())) == os.path.normcase(str(expected))
    except (OSError, RuntimeError, ValueError):
        return False


def registration_text(text, repo):
    """Insert only registration entries; all original characters are retained."""
    repo = Path(repo).resolve()
    document, tokens = _parse(text)
    spans = _root_spans(tokens)
    entries = {
        "skills": repo / ".opencode/skills",
        "instructions": repo / "docs/global-guidance.md",
    }
    inserts = defaultdict(list)
    missing = []
    expected = dict(document)
    newline = "\r\n" if "\r\n" in text else "\n"
    for key, path in entries.items():
        if key not in document:
            missing.append((key, path.as_posix()))
            expected[key] = [path.as_posix()]
            continue
        values = document[key]
        if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
            raise ValueError("Existing skills/instructions must be arrays of strings; refusing to replace them.")
        if any(_same_path(value, path) for value in values):
            continue
        start, end = spans[key]
        trailing = tokens[end - 1].raw == ","
        if values and not trailing:
            inserts[tokens[end - 1].end].append(",")
        inserts[tokens[end].start].append(
            newline + "    " + json.dumps(path.as_posix()) + ("," if trailing else "") + newline + "  "
        )
        expected[key] = values + [path.as_posix()]
    if missing:
        trailing = tokens[-2].raw == ","
        if document and not trailing:
            inserts[tokens[-2].end].append(",")
        fields = [
            "  " + json.dumps(key) + ": [" + newline + "    " + json.dumps(value) + newline + "  ]"
            for key, value in missing
        ]
        inserts[tokens[-1].start].append(newline + ("," + newline).join(fields)
                                         + ("," if trailing else "") + newline)
    result = text
    for position in sorted(inserts, reverse=True):
        result = result[:position] + "".join(inserts[position]) + result[position:]
    if parse_jsonc(result) != expected:
        raise ValueError("Registration validation failed; configuration was not changed.")
    return result


def _assets(repo):
    repo = Path(repo).resolve(strict=True)
    if not repo.is_dir() or any(not (repo / name).is_file() for name in REQUIRED_ASSETS):
        raise ValueError("Required checkout assets are missing; use the complete repository.")
    return repo


def _config_file(config_dir):
    candidates = [config_dir / "opencode.json", config_dir / "opencode.jsonc"]
    if any(path.is_symlink() for path in candidates):
        raise ValueError("A configuration symlink needs explicit manual review; no file was changed.")
    existing = [path for path in candidates if path.exists()]
    if len(existing) > 1:
        raise ValueError("Both opencode.json and opencode.jsonc exist; have the agent identify the active file before editing.")
    path = existing[0] if existing else candidates[1]
    if path.exists() and not path.is_file():
        raise ValueError("The configuration target is not a regular file.")
    return path


def _snapshot(path):
    if path.is_symlink():
        raise ValueError("The configuration target became a symlink; stopped without replacing it.")
    return path.read_bytes() if path.exists() else None


def _text(data):
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Configuration is not UTF-8; have the agent review it manually.") from None


def check_registration(repo, config_dir):
    repo = _assets(repo)
    path = _config_file(Path(config_dir).expanduser().resolve())
    data = _snapshot(path)
    registered = data is not None and registration_text(_text(data), repo) == _text(data)
    return {"registered": registered, "config_file": str(path), "providers_verified": False}


def install_registration(repo, config_dir, *, backup_dir=None):
    repo = _assets(repo)
    config_dir = Path(config_dir).expanduser().resolve()
    path = _config_file(config_dir)
    original = _snapshot(path)
    source = _text(original) if original is not None else '{\n  "$schema": "https://opencode.ai/config.json"\n}\n'
    rendered = registration_text(source, repo).encode("utf-8")
    report = {
        "changed": False, "registered": True, "config_file": str(path),
        "backup_file": None, "providers_verified": False,
    }
    if original == rendered:
        return report
    backup_root = (Path(backup_dir).expanduser() if backup_dir
                   else config_dir / "agent-conclave-backups").resolve()
    if backup_root.is_relative_to(repo):
        raise ValueError("Private configuration backups must stay outside the published checkout.")
    config_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock = config_dir / ".agent-conclave-setup.lock"
    cookie = uuid.uuid4().hex
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError("A setup lock already exists. Reconcile the original setup before trying again.") from None
    temporary = None
    try:
        with os.fdopen(descriptor, "w", encoding="ascii") as handle:
            handle.write(cookie)
        if _config_file(config_dir) != path or _snapshot(path) != original:
            raise ValueError("Configuration changed during setup; no replacement was made.")
        if original is not None:
            backup_root.mkdir(parents=True, exist_ok=True, mode=0o700)
            backup = backup_root / (path.name + "." + uuid.uuid4().hex + ".bak")
            backup_descriptor = os.open(backup, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(backup_descriptor, "wb") as handle:
                handle.write(original)
                handle.flush()
                os.fsync(handle.fileno())
            report["backup_file"] = str(backup)
        descriptor, name = tempfile.mkstemp(prefix=".agent-conclave-", suffix=".tmp", dir=config_dir)
        temporary = Path(name)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(rendered)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, stat.S_IMODE(path.stat().st_mode) if original is not None else 0o600)
        if _config_file(config_dir) != path or _snapshot(path) != original:
            raise ValueError("Configuration changed during setup; no replacement was made.")
        if original is None:
            os.link(temporary, path)  # Atomic create-if-absent, never overwrite a new competing file.
        else:
            os.replace(temporary, path)
        report["changed"] = True
        return report
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        try:
            if lock.read_text(encoding="ascii") == cookie:
                lock.unlink()
        except FileNotFoundError:
            pass


def default_config_dir():
    base = os.environ.get("XDG_CONFIG_HOME")
    return Path(base).expanduser() / "opencode" if base else Path.home() / ".config/opencode"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--install", action="store_true", help="Apply additive global registration.")
    mode.add_argument("--check", action="store_true", help="Read-only registration check (default).")
    parser.add_argument("--config-dir", type=Path, help="Prefer the path reported by opencode debug paths config.")
    parser.add_argument("--backup-dir", type=Path, help="Private backup directory, outside the checkout.")
    args = parser.parse_args(argv)
    if sys.version_info < (3, 10):
        parser.error("Python 3.10 or later is required.")
    directory = args.config_dir or default_config_dir()
    try:
        report = (install_registration(ROOT, directory, backup_dir=args.backup_dir) if args.install
                  else check_registration(ROOT, directory))
    except (OSError, ValueError) as error:
        print("Setup stopped: " + str(error), file=sys.stderr)
        return 2
    report["scope"] = "global registration only; normal provider sign-in and native discovery still required"
    report["opencode_executable_on_python_path"] = shutil.which("opencode") is not None
    report["next_step"] = "Ask the agent to follow docs/setup.md for normal sign-in and readiness checks."
    print(json.dumps(report, indent=2))
    return 0 if report["registered"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
