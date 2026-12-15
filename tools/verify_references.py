"""Verify pinned reference bytes offline without importing third-party code."""

import hashlib
import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "third_party/sources.json").read_text(encoding="utf-8"))
    if manifest["schema_version"] != 1:
        raise ValueError("Unsupported reference manifest schema")
    seen = set()
    for entry in manifest["files"]:
        relative = entry["path"]
        if relative in seen:
            raise ValueError(f"Duplicate reference: {relative}")
        seen.add(relative)
        path = root / relative
        path.resolve().relative_to(root / "third_party" / "reference")
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Reference is not a regular file: {relative}")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {relative}")
        blob = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
        if hashlib.sha1(blob).hexdigest() != entry["git_blob"]:
            raise ValueError(f"Git blob mismatch: {relative}")
        if not entry["commit"] or not entry["upstream_path"] or not entry["license"]:
            raise ValueError(f"Incomplete provenance: {relative}")
    if not seen:
        raise ValueError("No reference files recorded")
    print(
        f"PASS: {len(seen)} reference files match their pinned hashes; "
        "no third-party code executed."
    )


if __name__ == "__main__":
    main()
