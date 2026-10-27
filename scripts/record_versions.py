"""Exact JSONL versions expressed as one domain base and explicit changed rows.

This is a data reader, not a legacy-path resolver. Callers select the bundle,
version and original signed identity. It never searches for another source.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat

try:
    from . import editorial_delta as editorial
except ImportError:
    import editorial_delta as editorial


SCHEMA = "exact-jsonl-record-versions/v1"
PROFILES = ("raw", "default-space", "compact")
ROW_SCHEMA = "exact-jsonl-row-templates/v1"
# Lexical, not semantic: original escaping, numeric spelling and whitespace
# survive. Short scalars stay inline; only profitable long complete strings
# enter the local one-hop dictionary.
_SCALAR = re.compile(r'"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|true|false|null')
_COLON = re.compile(r"\s*:")


class RecordVersionError(ValueError):
    pass


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise RecordVersionError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _json(raw: bytes):
    try:
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_object)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise RecordVersionError("invalid UTF-8 JSON") from exc


def _fields(value, required, optional=()):
    if not isinstance(value, dict) or set(value) - set(required) - set(optional) or set(required) - set(value):
        raise RecordVersionError("invalid record bundle fields")


def _integer(value):
    if type(value) is not int or value < 0:
        raise RecordVersionError("expected a nonnegative integer")
    return value


def _relative(value):
    if (not isinstance(value, str) or not value or "\\" in value or ":" in value
            or "\x00" in value or PurePosixPath(value).is_absolute()
            or any(part in ("", ".", "..") for part in value.split("/"))):
        raise RecordVersionError("expected an explicit root-relative POSIX path")
    return value


def _linked(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def _root(root) -> Path:
    path = Path(root).absolute()
    for component in (path, *path.parents):
        if _linked(component):
            raise RecordVersionError("symlink/reparse roots are not permitted")
    if not path.is_dir():
        raise RecordVersionError("workspace root does not exist")
    return path.resolve()


def _path(root: Path, name: str) -> Path:
    _relative(name)
    path = root
    for part in name.split("/"):
        path = path / part
        if _linked(path):
            raise RecordVersionError("symlink/reparse inputs are not permitted")
    if not path.resolve().is_relative_to(root):
        raise RecordVersionError("input escapes workspace root")
    return path


def _identity(ref):
    _relative(ref["path"])
    if not isinstance(ref["sha256"], str) or not re.fullmatch(r"[0-9A-Fa-f]{64}", ref["sha256"]):
        raise RecordVersionError("invalid whole-version SHA256")
    _integer(ref["bytes"])
    _integer(ref["records"])


def _source_identity(ref):
    _fields(ref, ("path", "sha256", "bytes", "records"), ("representation",))
    _identity(ref)
    if "representation" in ref:
        representation = ref["representation"]
        _fields(representation, ("path", "sha256", "bytes"))
        _identity({**representation, "records": 0})
        if representation["path"] == ref["path"]:
            raise RecordVersionError("representation cannot replace its original address")


def _check(raw: bytes, ref):
    if len(raw) != ref["bytes"] or _sha(raw) != ref["sha256"].upper():
        raise RecordVersionError("signed original bytes differ")


def _read(root: Path, ref) -> bytes:
    _path(root, ref["path"])
    try:
        view = editorial.PinnedEditorialView(root, [{
            "path": ref["path"], "storage_path": ref["path"], "sha256": ref["sha256"],
        }])
        raw = view.read_bytes(ref["path"])
        view.verify()
    except (OSError, editorial.EditorialDeltaError) as exc:
        raise RecordVersionError(f"declared input unavailable: {ref['path']}") from exc
    _check(raw, ref)
    return raw


def _rows(raw: bytes, count: int) -> list[bytes]:
    rows = list(io.BytesIO(raw))
    if len(rows) != count:
        raise RecordVersionError("declared record count differs")
    return rows


def _compact_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _row_parts(raw: bytes):
    text = raw.decode("utf-8")
    _json(raw)  # A row is one JSON value, not arbitrary macro source text.
    pieces, values, start = [], [], 0
    for token in _SCALAR.finditer(text):
        value = token.group()
        if value.startswith('"') and _COLON.match(text, token.end()):
            continue  # Object keys and all their punctuation remain in template.
        pieces.append(text[start:token.start()])
        values.append(value)
        start = token.end()
    pieces.append(text[start:])
    return tuple(pieces), values


def _encode_rows(raw: bytes) -> bytes:
    """One file-local row template and long-string dictionary, never a DAG."""
    parsed = []
    templates, words = Counter(), Counter()
    for line in io.BytesIO(raw):
        try:
            template, values = _row_parts(line)
        except (UnicodeError, RecordVersionError):
            # Rare nonstandard raw rows retain their exact text, not a guessed
            # serialization profile. UTF-8 is required by this readable codec.
            parsed.append(line.decode("utf-8"))
            continue
        parsed.append((template, values))
        templates[template] += 1
        words.update(value for value in values
                     if value.startswith('"') and len(value.encode("utf-8")) >= 64)
    # IDs are positional, local, one-hop references. No scalar hashes or
    # reference-to-reference entries; short words and numbers remain inline.
    dictionary = [value for value, count in words.items()
                  if count >= 2 and (count - 1) * len(_compact_json(value).encode("utf-8")) > count * 12 + 2]
    word_ids = {value: index for index, value in enumerate(dictionary)}
    selected = [template for template, count in templates.items()
                if count >= 2 and (count - 1) * len(_compact_json(template).encode("utf-8")) > count * 12 + 2]
    template_ids = {template: index for index, template in enumerate(selected)}
    header = {"schema": ROW_SCHEMA, "templates": selected, "dictionary": dictionary}
    result = [(_compact_json(header) + "\n").encode("utf-8")]
    for row in parsed:
        if isinstance(row, str):
            encoded = row
        else:
            template, values = row
            literal = "".join(part + value for part, value in zip(template, values)) + template[-1]
            # Irregular one-off rows may still share long sources/rules. Their
            # literal structure stays inline instead of creating a template node.
            encoded = [template_ids.get(template, template), [word_ids.get(value, value) for value in values]]
            if len(_compact_json(encoded).encode("utf-8")) >= len(_compact_json(literal).encode("utf-8")):
                encoded = literal
        result.append((_compact_json(encoded) + "\n").encode("utf-8"))
    return b"".join(result)


def _decode_rows(raw: bytes, ref) -> bytes:
    stream = io.BytesIO(raw)
    header = _json(stream.readline())
    _fields(header, ("schema", "templates", "dictionary"))
    if header["schema"] != ROW_SCHEMA:
        raise RecordVersionError("unsupported row representation")
    templates, dictionary = header["templates"], header["dictionary"]
    if not isinstance(templates, list) or not isinstance(dictionary, list):
        raise RecordVersionError("invalid row template or dictionary list")
    for template in templates:
        if (not isinstance(template, list) or not template
                or any(not isinstance(piece, str) for piece in template)):
            raise RecordVersionError("invalid literal row template")
    if len({tuple(template) for template in templates}) != len(templates):
        raise RecordVersionError("duplicate row template")
    for value in dictionary:
        if (not isinstance(value, str) or not value.startswith('"')
                or len(value.encode("utf-8")) < 64 or not _SCALAR.fullmatch(value)):
            raise RecordVersionError("dictionary requires a long complete literal string")
    if len(set(dictionary)) != len(dictionary):
        raise RecordVersionError("duplicate dictionary literal")
    result = bytearray()
    count = 0
    for line in stream:
        row = _json(line)
        if isinstance(row, str):
            rendered = row
        else:
            if not isinstance(row, list) or len(row) != 2 or not isinstance(row[1], list):
                raise RecordVersionError("invalid represented row")
            if isinstance(row[0], list):
                template = row[0]
                if not template or any(not isinstance(piece, str) for piece in template):
                    raise RecordVersionError("invalid inline literal row template")
            else:
                index = _integer(row[0])
                if index >= len(templates):
                    raise RecordVersionError("row template reference out of bounds")
                template = templates[index]
            values = row[1]
            if len(values) != len(template) - 1:
                raise RecordVersionError("row template value count differs")
            rendered_values = []
            for value in values:
                if type(value) is int:
                    if value < 0 or value >= len(dictionary):
                        raise RecordVersionError("dictionary reference out of bounds")
                    value = dictionary[value]
                elif not isinstance(value, str) or not _SCALAR.fullmatch(value):
                    raise RecordVersionError("row value must be an exact literal or one-hop reference")
                rendered_values.append(value)
            rendered = "".join(part + value for part, value in zip(template, rendered_values)) + template[-1]
        encoded = rendered.encode("utf-8")
        if len(list(io.BytesIO(encoded))) != 1:
            raise RecordVersionError("represented row must be exactly one original line")
        result.extend(encoded)
        count += 1
        if len(result) > ref["bytes"] or count > ref["records"]:
            raise RecordVersionError("represented source exceeds signed size")
    output = bytes(result)
    if count != ref["records"]:
        raise RecordVersionError("represented record count differs")
    _check(output, ref)
    return output


def _read_source(root: Path, ref) -> bytes:
    if "representation" not in ref:
        return _read(root, ref)
    original = _path(root, ref["path"])
    if original.exists():
        _read(root, ref)  # Never hide drift of a still-present original.
    elif (scope := editorial._ACTIVE_READ_SCOPE.get()) is not None:
        scope.register_absent(root, ref["path"])
    return _decode_rows(_read(root, ref["representation"]), ref)


def _render(raw: bytes, profile: str) -> bytes:
    if profile == "raw":
        return raw
    if profile not in PROFILES:
        raise RecordVersionError("unsupported JSONL profile")
    options = {"separators": (",", ":")} if profile == "compact" else {}
    return json.dumps(_json(raw), ensure_ascii=False, **options).encode("utf-8") + b"\n"


def _validate(bundle):
    _fields(bundle, ("schema", "base", "versions"))
    if bundle["schema"] != SCHEMA:
        raise RecordVersionError("unsupported record bundle schema")
    _source_identity(bundle["base"])
    if not isinstance(bundle["versions"], list) or not bundle["versions"]:
        raise RecordVersionError("explicit versions required")
    ids, sources = set(), set()
    for version in bundle["versions"]:
        _fields(version, ("id", "source_path", "sha256", "bytes", "records", "operations"), ("delta",))
        ident = version["id"]
        if not isinstance(ident, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", ident):
            raise RecordVersionError("invalid version ID")
        _identity({**version, "path": version["source_path"]})
        if ident in ids or version["source_path"] in sources:
            raise RecordVersionError("duplicate version ID or source")
        ids.add(ident)
        sources.add(version["source_path"])
        if "delta" in version:
            _source_identity(version["delta"])
        if not isinstance(version["operations"], list):
            raise RecordVersionError("operations must be a list")
        count = 0
        for operation in version["operations"]:
            if not isinstance(operation, dict) or operation.get("op") not in ("copy", "literal"):
                raise RecordVersionError("unknown row operation")
            required = ("op", "start", "count", "profile") if operation["op"] == "copy" else ("op", "start", "count")
            _fields(operation, required)
            start, length = _integer(operation["start"]), _integer(operation["count"])
            if not length:
                raise RecordVersionError("empty row operation")
            if operation["op"] == "copy":
                if operation["profile"] not in PROFILES:
                    raise RecordVersionError("unsupported JSONL profile")
                available = bundle["base"]["records"]
            else:
                if "delta" not in version:
                    raise RecordVersionError("literal operation has no delta")
                available = version["delta"]["records"]
            if start + length > available:
                raise RecordVersionError("row operation out of bounds")
            count += length
        if count != version["records"]:
            raise RecordVersionError("operation record count differs")


def _reconstruct(bundle, version, base_raw: bytes, delta_raw: bytes) -> bytes:
    base = _rows(base_raw, bundle["base"]["records"])
    delta = _rows(delta_raw, version.get("delta", {}).get("records", 0))
    result, rendered = bytearray(), {}
    for operation in version["operations"]:
        for index in range(operation["start"], operation["start"] + operation["count"]):
            if operation["op"] == "literal":
                row = delta[index]
            else:
                key = index, operation["profile"]
                if key not in rendered:
                    rendered[key] = _render(base[index], operation["profile"])
                row = rendered[key]
            result.extend(row)
            if len(result) > version["bytes"]:
                raise RecordVersionError("reconstructed version exceeds signed size")
    raw = bytes(result)
    _check(raw, version)
    return raw


def read_record_bundle(root, bundle_path, version_id, expected_path, expected_sha256, expected_bytes) -> bytes:
    """Read exactly one explicitly selected version against its original lock."""
    root = _root(root)
    expected_path = _relative(expected_path)
    bundle_file = _path(root, bundle_path)
    try:
        header = bundle_file.read_bytes()
    except OSError as exc:
        raise RecordVersionError("declared record bundle unavailable") from exc
    # Pin the exact selected descriptor too. The existing outer read scope
    # rechecks it with the base, delta and present signed original at exit.
    header = _read(root, {"path": bundle_path, "sha256": _sha(header), "bytes": len(header)})
    bundle = _json(header)
    _validate(bundle)
    versions = [version for version in bundle["versions"] if version["id"] == version_id]
    if len(versions) != 1:
        raise RecordVersionError("explicit version not present")
    version = versions[0]
    if (not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9A-Fa-f]{64}", expected_sha256)
            or type(expected_bytes) is not int or expected_bytes < 0
            or (version["source_path"], version["sha256"].upper(), version["bytes"])
            != (expected_path, expected_sha256.upper(), expected_bytes)):
        raise RecordVersionError("selected version does not match original lock")
    original = _path(root, expected_path)
    if original.exists():
        _read(root, {"path": expected_path, "sha256": version["sha256"], "bytes": version["bytes"]})
    elif (scope := editorial._ACTIVE_READ_SCOPE.get()) is not None:
        scope.register_absent(root, expected_path)
    base_raw = _read_source(root, bundle["base"])
    delta_raw = _read_source(root, version["delta"]) if "delta" in version else b""
    return _reconstruct(bundle, version, base_raw, delta_raw)


def _make_bundle(bundle_path, versions, originals, base_id):
    base_path = versions[base_id]
    base_raw = originals[base_id]
    base = list(io.BytesIO(base_raw))
    lookup = {}
    # One key per complete row/profile, never one hash/node per scalar.
    for profile in PROFILES:
        for index, row in enumerate(base):
            try:
                rendered = _render(row, profile)
            except RecordVersionError:
                continue  # Unrenderable rows remain available as exact raw bytes.
            lookup.setdefault(rendered, (profile, index))
    bundle = {"schema": SCHEMA, "base": {"path": base_path, "sha256": _sha(base_raw),
              "bytes": len(base_raw), "records": len(base)}, "versions": []}
    artifacts = {}
    for ident, source_path in versions.items():
        raw = originals[ident]
        rows, delta, operations = list(io.BytesIO(raw)), [], []
        for row in rows:
            if row in lookup:
                profile, index = lookup[row]
                operation = {"op": "copy", "start": index, "count": 1, "profile": profile}
            else:
                operation = {"op": "literal", "start": len(delta), "count": 1}
                delta.append(row)
            if (operations and operations[-1]["op"] == operation["op"]
                    and operations[-1].get("profile") == operation.get("profile")
                    and operations[-1]["start"] + operations[-1]["count"] == operation["start"]):
                operations[-1]["count"] += 1
            else:
                operations.append(operation)
        version = {"id": ident, "source_path": source_path, "sha256": _sha(raw),
                   "bytes": len(raw), "records": len(rows), "operations": operations}
        delta_raw = b"".join(delta)
        if delta:
            name = str(PurePosixPath(bundle_path).parent / f"{ident}.changed.jsonl")
            version["delta"] = {"path": name, "sha256": _sha(delta_raw),
                                "bytes": len(delta_raw), "records": len(delta)}
            artifacts[name] = delta_raw
        bundle["versions"].append(version)
    _validate(bundle)
    for version in bundle["versions"]:
        delta_raw = artifacts[version["delta"]["path"]] if "delta" in version else b""
        if _reconstruct(bundle, version, base_raw, delta_raw) != originals[version["id"]]:
            raise RecordVersionError("candidate does not reconstruct original bytes")
    artifacts[bundle_path] = (json.dumps(bundle, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return bundle, artifacts


def build_record_bundle(root, bundle_path, versions, output_root, *, base_version=None):
    """Generate an explicit candidate outside the checkout; never install/delete."""
    root = _root(root)
    _relative(bundle_path)
    if not isinstance(versions, dict) or not versions:
        raise RecordVersionError("explicit version inputs required")
    originals = {}
    for ident, source in versions.items():
        if not isinstance(ident, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", ident):
            raise RecordVersionError("invalid version ID")
        path = _path(root, source)
        try:
            originals[ident] = path.read_bytes()
        except OSError as exc:
            raise RecordVersionError(f"original unavailable: {source}") from exc
    if len(set(versions.values())) != len(versions):
        raise RecordVersionError("duplicate source version")
    bases = [base_version] if base_version is not None else list(versions)
    if any(ident not in versions for ident in bases):
        raise RecordVersionError("explicit base version not present")
    candidates = [_make_bundle(bundle_path, versions, originals, ident) for ident in bases]
    bundle, artifacts = min(candidates, key=lambda pair: pair[0]["base"]["bytes"] + sum(map(len, pair[1].values())))
    if set(artifacts) & set(versions.values()):
        raise RecordVersionError("candidate destination overlaps an original")
    output = Path(output_root).absolute()
    if output.resolve().is_relative_to(root):
        raise RecordVersionError("candidate output must be outside the checkout")
    for component in (output, *output.parents):
        if _linked(component):
            raise RecordVersionError("symlink/reparse output is not permitted")
    output.mkdir(parents=True, exist_ok=True)
    output = _root(output)
    destinations = {name: _path(output, name) for name in artifacts}
    if any(path.exists() for path in destinations.values()):
        raise RecordVersionError("candidate output already exists; refusing overwrite")
    for name, raw in artifacts.items():
        path = destinations[name]
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(raw)
    return {"bundle_path": bundle_path, "output_root": str(output), "base_path": bundle["base"]["path"],
            "versions": len(versions), "original_bytes": sum(map(len, originals.values())),
            "retained_base_bytes": bundle["base"]["bytes"], "candidate_bytes": sum(map(len, artifacts.values())),
            "stored_bytes": bundle["base"]["bytes"] + sum(map(len, artifacts.values())),
            "exact_versions_verified": list(versions), "candidate_files": list(artifacts)}


def build_record_representation(root, bundle_path, output_root):
    """Stage smaller base/delta representations for one explicit existing bundle.

    All original identities and version operations stay unchanged. This only
    writes candidates outside the checkout and never installs or removes data.
    """
    root = _root(root)
    bundle_path = _relative(bundle_path)
    header = _path(root, bundle_path).read_bytes()
    header = _read(root, {"path": bundle_path, "sha256": _sha(header), "bytes": len(header)})
    bundle = _json(header)
    _validate(bundle)
    sources = [("base", bundle["base"])] + [
        (f"{version['id']}.changed", version["delta"])
        for version in bundle["versions"] if "delta" in version]
    source_bytes, artifacts, reports = {}, {}, []
    for label, ref in sources:
        raw = _read_source(root, ref)
        source_bytes[ref["path"]] = raw
        representation = _encode_rows(raw)
        if _decode_rows(representation, ref) != raw:
            raise RecordVersionError("row representation is not byte-exact")
        existing_bytes = ref.get("representation", ref)["bytes"]
        if len(representation) >= existing_bytes:
            reports.append({"path": ref["path"], "original_bytes": len(raw),
                            "stored_bytes": existing_bytes, "changed": False})
            continue
        name = str(PurePosixPath(bundle_path).parent / f"{label}.rows.jsonl")
        if name == ref["path"]:
            raise RecordVersionError("candidate overlaps an original")
        artifacts[name] = representation
        ref["representation"] = {"path": name, "sha256": _sha(representation), "bytes": len(representation)}
        reports.append({"path": ref["path"], "original_bytes": len(raw),
                        "previous_stored_bytes": existing_bytes, "stored_bytes": len(representation), "changed": True})
    _validate(bundle)
    for version in bundle["versions"]:
        _reconstruct(bundle, version, source_bytes[bundle["base"]["path"]],
                     source_bytes[version["delta"]["path"]] if "delta" in version else b"")
    artifacts[bundle_path] = (json.dumps(bundle, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    output = Path(output_root).absolute()
    if output.resolve().is_relative_to(root):
        raise RecordVersionError("candidate output must be outside the checkout")
    for component in (output, *output.parents):
        if _linked(component):
            raise RecordVersionError("symlink/reparse output is not permitted")
    output.mkdir(parents=True, exist_ok=True)
    output = _root(output)
    destinations = {name: _path(output, name) for name in artifacts}
    if set(artifacts) & {ref["path"] for _, ref in sources}:
        raise RecordVersionError("candidate overlaps an original")
    if any(path.exists() for path in destinations.values()):
        raise RecordVersionError("candidate output already exists; refusing overwrite")
    for name, raw in artifacts.items():
        path = destinations[name]
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(raw)
    return {"bundle_path": bundle_path, "output_root": str(output), "sources": reports,
            "previous_bundle_bytes": len(header), "candidate_bundle_bytes": len(artifacts[bundle_path]),
            "candidate_files": list(artifacts), "exact_versions_verified": [v["id"] for v in bundle["versions"]]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "represent"))
    parser.add_argument("--root", required=True)
    parser.add_argument("--bundle-path", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--version", action="append", metavar="ID=RELATIVE_ORIGINAL")
    parser.add_argument("--base-version")
    args = parser.parse_args(argv)
    if args.command == "represent":
        if args.version or args.base_version:
            raise RecordVersionError("represent uses the explicit existing bundle only")
        print(json.dumps(build_record_representation(args.root, args.bundle_path, args.output_root), ensure_ascii=False))
        return 0
    if not args.version:
        raise RecordVersionError("build requires explicit version inputs")
    versions = {}
    for declaration in args.version:
        ident, separator, path = declaration.partition("=")
        if not separator or ident in versions:
            raise RecordVersionError("duplicate or malformed explicit version")
        versions[ident] = path
    result = build_record_bundle(args.root, args.bundle_path, versions, args.output_root,
                                 base_version=args.base_version)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
