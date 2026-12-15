"""Offline project checks, including the exact Git index with --staged.

Common-pattern screening supports manual review; it is not an exhaustive secret detector.
No provider, authentication store, or external service is contacted.
"""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
SENSITIVE_PATTERNS = (
    rb"AIza[0-9A-Za-z_-]{30,}",
    rb"(?:ghp_|github_pat_)[0-9A-Za-z_]{20,}",
    rb"sk-[0-9A-Za-z_-]{30,}",
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    rb'"(?:access_token|refresh_token|client_secret)"\s*:\s*"[A-Za-z0-9._~+/-]{16,}"',
    rb"ses_[A-Za-z0-9]{20,}",
)


def git(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT)


def verify_hashes(files, expected):
    for relative, digest in expected.items():
        if relative not in files:
            raise ValueError(f"Hash-bound source missing: {relative}")
        if hashlib.sha256(files[relative]).hexdigest() != digest:
            raise ValueError(f"Accepted source identity changed: {relative}")


def verify_skill(data):
    skill = data.decode("utf-8")
    if not skill.startswith("---\n"):
        raise ValueError("Skill frontmatter is missing.")
    frontmatter, body = skill[4:].split("\n---\n", 1)
    if not re.search(r"^name: \S.*$", frontmatter, re.M):
        raise ValueError("Skill name is missing.")
    if not re.search(r"^description: \S.*$", frontmatter, re.M) or not body.strip():
        raise ValueError("Skill description or body is missing.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true", help="Check exact index bytes, not working files.")
    args = parser.parse_args()
    options = ["ls-files", "--cached"]
    if not args.staged:
        options.extend(["--others", "--exclude-standard"])
    paths = sorted(set(git(*options, "-z").decode("utf-8").rstrip("\0").split("\0")))
    if not paths or paths == [""]:
        raise ValueError("No source files to check.")
    files = {}
    for relative in paths:
        path = PurePosixPath(relative)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe source path: {relative}")
        if any(part in (".local", ".agent-bridge", "__pycache__", "har_and_cookies") for part in path.parts):
            raise ValueError(f"Private state selected for publication: {relative}")
        if path.name in ("auth.json", "credentials.json", "stdout.jsonl", "stderr.log",
                         "session-settings.json", "receipt.json", "process.json"):
            raise ValueError(f"Private artifact selected for publication: {relative}")
        if (path.name.startswith(".env") and path.name != ".env.example") or path.suffix in (".har", ".pem", ".key"):
            raise ValueError(f"Sensitive file type selected for publication: {relative}")
        data = git("show", f":{relative}") if args.staged else (ROOT / relative).read_bytes()
        if len(data) > 1024 * 1024:
            raise ValueError(f"Unexpected oversized source: {relative}")
        if any(re.search(pattern, data) for pattern in SENSITIVE_PATTERNS):
            raise ValueError(f"Possible credential/private session reference: {relative}")
        files[relative] = data

    links = 0
    for relative, data in files.items():
        if not relative.endswith(".md"):
            continue
        text = data.decode("utf-8")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if "://" in target or target.startswith("#"):
                continue
            destination = ((ROOT / relative).parent / target.split("#", 1)[0]).resolve()
            normalized = destination.relative_to(ROOT).as_posix()
            if normalized not in files:
                raise ValueError(f"Unpublished or broken link: {relative} -> {target}")
            links += 1

    manifest = json.loads(files["third_party/sources.json"])
    for entry in manifest["files"]:
        data = files[entry["path"]]
        if hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError(f"Reference hash mismatch: {entry['path']}")
        blob = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
        if hashlib.sha1(blob).hexdigest() != entry["git_blob"]:
            raise ValueError(f"Reference blob mismatch: {entry['path']}")

    proof = json.loads(files["docs/evidence/2026-12-15-agy-first-proof.json"])
    verify_hashes(files, proof["source_sha256"])
    campaign = json.loads(files["docs/evidence/2026-12-15-coordination-campaign.json"])
    verify_hashes(files, campaign["frozen_source_sha256"])
    verify_hashes(files, campaign["final_source_sha256"])
    verify_skill(files[".opencode/skills/agent-conclave/SKILL.md"])
    print(json.dumps({
        "passed": True,
        "mode": "exact Git index" if args.staged else "working publication candidates",
        "source_files": len(files),
        "local_document_links": links,
        "pinned_reference_files": len(manifest["files"]),
        "accepted_legacy_launcher_hashes_match": True,
        "frozen_campaign_and_final_example_hashes_match": True,
        "skill_metadata_present": True,
        "hygiene": "Common patterns and excluded artifact types checked; manual review still required.",
    }, indent=2))


if __name__ == "__main__":
    main()
