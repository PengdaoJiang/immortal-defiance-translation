"""Render the current edition from its structured text, or check it without writing."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

if __name__ == "__main__":
    # Even without the recommended -B, the standalone checker leaves no
    # checkout-local bytecode caches behind when it imports the parser.
    sys.dont_write_bytecode = True

if __package__:
    from . import project_paths
    from .optimized_translation.runtime import platform_api
else:
    import project_paths
    from optimized_translation.runtime import platform_api


MASTER_DIR = "translation/en/master"
MEMBERS = tuple(MASTER_DIR + "/" + name for name in (
    "immortal-defiance.en.txt", "immortal-defiance.bilingual.jsonl", "manifest.json"))
UNITS = "translation/en/units"
METADATA = "translation/en/metadata.json"
SELECTION = "translation/en/reader-notes.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe_path(root, name):
    return project_paths._safe_physical(root.joinpath(*project_paths._relative(name)), root)


def signature(st):
    return st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def regular_bytes(path):
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode) and not getattr(st, "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT, f"not a regular unlinked path: {path}")
    with path.open("rb") as handle:
        # Windows path stat and fd stat can expose different ctime semantics.
        require(os.path.samestat(st, os.fstat(handle.fileno())), f"file changed while opening: {path}")
        raw = handle.read()
    require(signature(st) == signature(path.lstat()), f"file changed while reading: {path}")
    return raw, signature(st)


class RenderInputs:
    """Watch the concrete source, target and note inputs across render and publication."""

    def __init__(self, root):
        self.root = root
        self.files = {}
        self.units = self.unit_names()

    def unit_names(self):
        return sorted(path.name for path in safe_path(self.root, UNITS).glob("*.json"))

    def read(self, name):
        raw, sig = regular_bytes(safe_path(self.root, name))
        identity = sig, hashlib.sha256(raw).digest()
        require(self.files.setdefault(name, identity) == identity, f"render input changed: {name}")
        return raw

    def verify(self):
        require(self.unit_names() == self.units, "unit membership changed while rendering")
        for name in self.files:
            self.read(name)


def render_current(repository, *, pipeline=None):
    """Return the three current artifacts and a verifier for the inputs they consumed."""
    root = Path(repository).resolve(strict=True)
    if pipeline is None:
        if __package__:
            from . import novel_pipeline as pipeline
        else:
            import novel_pipeline as pipeline
    p = pipeline
    require(Path(p.ROOT).resolve(strict=True) == root,
            "run this repository's own scripts/restore_master.py with --repository pointing to its root")
    inputs = RenderInputs(root)
    config = json.loads(inputs.read("project.json"))
    require(config["source_path"] == "仙逆.txt" and config["patches_path"] == "data/editorial/patches.json",
            "current edition requires the immutable baseline and its editorial patch ledger")
    for name in (config["source_path"], config["patches_path"], "data/editorial/issues.tsv",
                 "data/alignment/status.tsv"):
        inputs.read(name)
    # The source parser operates in memory: no build tree, previous export, Git,
    # production receipts, or frozen translation digest enters this render.
    corpus, critical = p._current_corpus_for_assembly()[-2:]
    require(inputs.units == sorted(u.source_unit_id + ".json" for u in corpus.units),
            "unit files do not match the complete current source inventory")

    # Current target snapshot: ordered path + NUL + file bytes + NUL. Editorial
    # work assignment logs are not part of the text. External notes are bound by
    # their selected hashes in reader-notes.json and are checked by the renderer.
    snapshot = hashlib.sha256()
    for name in [METADATA, SELECTION, *(f"{UNITS}/{unit}" for unit in inputs.units)]:
        raw = inputs.read(name)
        snapshot.update(name.encode() + b"\0")
        snapshot.update(raw)
        snapshot.update(b"\0")
        if name == SELECTION:
            selection = json.loads(raw)
    for row in selection.get("placements", []):
        for part in p._master_placement_inputs(row):
            ref = part["source"]
            p._master_validate_note_source(ref, row["target_id"])
            if ref["path"] not in inputs.files:
                inputs.read(ref["path"])

    units = p.validate_translation_units(corpus, validation_only=True)
    meta = p.validate_metadata_translation(p.build_metadata_source(corpus))
    for report in (units, meta):
        require(report["valid"], "; ".join(report["errors"][:8]))
    require(all(item["complete_source_coverage"] and not item["empty_english_segments"]
                for item in units["files"]), "incomplete target paragraph coverage")
    require(meta["complete_source_coverage"] and not meta["empty_english_segments"],
            "incomplete target metadata coverage")
    artifacts = p.build_expected_master_artifacts(
        corpus, critical_sha256=critical, translation_snapshot=snapshot.hexdigest().upper(),
        artifact_dir=MASTER_DIR)
    return artifacts, inputs.verify


def inventory(root, *, staging=None):
    folder = safe_path(root, MASTER_DIR)
    if not folder.exists():
        return {}
    require(folder.is_dir(), "master output is not a directory")
    states = {}
    for path in folder.iterdir():
        if path == staging:
            continue
        name = MASTER_DIR + "/" + path.name
        require(name in MEMBERS, f"unexpected master member: {path.name}")
        raw, sig = regular_bytes(safe_path(root, name))
        states[name] = sig, hashlib.sha256(raw).digest()
    return states


def synchronize(repository, artifacts, *, check, boundary=lambda: None):
    """Compare without writing; when requested replace only stale/missing members.

    Publication assumes the project's single writer. Each rename is atomic,
    but the three files are not a transaction: a fresh check after interruption
    identifies exactly what remains. Always publish the manifest last.
    """
    root = Path(repository).resolve(strict=True)
    require(set(artifacts) == set(MEMBERS) and all(isinstance(v, bytes) for v in artifacts.values()),
            "renderer must return the exact three current edition files")
    digests = {name: hashlib.sha256(data).digest() for name, data in artifacts.items()}
    prior = inventory(root)
    changed = [name for name in MEMBERS if name not in prior or prior[name][1] != digests[name]]
    matched = [name for name in MEMBERS if name not in changed]
    boundary()
    if check or not changed:
        require(inventory(root) == prior, "master changed during check")
        if check and changed:
            raise ValueError("current edition differs: " + ", ".join(
                ("stale " if name in prior else "missing ") + name for name in changed))
        return {"status": "checked" if check else "up-to-date", "updated": [], "matched": matched}

    folder = safe_path(root, MASTER_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".refresh-", dir=folder) as temp:
        staging = Path(temp)
        for name in changed:
            staged = staging / Path(name).name
            platform_api.write_exclusive(staged, artifacts[name])
            if name in prior:
                os.chmod(staged, stat.S_IMODE(prior[name][0][2]) & 0o777)
        boundary()
        require(inventory(root, staging=staging) == prior, "master changed during staging")
        for name in changed:
            destination = safe_path(root, name)
            staged = staging / destination.name
            if name in prior:
                require(signature(destination.lstat()) == prior[name][0], f"master changed before update: {name}")
                platform_api.atomic_replace(staged, destination)
            else:
                platform_api.publish_noreplace(staged, destination)
        actual = inventory(root, staging=staging)
        require({name: state[1] for name, state in actual.items()} == digests,
                "published files do not match the current render")
        boundary()
    return {"status": "updated", "updated": changed, "matched": matched}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path.cwd(), help="repository root")
    parser.add_argument("--check", action="store_true", help="report missing or stale files without writing")
    args = parser.parse_args(argv)
    try:
        artifacts, verify = render_current(args.repository)
        result = synchronize(args.repository, artifacts, check=args.check, boundary=verify)
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, AttributeError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
