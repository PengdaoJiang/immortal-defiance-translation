"""Restore the exact accepted M7 bytes; never freeze, approve or edit prose."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace


RESULT = "data/editorial/m7/master/reception/installed-master.json"
CHECKSUMS = "data/editorial/local-master-checksums.json"
GATE = "data/editorial/delivery-gate.json"
MASTER_DIR = "translation/en/master"
# Frozen controls retain these original logical identities byte-for-byte.
# Physical consumption has one fixed domain home, never a legacy-path fallback.
CANONICAL = frozenset("build/master/" + name for name in (
    "immortal-defiance.en.txt", "immortal-defiance.bilingual.jsonl", "manifest.json"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def domain_name(logical):
    require(logical in CANONICAL, "unknown canonical master identity")
    return MASTER_DIR + "/" + Path(logical).name


def frozen_files(control):
    require(control.get("status") == "frozen", "master is not frozen")
    rows = control.get("files")
    require(isinstance(rows, list) and len(rows) == 3, "exact three-file frozen inventory required")
    require(all(isinstance(r, dict) and set(r) == {"path", "sha256"}
                and isinstance(r["sha256"], str) and len(r["sha256"]) == 64
                and all(c in "0123456789ABCDEF" for c in r["sha256"]) for r in rows),
            "invalid frozen file identity")
    files = {r["path"]: r["sha256"] for r in rows}
    require(set(files) == CANONICAL, "frozen inventory is not the canonical three files")
    require(sha(json.dumps(rows, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":")).encode()) == control.get("tree_sha256"),
            "frozen inventory tree differs")
    return files


def inventory(guard, expected):
    """Inspect canonical files; refuse symlinks/junctions and unknown members.

    Exact regular hardlinks are only read, never modified, including an intact
    publication whose temporary source survived a process interruption.
    """
    root = guard._path(MASTER_DIR)
    if not root.exists():
        return {}
    require(root.is_dir(), "master output is not a directory")
    actual = {}
    for path in root.iterdir():
        name = "build/master/" + path.name
        require(name in expected, "unexpected master member: " + path.name)
        path = guard._path(domain_name(name))
        st = path.stat()
        require(stat.S_ISREG(st.st_mode), "master member is not a regular file: " + name)
        raw = path.read_bytes()
        require(guard._signature(st) == guard._signature(path.stat()) and sha(raw) == expected[name],
                "existing master differs from frozen bytes: " + name)
        actual[name] = guard._signature(st)
    return actual


def check_files(guard, control, *, boundary):
    """Check all three accepted members; never restore."""
    expected = frozen_files(control)
    actual = inventory(guard, expected)
    missing = CANONICAL - actual.keys()
    require(not missing, "accepted master files missing: " + ", ".join(domain_name(n) for n in sorted(missing)))
    boundary()
    require(inventory(guard, expected) == actual, "master changed during read-only check")
    return {"status": "checked", "created": [], "matched": [domain_name(n) for n in sorted(actual)]}


def restore_files(guard, control, artifacts, *, atomic_write, publish, boundary):
    """Missing-only publication using the existing no-replace primitive.

    Each public file is complete before publication. An interrupted run can
    leave a valid subset, never a newly accepted control; completeness still
    requires all three frozen identities. This is not a power-loss transaction.
    """
    expected = frozen_files(control)
    require(isinstance(artifacts, dict) and set(artifacts) == CANONICAL
            and all(isinstance(raw, bytes) and sha(raw) == expected[name] for name, raw in artifacts.items()),
            "reconstruction differs from frozen canonical bytes")
    previous = inventory(guard, expected)
    boundary()
    missing = sorted(CANONICAL - previous.keys(), key=lambda name: (name.endswith("/manifest.json"), name))
    if not missing:
        return {"status": "already-present", "created": [], "matched": [domain_name(n) for n in sorted(previous)]}
    staging_parent = guard._path("translation/en")
    staging_parent.mkdir(parents=True, exist_ok=True)
    # Staging is regenerable and outside the canonical three-member directory.
    with tempfile.TemporaryDirectory(prefix=".restore-master-", dir=staging_parent) as folder:
        staging = Path(folder).resolve(strict=True)
        for name in missing:
            atomic_write(staging / Path(name).name, artifacts[name])
        require(inventory(guard, expected) == previous, "master changed while staging")
        boundary()
        guard._path(MASTER_DIR).mkdir(exist_ok=True)
        for name in missing:
            destination = guard._path(domain_name(name))
            staged = staging / destination.name
            publish(staged, destination)  # Never replace or remove a public path.
            staged.unlink()
        require(set(inventory(guard, expected)) == CANONICAL, "restored master is incomplete")
        boundary()
    return {"status": "restored", "created": [domain_name(n) for n in missing],
            "matched": [domain_name(n) for n in sorted(previous)]}


def _git_read(root, *args):
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    try:
        result = subprocess.run(
            ["git", "--no-replace-objects", "-C", str(root), *args],
            stdin=subprocess.DEVNULL, capture_output=True, env=env, timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("could not read the committed master locally") from exc
    require(result.returncode == 0, "could not read the committed master locally")
    return result.stdout


def prepare_delivery(repository, *, check):
    """Check/restore the accepted release without replaying production."""
    root = Path(repository).resolve(strict=True)
    sys.path.insert(0, str(root))
    from scripts.m5_bounded_freeze import ReadGuard
    from scripts.optimized_translation.runtime import platform_api

    guard = ReadGuard(SimpleNamespace(ROOT=root, PipelineError=ValueError))
    guard.record_units()
    toplevel = Path(os.fsdecode(_git_read(root, "rev-parse", "--show-toplevel")).rstrip("\r\n"))
    require(toplevel.resolve(strict=True) == root, "expected the exact checkout root")

    def current_head():
        return _git_read(root, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()

    head = current_head()
    def committed(path):
        return _git_read(root, "cat-file", "blob", f"{head}:{path}")

    # The accepted Git record, not self-consistent edited controls in the
    # worktree, is the authority for this already-published edition.
    accepted = json.loads(guard.add(RESULT, sha(committed(RESULT))))
    milestone = accepted.get("facts", {}).get("M7_milestone", {})
    require(accepted.get("operation") == "install-master" and milestone.get("state") == "accepted"
            and milestone.get("blockers") == [], "actual accepted M7 reception is required")
    gate_refs = [ref for ref in accepted["outputs"] if ref["path"] == GATE]
    require(len(gate_refs) == 1, "one accepted delivery gate is required")
    gate = json.loads(guard.add_ref(gate_refs[0]))
    require(gate["editorial_decisions"].get("local_master_accepted") is True, "M7 is not currently accepted")
    locks = [ref for ref in gate["artifact_locks"]["local_master_accepted"] if ref["path"] == CHECKSUMS]
    require(len(locks) == 1, "one accepted master inventory is required")
    control = json.loads(guard.add_ref(locks[0]))

    def boundary():
        guard.verify()
        require(current_head() == head, "HEAD changed during master restoration")

    if check:
        return guard, control, None, {"boundary": boundary}
    artifacts = {name: committed(domain_name(name)) for name in frozen_files(control)}
    return guard, control, artifacts, dict(atomic_write=platform_api.write_exclusive,
                                           publish=platform_api.publish_noreplace, boundary=boundary)


def prepare(repository, *, check=False):
    """Replay the original render from its exact accepted inputs and code."""
    root = Path(repository).resolve(strict=True)
    sys.path.insert(0, str(root))
    adapter_path = root / "data/editorial/m7/technical/final-reception/check_current.py"
    spec = importlib.util.spec_from_file_location("m7_master_restore_adapter", adapter_path)
    require(spec is not None and spec.loader is not None, "missing existing M7 reader adapter")
    a = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
    p = a.p
    require(Path(p.ROOT).resolve() == root, "loaded pipeline belongs to a different checkout; use a fresh process")
    from scripts.optimized_translation.runtime import platform_api
    head = a.head()
    guard = a.bounded.ReadGuard(p)
    guard.record_units()
    accepted = a.document(guard.add(RESULT))
    facts = accepted.get("facts", {})
    milestone = facts.get("M7_milestone", {})
    require(accepted.get("operation") == "install-master" and milestone.get("state") == "accepted"
            and milestone.get("blockers") == [], "actual accepted M7 reception is required")
    request = a.document(guard.add_ref(accepted["request"]))
    require(request.get("operation") == "install-master" and request.get("current_successors"),
            "actual installation successor roots are missing")
    for ref in accepted["outputs"] + accepted["code"]:
        guard.add_ref(ref)
    gate = a.document(guard.add(GATE))
    require(gate["editorial_decisions"].get("local_master_accepted") is True, "M7 is not currently accepted")
    locks = gate["artifact_locks"].get("local_master_accepted", [])
    require(len(locks) == 3 and {r["path"] for r in locks} == {
        CHECKSUMS, "data/editorial/final-qa.json", "data/editorial/book-master-approval.json"},
        "complete accepted M7 control locks required")
    for ref in locks:
        guard.add_ref(ref)
    control = a.document(guard.add(CHECKSUMS))
    expected = frozen_files(control)
    actual = inventory(guard, expected)  # Refuse drift before any reconstruction or write.
    if check:
        missing = CANONICAL - actual.keys()
        require(not missing, "accepted master files missing: " + ", ".join(domain_name(n) for n in sorted(missing)))
    corpus = a.load_corpus(guard)
    for path in p._target_tree_paths(corpus):
        guard.add(path.relative_to(root).as_posix())
    snapshot = p.translation_snapshot_sha256()
    require(snapshot == facts.get("translation_snapshot_sha256") == control.get("translation_snapshot_sha256")
            and a.CRITICAL == facts.get("source_critical_sha256") == control.get("source_critical_sha256"),
            "current source/target basis differs from the accepted master")
    require(p._target_tree_digest(p._target_tree_entries(corpus)) == facts.get("current_target_tree_sha256"),
            "current target tree differs from the accepted master")
    prepared = SimpleNamespace(guard=guard, snapshot=snapshot)
    qa, master = a.distinct_master_originals(guard)
    a.bind_master_role_input(prepared, qa, include_final_qa=False)
    master_input = a.bind_master_role_input(prepared, master, include_final_qa=True)
    manifest = a.document(guard.add_ref(master_input))
    require(manifest.get("current_successors") == request["current_successors"],
            "MASTER input and actual installation name different successor roots")
    for successor in request["current_successors"]:
        guard.add_ref(successor["delta"])
        for ref in successor["role_locks"].values():
            guard.add_ref(ref)
    # Selected readable inputs and exact semantic scripts, not old machine paths.
    a.watch_selection_origins(guard)
    for ref in manifest["inputs"]:
        if ref["path"].startswith("scripts/"):
            guard.add_ref(ref)
    def boundary():
        guard.verify()
        a.require_head(head)
    boundary()
    artifacts = None if check else p.build_expected_master_artifacts(
        corpus, critical_sha256=a.CRITICAL, translation_snapshot=snapshot)
    boundary()
    return guard, control, artifacts, dict(atomic_write=p.atomic_write_bytes,
        publish=platform_api.publish_noreplace, boundary=boundary)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path.cwd(), help="Git checkout (default: current directory)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="read-only byte check of the accepted delivery; refuse missing files")
    mode.add_argument("--rebuild", action="store_true", help="replay the original render in a checkout with the exact accepted inputs and code")
    args = parser.parse_args(argv)
    try:
        guard, control, artifacts, operations = (
            prepare(args.repository) if args.rebuild else prepare_delivery(args.repository, check=args.check)
        )
        result = (check_files(guard, control, boundary=operations["boundary"]) if args.check else
                  restore_files(guard, control, artifacts, **operations))
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        parser.exit(1, "REFUSED: " + str(exc) +
                    "\nNo public member was overwritten or removed; a complete published subset may remain.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
