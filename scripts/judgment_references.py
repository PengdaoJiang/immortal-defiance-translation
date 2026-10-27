"""Read an explicit, lossless literary judgment representation.

This is not a new acceptance format, a locator registry, or a byte replay engine.
The signed original remains in one explicit Git commit. A neighboring reading
file may cite complete objects from independent originals instead of embedding
them again. Its expanded JSON must equal the complete signed original, not just
the machine fields used by one validator. No files are written by this module.
"""
from __future__ import annotations

import copy
from pathlib import Path
import re

try:
    from . import editorial_delta as _editorial
except ImportError:
    import editorial_delta as _editorial


JudgmentReferenceError = _editorial.EditorialDeltaError
KIND = "literary-judgment-reading-v1"
REFERENCE_KEY = "original_record_ref"


def _digest(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", value):
        raise JudgmentReferenceError("judgment original requires an exact SHA256")
    return value.upper()


def _commit(value):
    if not isinstance(value, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", value):
        raise JudgmentReferenceError("judgment original requires a full immutable Git commit")
    return value


def _name(value):
    name = _editorial._relative(value).as_posix()
    if name != value or not name.startswith(("data/", "docs/")) or not name.endswith(".json"):
        raise JudgmentReferenceError("judgment original must be an explicit domain JSON path")
    if name.endswith(".reading.json"):
        raise JudgmentReferenceError("a reading representation cannot be an original source")
    return name


def _binding(name, digest):
    return [{"path": name, "storage_path": name, "sha256": digest}]


def _load_header(root, view_path, expected_path, expected_sha256, expected_bytes):
    root = Path(root).resolve(strict=True)
    path = _editorial._inside(root, view_path)
    if path.suffix.lower() != ".json":
        raise JudgmentReferenceError("judgment reading representation must be JSON")
    raw = path.read_bytes()
    # Participate in the existing outer read-only publication scope as well
    # as this function's local checks: the view can drift after we return.
    name = path.relative_to(root).as_posix()
    current_view = _editorial.PinnedEditorialView(root, _binding(name, _editorial._sha(raw)))
    if current_view.read_bytes(name) != raw:
        raise JudgmentReferenceError("judgment reading representation changed while opening")
    document = _editorial._json(raw)
    if not isinstance(document, dict) or set(document) != {
            "kind", "original", "source_git_commit", "document"} or document["kind"] != KIND:
        raise JudgmentReferenceError("unsupported judgment reading representation")
    expected_path, expected_sha256 = _name(expected_path), _digest(expected_sha256)
    if type(expected_bytes) is not int or expected_bytes < 0:
        raise JudgmentReferenceError("judgment original requires its exact byte length")
    original = document["original"]
    if not isinstance(original, dict) or set(original) != {"path", "sha256", "bytes"}:
        raise JudgmentReferenceError("judgment reading representation requires its original identity")
    if (original["path"] != expected_path or _digest(original["sha256"]) != expected_sha256
            or type(original["bytes"]) is not int or original["bytes"] != expected_bytes):
        raise JudgmentReferenceError("judgment reading representation does not match the selected original")
    revision = _commit(document["source_git_commit"])
    if not isinstance(document["document"], (dict, list)):
        raise JudgmentReferenceError("judgment document must be an object or record list")
    view = _editorial.GitPinnedEditorialView(
        root, _binding(expected_path, expected_sha256), commit_oid=revision)
    original_raw = view.read_bytes(expected_path)
    if len(original_raw) != expected_bytes:
        raise JudgmentReferenceError("judgment Git original byte length differs")
    return root, path, raw, document, original_raw


def read_judgment_original_bytes(
    root: Path, view_path: Path | str, expected_path: str,
    expected_sha256: str, expected_bytes: int,
) -> bytes:
    """Read the selected Git original for identity checks, not its compact view.

    This validates only the declared original identity. Semantic consumers must
    separately call read_judgment_view; a valid old signature does not validate
    a changed reading representation or confer new literary acceptance.
    """
    return _load_header(root, view_path, expected_path, expected_sha256, expected_bytes)[4]


def read_judgment_view(
    root: Path, view_path: Path | str, expected_path: str,
    expected_sha256: str, expected_bytes: int,
) -> dict | list:
    """Expand one explicit reading file and prove complete object equivalence.

    References are one-hop original-file/JSON-pointer selections, not references
    to other reading files. A present original must match its own byte lock;
    only an absent source uses the explicit reference commit (or this reading
    file's explicitly declared source_git_commit). No path or version search
    occurs. Each source is read once per invocation, never persistently cached.
    """
    root, view_path, view_raw, view, original_raw = _load_header(
        root, view_path, expected_path, expected_sha256, expected_bytes)
    original = _editorial._json(original_raw)
    if not isinstance(original, (dict, list)):
        raise JudgmentReferenceError("signed judgment original must be a JSON object or record list")
    sources, physical, absent = {}, [], []
    original_path = _editorial._inside(root, expected_path)
    if original_path.exists():
        current_original = _editorial.PinnedEditorialView(root, _binding(expected_path, _digest(expected_sha256)))
        current_original.read_bytes(expected_path)
        physical.append(current_original)
    else:
        absent.append(original_path)

    def resolve(reference):
        if (not isinstance(reference, dict)
                or not {"path", "sha256", "pointer"} <= set(reference)
                or set(reference) - {"path", "sha256", "pointer", "source_git_commit"}):
            raise JudgmentReferenceError("judgment reference needs an exact original and pointer")
        name, digest = _name(reference["path"]), _digest(reference["sha256"])
        if name == expected_path:
            raise JudgmentReferenceError("judgment reference must cite an independent original")
        revision = _commit(reference.get("source_git_commit", view["source_git_commit"]))
        pointer = reference["pointer"]
        if not isinstance(pointer, str):
            raise JudgmentReferenceError("judgment pointer must be a string")
        tokens = () if pointer == "" else _editorial._tokens(pointer)
        key = (name, digest, revision)
        if key not in sources:
            path = _editorial._inside(root, name)
            if path.exists():
                reader = _editorial.PinnedEditorialView(root, _binding(name, digest))
                physical.append(reader)
            else:
                reader = _editorial.GitPinnedEditorialView(root, _binding(name, digest), commit_oid=revision)
                absent.append(path)
            sources[key] = _editorial._json(reader.read_bytes(name))
        value = sources[key]
        for token in tokens:
            value = _editorial._member(value, token)
        if not isinstance(value, (dict, list)):
            raise JudgmentReferenceError("judgment reference must select a complete object or record list")
        # The selected original is opaque: never interpret its literary keys as
        # another round of references or recursively traverse its historical IO.
        return copy.deepcopy(value)

    def expand(value):
        if isinstance(value, dict):
            if REFERENCE_KEY in value:
                if set(value) != {REFERENCE_KEY}:
                    raise JudgmentReferenceError("judgment reference cannot hide additional fields")
                return resolve(value[REFERENCE_KEY])
            return {key: expand(child) for key, child in value.items()}
        if isinstance(value, list):
            return [expand(child) for child in value]
        return value

    result = expand(view["document"])
    if not _editorial._equal(result, original):
        raise JudgmentReferenceError("expanded judgment differs from the complete signed original")
    for reader in physical:
        reader.verify()
    if any(path.exists() for path in absent):
        raise JudgmentReferenceError("absent judgment original reappeared during reading")
    if _editorial._inside(root, view_path).read_bytes() != view_raw:
        raise JudgmentReferenceError("judgment reading representation changed during reading")
    return result
