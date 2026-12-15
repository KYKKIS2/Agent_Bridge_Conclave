"""Small offline checks for a lead's plan and evidence; not an agent scheduler.

No workers are started, cancelled, retried, authenticated, or granted permissions.
Checks complement native host controls and manual review, not OS isolation.
"""

import hashlib
import math
import os
import re
from collections.abc import Mapping
from pathlib import Path, PureWindowsPath


def _overlap(first, second):
    return first == second or first in second.parents or second in first.parents


def _items(value):
    if isinstance(value, (str, bytes, Mapping)):
        raise ValueError("Expected an iterable of records, not text or a mapping.")
    try:
        return iter(value)
    except TypeError as error:
        raise ValueError("Expected an iterable of records.") from error


def _write_path(value):
    try:
        raw = os.fspath(value)
    except TypeError as error:
        raise ValueError("Ownership paths must be strings or path objects.") from error
    if not isinstance(raw, str) or not raw or "\0" in raw:
        raise ValueError("Invalid ownership path.")
    if os.name == "nt":
        windows = PureWindowsPath(raw)
        if raw.replace("/", "\\").startswith(("\\\\?\\", "\\\\.\\")):
            raise ValueError("Use ordinary Windows paths, not device/extended namespaces.")
        for component in windows.parts[1:]:
            if component in (".", ".."):
                continue
            if (component.endswith((".", " ")) or "~" in component or ":" in component
                    or any(character in component for character in '<>"|?*')
                    or any(ord(character) < 32 for character in component)):
                raise ValueError("Ambiguous Windows ownership path; use its ordinary long name.")
            if re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?",
                            component, flags=re.IGNORECASE):
                raise ValueError("Windows device names cannot own workspace files.")
    path = Path(raw)
    if not path.is_absolute():
        raise ValueError("Write ownership must use absolute paths.")
    return Path(os.path.normcase(str(path.resolve())))


def check_ownership(jobs):
    """Reject overlapping declared writes using ordinary paths.

    On Windows, ambiguous namespace/short-name syntax is refused conservatively.
    This is not a lock or proof against links created after the check. Non-Windows
    case-insensitive filesystem aliases are not inferred.
    """
    identifiers = set()
    owners = []
    for job in _items(jobs):
        if not isinstance(job, Mapping):
            raise ValueError("Each job must be a mapping.")
        identifier = job.get("id")
        if not isinstance(identifier, str) or not identifier or identifier in identifiers:
            raise ValueError("Job ids must be unique nonempty strings.")
        identifiers.add(identifier)
        paths = []
        for value in _items(job.get("owned_paths", [])):
            path = _write_path(value)
            if any(_overlap(path, other) for other in paths):
                raise ValueError("A job declares redundant overlapping ownership.")
            for other_identifier, other in owners:
                if _overlap(path, other):
                    raise ValueError(f"Overlapping write ownership: {identifier}, {other_identifier}")
            paths.append(path)
        owners.extend((identifier, path) for path in paths)
    return True


def peak_overlap(intervals):
    """Measure half-open native job intervals, with no built-in team-size cap."""
    events = []
    for interval in _items(intervals):
        try:
            start, end = interval
        except (TypeError, ValueError) as error:
            raise ValueError("Each interval needs a start and end.") from error
        if any(isinstance(value, bool) or not isinstance(value, (int, float))
               or (isinstance(value, float) and not math.isfinite(value)) for value in (start, end)):
            raise ValueError("Interval times must be finite numbers.")
        if end < start:
            raise ValueError("A job cannot finish before it starts.")
        if start != end:
            events.extend(((start, 1), (end, -1)))
    active = maximum = 0
    for _, change in sorted(events):
        active += change
        maximum = max(maximum, active)
    return maximum


def next_action(state):
    """Conservative guidance, not authorization or an automatic retry policy."""
    actions = {
        "running": "await_original_notification",
        "unknown": "reconcile_original_identity_and_artifacts",
        "completed": "independently_verify_original_result",
        "verified": "reuse_verified_result",
        "blocked": "resolve_reported_dependency_or_permission",
        "failed": "review_before_deliberate_followup",
    }
    try:
        return actions[state]
    except (KeyError, TypeError) as error:
        raise ValueError("Unrecognized job state.") from error


def integration_ready(results, *, expected_required_ids=None):
    """Require independent output/check evidence for each required deliverable.

    Explicitly optional advice can be unresolved without falsely marking that
    advice successful. Optional status must be decided by the lead's plan, not
    changed after a required job fails. Supply expected_required_ids from the
    frozen plan to detect omitted/downgraded required jobs. Flags remain caller
    attestations, not independently established facts.
    """
    results = list(_items(results))
    if not results:
        raise ValueError("No deliverables were supplied.")
    expected = None
    if expected_required_ids is not None:
        expected = set()
        for identifier in _items(expected_required_ids):
            if not isinstance(identifier, str) or not identifier or identifier in expected:
                raise ValueError("Expected required ids must be unique nonempty strings.")
            expected.add(identifier)
        if not expected:
            raise ValueError("The frozen plan must name at least one required job.")
    required = set()
    identifiers = set()
    for result in results:
        if not isinstance(result, Mapping):
            raise ValueError("Each result must be a mapping.")
        identifier = result.get("id")
        if not isinstance(identifier, str) or not identifier or identifier in identifiers:
            raise ValueError("Result ids must be unique nonempty strings.")
        identifiers.add(identifier)
        if "required" in result and type(result["required"]) is not bool:
            raise ValueError("required must be a boolean.")
        # Validate even optional state labels; do not hide malformed evidence.
        next_action(result.get("state"))
        if result.get("required", True) is False:
            continue
        required.add(identifier)
        if result.get("state") != "verified":
            raise ValueError(f"Required result is not verified: {identifier}")
        if result.get("output_hashes_verified") is not True:
            raise ValueError(f"Missing output identity check: {identifier}")
        if result.get("independent_checks_passed") is not True:
            raise ValueError(f"Missing independent success checks: {identifier}")
    if not required:
        raise ValueError("At least one required deliverable is needed.")
    if expected is not None and required != expected:
        raise ValueError("Required results do not match the frozen plan.")
    return True


def verify_files(root, expected):
    """Check listed files only, not added/unlisted files or later modifications."""
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or not isinstance(expected, Mapping) or not expected:
        raise ValueError("A directory and nonempty hash manifest are required.")
    for relative, digest in expected.items():
        if not isinstance(relative, str) or not relative or relative == ".":
            raise ValueError("Manifest keys must name relative files.")
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError("Expected a lowercase SHA-256 digest.")
        path = Path(relative)
        windows = PureWindowsPath(relative)
        if path.anchor or windows.anchor or ".." in path.parts or ".." in windows.parts:
            raise ValueError("Manifest keys must stay relative to the workspace.")
        destination = (root / path).resolve()
        if not destination.is_relative_to(root):
            raise ValueError("A manifest file resolves outside the workspace.")
        if destination.is_dir():
            raise ValueError("Manifest keys must name files, not directories.")
        if hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
            raise ValueError(f"File identity changed: {relative}")
    return True
