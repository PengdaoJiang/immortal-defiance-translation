"""Read the current accepted M4 boundary for the existing M5 freeze operation.

This is a bounded reuse of a specific real, already accepted chain. It does not
issue or accept a literary receipt. Unknown, changed, or incomplete inputs fail.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, NamedTuple

M4_INPUT = "data/editorial/pilots/attempts/M4-next-locals-20261028/input-manifest.json"
STYLE_INPUT = "data/editorial/pilots/attempts/M4-next-locals-20261028/style-input-manifest.install-binding.json"
M4_HISTORY = "data/editorial/history/m3-completed-checkpoint-20261018/original-evidence/milestones-FB6FF927898B.json"
M4_HISTORY_SHA = "FB6FF927898BB8461C3587AB3A43E1F24AD9D49CA6A4AE63EF726D8CCC3F9322"
M4_ROW_SHA = "F7D72C8E22D4840FD9AE60B0D06C27056F9563F57D3ECF6962F55708FDC6DFE7"
M4_PREDECESSOR_COMMIT = "7fe5fcf391b98c49029e333b708c25ec779377dc"
M4_CHAIN_IDS = {
    "data/editorial/m2-chinese-nomenclature-snapshot.json": ("RCP-20261025-7731", "RCP-20261025-7732", "RCP-20261025-7733"),
    "data/editorial/m3-english-naming-snapshot.json": ("RCP-20261027-0005", "RCP-20261027-0006", "RCP-20261027-0007"),
    "data/editorial/pilot-approval.json": ("RCP-20261027-0008", "RCP-20261027-0009", "RCP-20261027-0010"),
    "data/editorial/style-freeze.json": ("RCP-20261027-0011", "RCP-20261027-0012", "RCP-20261027-0013"),
}

M4_CHAIN_OUTPUTS = {
    "data/editorial/m2-chinese-nomenclature-snapshot.json": ("8A79B3AA7586BBCBFC01F2AF70EAB2E97EFE58FB8182F5666ECC7F2E618C8D43", "DF9CF0F6EFE32DA7A36896CE8A5313F57954ABDFAF4362DB36C06D066225C18A", "677B2A7ADDDDD1A5174E6A77FF50BECD6122E44592A0C6FE6A9943AF32162222"),
    "data/editorial/m3-english-naming-snapshot.json": ("93E169F3DDD016E6185027243ED1AFE61D955D76F51B93EF806633F2E8BA30D8", "5B38B4414B36EA4BC229CB3DEA6112E6920DE90D62C01CCFF26B5405E5295B5D", "2D5E55230EC07B7AB1B285A308BD94558C8424175A0E23A8484BA528B8D35376"),
    "data/editorial/pilot-approval.json": ("305D0BC6E2EC190B2CAC3435F83BB00681ED640A4A9A1D69B3265D418A51E893", "A7BF1D5B4C3D6478ED47DF462F1E799E754D4C185B0E64F347513DE428B1D959", "F5109DA4A48370609BD48E7FB3257E5E44E884B423FC2CAFA9478A1F0E9FAD02"),
    "data/editorial/style-freeze.json": ("0872D306E63322D896AD8480A12BCD4FDC2188D37760F5CE563488FD1E071F93", "6B6B5B4F47BE8F6CA0A638DF5A7DF6093A99E8C4830E0988B952BF7C11B060F8", "DCDC7CB70CD2608D726D1E340D26B9EFA7784C4074EF0877CF7C089865CD3C1E"),
}


class ReadGuard:
    """Freeze actual file identities and bytes across preparation and archive."""
    def __init__(self, p: Any):
        self.p = p
        self.root = Path(p.ROOT).resolve(strict=True)
        self.files: dict[str, tuple[str, tuple[int, ...]]] = {}
        self.unit_names: tuple[str, ...] | None = None
        self.git_views: list[Any] = []
        self.git_bindings: list[dict[str, str]] = []
        self.head: str | None = None

    @staticmethod
    def _signature(st: os.stat_result) -> tuple[int, ...]:
        return (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns)

    def _path(self, name: str) -> Path:
        if not isinstance(name, str) or not name or "\\" in name or ":" in name:
            raise self.p.PipelineError("M5 bounded read requires a canonical relative path")
        parts = name.split("/")
        if any(x in {"", ".", ".."} or x != x.rstrip(" .") for x in parts):
            raise self.p.PipelineError("M5 bounded read refuses an ambiguous path")
        path = self.root
        for part in parts:
            path /= part
            if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
                raise self.p.PipelineError("M5 bounded read refuses linked input paths")
        if not path.resolve().is_relative_to(self.root):
            raise self.p.PipelineError("M5 bounded read escapes the project")
        return path

    def add(self, name: str, expected: str | None = None) -> bytes:
        path = self._path(name)
        try:
            before = path.stat(); raw = path.read_bytes(); after = path.stat()
        except OSError as exc:
            raise self.p.PipelineError(f"M5 bounded input missing: {name}") from exc
        digest = hashlib.sha256(raw).hexdigest().upper()
        actual = (digest, self._signature(after))
        if self._signature(before) != self._signature(after) or (expected is not None and digest != expected):
            raise self.p.PipelineError(f"M5 bounded input changed or differs from its lock: {name}")
        if name in self.files and self.files[name] != actual:
            raise self.p.PipelineError(f"M5 bounded input changed during validation: {name}")
        self.files[name] = actual
        return raw

    def add_ref(self, ref: Any) -> bytes:
        if (not isinstance(ref, dict) or not isinstance(ref.get("path"), str)
                or not isinstance(ref.get("sha256"), str) or len(ref["sha256"]) != 64):
            raise self.p.PipelineError("M5 bounded evidence requires its actual path and SHA-256")
        raw = self.add(ref["path"], ref["sha256"])
        if "bytes" in ref and (type(ref["bytes"]) is not int or len(raw) != ref["bytes"]):
            raise self.p.PipelineError("M5 bounded evidence has the wrong byte length")
        return raw

    def record_units(self) -> None:
        self.unit_names = tuple(sorted(p.name for p in (self.root / "translation/en/units").glob("*.json")))

    def verify(self) -> None:
        if Path(self.p.ROOT).resolve(strict=True) != self.root:
            raise self.p.PipelineError("M5 bounded project root changed")
        if self.unit_names != tuple(sorted(p.name for p in (self.root / "translation/en/units").glob("*.json"))):
            raise self.p.PipelineError("M5 target file membership changed during freezing")
        for name, (digest, signature) in tuple(self.files.items()):
            path = self._path(name)
            try:
                before = path.stat(); raw = path.read_bytes(); after = path.stat()
            except OSError as exc:
                raise self.p.PipelineError(f"M5 watched input disappeared: {name}") from exc
            if (self._signature(before) != signature or self._signature(after) != signature
                    or hashlib.sha256(raw).hexdigest().upper() != digest):
                raise self.p.PipelineError(f"M5 watched input drifted: {name}")
        for view in self.git_views:
            try:
                view.verify()
                head = type(view)._git(view, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
            except ValueError as exc:
                raise self.p.PipelineError("M5 historical input verification failed: " + str(exc)) from exc
            if head != self.head:
                raise self.p.PipelineError("M5 project HEAD changed during freezing")



def _cleanup_output_backups(backups: list[tuple[Path, Path | None]]) -> list[str]:
    """Try every disposable backup; never hide an earlier cleanup failure."""
    errors = []
    for path, backup in backups:
        if backup is not None:
            try:
                backup.unlink(missing_ok=True)
            except BaseException as exc:
                errors.append(f"cleanup output={path}, backup={backup}: {type(exc).__name__}: {exc}")
    return errors


@contextmanager
def output_transaction(guard: ReadGuard, paths: tuple[Path, ...]):
    """Prepare all backups before writes, then restore each output independently.

    A failed restore retains its backup for manual recovery. Cleanup after a
    successful commit is deliberately outside the rollback exception handler.
    """
    backups: list[tuple[Path, Path | None]] = []
    path: Path | None = None
    backup: Path | None = None
    try:
        for output in paths:
            path, backup = output, None
            relative = output.relative_to(guard.root).as_posix()
            path = guard._path(relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                fd, name = tempfile.mkstemp(prefix=".m5-rollback-", dir=path.parent)
                backup = Path(name)
                # Register even a partial backup so preparation failures clean it.
                backups.append((path, backup))
                os.close(fd)
                shutil.copyfile(path, backup)
            else:
                backups.append((path, None))
    except BaseException as exc:
        # The body has not run: replacing originals here would itself mutate them.
        errors = _cleanup_output_backups(backups)
        detail = f"M5 output backup preparation failed output={path}, backup={backup}: {type(exc).__name__}: {exc}"
        if errors:
            detail += "; " + "; ".join(errors)
        raise guard.p.PipelineError(detail) from exc

    try:
        yield
    except BaseException as exc:
        errors = []
        for path, backup in reversed(backups):
            try:
                if backup is None:
                    path.unlink(missing_ok=True)
                else:
                    os.replace(backup, path)
            except BaseException as restore_exc:
                errors.append(
                    f"restore output={path}, backup={backup}: "
                    f"{type(restore_exc).__name__}: {restore_exc}"
                    + ("; backup retained for recovery" if backup is not None else "")
                )
        if errors:
            # Do not clean retained backups, even when a different restore failed.
            raise guard.p.PipelineError(
                f"M5 output transaction failed: {type(exc).__name__}: {exc}; "
                + "; ".join(errors)
            ) from exc
        raise
    else:
        errors = _cleanup_output_backups(backups)
        if errors:
            raise guard.p.PipelineError(
                "M5 outputs committed successfully; backup cleanup failed (outputs were not rolled back): "
                + "; ".join(errors)
            )


def _json(raw: bytes, p: Any) -> dict[str, Any]:
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise p.PipelineError("M5 bounded locked JSON is invalid") from exc
    if not isinstance(value, dict):
        raise p.PipelineError("M5 bounded locked JSON root must be an object")
    return value


def _watch_receipts(p: Any, guard: ReadGuard, document: dict[str, Any]) -> dict[str, Any]:
    report = p._validate_document_receipts(document)
    if not report.get("valid"):
        raise p.PipelineError("M5 bounded selected receipt outputs are invalid: " + "; ".join(report.get("errors", [])[:3]))
    guard.add("data/governance/task-receipts.tsv", report.get("registry_sha256"))
    for rid in report.get("validated_output_receipt_ids", []):
        row = report["by_id"][rid]
        guard.add(row["output_path"], row["output_sha256"])
    return report


class PreparedM5(NamedTuple):
    corpus: Any
    critical: str
    upstream_row: dict[str, Any]
    translation: dict[str, Any]
    issues: dict[str, Any]
    guard: ReadGuard


def evidence_note(prepared: PreparedM5, machine_facts: dict[str, bool], *, stage: str = "M5") -> str:
    """Record what was actually checked; the old row is compatibility evidence only."""
    guard = prepared.guard
    guard.verify()
    payload = {
        "contract": f"{stage.lower()}-current-bounded-inheritance-v1",
        "critical_sha256": prepared.critical,
        "m4_original_row": {"path": M4_HISTORY, "file_sha256": M4_HISTORY_SHA,
                            "row_sha256": M4_ROW_SHA,
                            "original_source_critical_sha256": "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A",
                            "role": "compatibility only; not a current B180 build report"},
        "current_receipt_chains": {key: [{"receipt_id": rid, "output_sha256": digest}
            for rid, digest in zip(ids, M4_CHAIN_OUTPUTS[key])]
            for key, ids in M4_CHAIN_IDS.items()},
        "historical_git_files": list(guard.git_bindings),
        "watched_current_files": [{"path": name, "sha256": info[0]}
                                   for name, info in sorted(guard.files.items())],
        f"{stage.lower()}_machine_facts": dict(machine_facts),
        "limitations": f"Does not assert M0-M3 full revalidation, historical B180 report recovery, or {stage} literary acceptance.",
    }
    if stage == "M6":
        payload["accepted_m5_evidence_digest"] = prepared.upstream_row["evidence_digest"]
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def prepare(p: Any) -> PreparedM5:
    """Recheck actual accepted M4 edges, then original complete M5 quality inputs."""
    try:
        from . import editorial_delta as editorial
    except ImportError:
        import editorial_delta as editorial
    try:
        return _prepare(p, editorial)
    except editorial.EditorialDeltaError as exc:
        raise p.PipelineError("M5 bounded editorial evidence invalid: " + str(exc)) from exc


def _prepare_upstream(p: Any, editorial: Any) -> tuple[Any, str, dict[str, Any], ReadGuard, dict[str, Any]]:
    guard = ReadGuard(p)
    # These exact executable validator sources are part of the checked read set.
    for code in ("scripts/novel_pipeline.py", "scripts/m5_bounded_freeze.py",
                 "scripts/editorial_delta.py", "scripts/pipeline_governance.py",
                 "scripts/project_paths.py", "scripts/m2_recall_projection.py",
                 "scripts/m3_m2_validation_reuse.py"):
        guard.add(code)
    guard.add("project.json")
    config = p.load_config()
    for name in (config["source_path"], config["cleaning_log_path"], "data/source/baseline.json", "data/editorial/patches.json", "data/editorial/issues.tsv", "data/editorial/issue-scopes.tsv", "data/editorial/typo-candidates.tsv", "data/alignment/zh-review.tsv", "data/editorial/milestones.json", "data/editorial/translation-volume-plan.tsv", "data/editorial/gate.json", "data/editorial/delivery-gate.json", "data/governance/task-receipts.tsv"):
        guard.add(name)
    p.validate_baseline_manifest(config)
    _, _, _, _, corpus, critical = p._current_corpus_for_assembly()
    contract = p.validate_milestone_contract()
    volume_plan = p.validate_translation_volume_plan(corpus)
    if not volume_plan.get("valid"):
        raise p.PipelineError("M5 bounded volume plan is invalid")
    # Existing selected-receipt validator proves actual M2/M3 and M4 P/C/A.
    controls = editorial.read_accepted_editorial_controls(guard.root)
    for ref in controls["bindings"]:
        guard.add_ref(ref)
    for name, ids in M4_CHAIN_IDS.items():
        chain = controls["chains"].get(name, {})
        if (tuple(row.get("receipt_id") for row in chain.get("receipts", ())) != ids
                or tuple(row.get("output_sha256") for row in chain.get("receipts", ())) != M4_CHAIN_OUTPUTS[name]):
            raise p.PipelineError("M5 bounded upstream requires the exact existing accepted M2/M3/M4 chain")
    pilot_doc = controls["controls"]["data/editorial/pilot-approval.json"]
    style_doc = controls["controls"]["data/editorial/style-freeze.json"]
    m2_doc = controls["controls"]["data/editorial/m2-chinese-nomenclature-snapshot.json"]
    m3_doc = controls["controls"]["data/editorial/m3-english-naming-snapshot.json"]
    pilot_chain = controls["chains"]["data/editorial/pilot-approval.json"]["receipts"]
    style_chain = controls["chains"]["data/editorial/style-freeze.json"]["receipts"]
    m3_chain = controls["chains"]["data/editorial/m3-english-naming-snapshot.json"]["receipts"]
    m4_input = _json(guard.add(M4_INPUT, pilot_chain[0]["input_sha256"]), p)
    style_input = _json(guard.add(STYLE_INPUT, style_chain[0]["input_sha256"]), p)
    # Every explicit historical dependency is checked by its signed bytes,
    # not re-decided or silently resolved against a current same-name control.
    for key in ("actual_completed_PROJECT_recovery", "pilot_content_candidate", "style_content_candidate"):
        guard.add_ref(m4_input.get(key))
    for key, count in (("unchanged_guide_taste_termbase", 3), ("actual_unbound_author_appends", 2)):
        values = m4_input.get(key)
        if not isinstance(values, list) or len(values) != count:
            raise p.PipelineError("M5 M4 signed input dependencies are incomplete: " + key)
        for ref in values:
            guard.add_ref(ref)
    old_pca = m4_input.get("old_real_M4_PCA")
    if not isinstance(old_pca, list) or len(old_pca) != 6:
        raise p.PipelineError("M5 inherited M4 requires its six exact prior role outputs")
    prior_report = _watch_receipts(p, guard, {"references": old_pca})
    for ref in old_pca:
        actual = prior_report["by_id"].get(ref.get("receipt_id"), {})
        if any(actual.get(k) != v for k, v in ref.items()):
            raise p.PipelineError("M5 inherited prior M4 role differs from signed input")
        guard.add(ref["output_path"], ref["output_sha256"])
    for key in ("original_reviewed_style_input_manifest", "old_reviewed_pilot_raw", "corrected_pilot_raw",
                "old_reviewed_style_candidate", "corrected_style_candidate"):
        guard.add_ref(style_input.get(key))
    original_style = style_input.get("original_complete_style_PCA")
    if not isinstance(original_style, list) or len(original_style) != 3:
        raise p.PipelineError("M5 inherited original style outputs are incomplete")
    for ref in original_style:
        guard.add_ref(ref)
    historical = m4_input.get("old_exact_controls")
    if not isinstance(historical, list) or len(historical) != 2:
        raise p.PipelineError("M5 inherited historical controls are incomplete")
    old_commit = "ce592febedd70fd88947b8b4da36a708eea02119"
    if {ref.get("path") for ref in historical if isinstance(ref, dict)} != {
            "data/editorial/pilot-approval.json", "data/editorial/style-freeze.json"}:
        raise p.PipelineError("M5 inherited historical control identities differ")
    for ref in historical:
        if ref.get("commit") != old_commit:
            raise p.PipelineError("M5 inherited historical control commit differs")
        view = editorial.GitPinnedEditorialView(guard.root,
            [{"path": ref["path"], "storage_path": ref["path"], "sha256": ref["sha256"]}],
            commit_oid=old_commit)
        raw = view.read_bytes(ref["path"])
        if type(ref.get("bytes")) is not int or len(raw) != ref["bytes"]:
            raise p.PipelineError("M5 inherited historical control length differs")
        guard.git_views.append(view)
        guard.git_bindings.append({"commit": old_commit, "path": ref["path"], "sha256": ref["sha256"]})
    if (m4_input.get("source_critical_sha256") != critical
            or pilot_doc.get("source_critical_sha256") != critical
            or m2_doc.get("source_critical_sha256") != critical or m3_doc.get("source_critical_sha256") != critical):
        raise p.PipelineError("M5 source differs from the accepted M2/M3/M4 source")
    for key, name in (("actual_current_M2_snapshot", "data/editorial/m2-chinese-nomenclature-snapshot.json"),
                      ("actual_current_M3_snapshot", "data/editorial/m3-english-naming-snapshot.json"),
                      ("current_nomenclature_manifest", "data/nomenclature/manifest.json")):
        ref = m4_input.get(key)
        if not isinstance(ref, dict) or ref.get("path") != name:
            raise p.PipelineError("M5 M4 producer input lacks the exact upstream control")
        guard.add_ref(ref)
    m3_ref = m4_input.get("PROJECT_input_manifest")
    if not isinstance(m3_ref, dict) or m3_ref.get("sha256") != m3_chain[0]["input_sha256"]:
        raise p.PipelineError("M5 M4 producer does not bind the actual accepted M3 input")
    listed_pca = m4_input.get("actual_current_PROJECT_PCA")
    if (not isinstance(listed_pca, list) or len(listed_pca) != 3
            or any(not isinstance(ref, dict) or any(actual.get(key) != value for key, value in ref.items())
                   for ref, actual in zip(listed_pca, m3_chain))):
        raise p.PipelineError("M5 M4 producer does not bind the actual M3 P/C/A")
    m3_input = _json(guard.add_ref(m3_ref), p)
    if (m3_input.get("m3_project_subject_sha256") != p.governed_subject_sha256(m3_doc)
            or m3_input.get("m3_project_subject_payload") != p.governed_subject_payload(m3_doc)
            or m4_input.get("PROJECT_subject_sha256") != p.governed_subject_sha256(m3_doc)):
        raise p.PipelineError("M5 current M3 snapshot differs from its signed PROJECT subject")
    expected_semantics = {"data/nomenclature/manifest.json", "data/nomenclature/n0-inventory-coverage.tsv", "data/research/sources.tsv"}
    expected_semantics |= {f"data/nomenclature/{name}.tsv" for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    expected_semantics |= {f"data/termbase/{name}.tsv" for name in p.TERMBASE_TABLE_SCHEMAS}
    formal = m3_input.get("formal_poststate_files")
    if not isinstance(formal, list):
        raise p.PipelineError("M5 M3 signed formal projection locks are missing")
    selected = [ref for ref in formal if isinstance(ref, dict) and ref.get("path") in expected_semantics]
    if len(selected) != len(expected_semantics) or {ref["path"] for ref in selected} != expected_semantics:
        raise p.PipelineError("M5 M3 signed semantic inputs are incomplete or duplicate")
    for ref in selected:
        guard.add_ref(ref)
    source_refs = m3_input.get("source_inputs")
    expected_source = {"project.json", config["source_path"], "data/editorial/patches.json", "data/source/baseline.json"}
    if (not isinstance(source_refs, list) or len(source_refs) != len(expected_source)
            or {ref.get("path") for ref in source_refs if isinstance(ref, dict)} != expected_source):
        raise p.PipelineError("M5 M3 signed source inputs differ")
    for ref in source_refs:
        guard.add_ref(ref)
    if style_input.get("corrected_pilot_raw", {}).get("sha256") != p.sha256_bytes(guard.add("data/editorial/pilot-approval.json")):
        raise p.PipelineError("M5 style input does not bind the actual accepted pilot")
    if style_input.get("corrected_style_candidate", {}).get("governed_subject_sha256") != p.governed_subject_sha256(style_doc):
        raise p.PipelineError("M5 style input does not bind the actual accepted style subject")
    prior_ref = m4_input.get("actual_current_M3_gate")
    if not isinstance(prior_ref, dict) or prior_ref.get("path") != "data/editorial/gate.json":
        raise p.PipelineError("M5 M4 input lacks the exact accepted pre-M4 gate")
    prior_view = editorial.GitPinnedEditorialView(guard.root, [{"path": prior_ref["path"], "storage_path": prior_ref["path"], "sha256": prior_ref["sha256"]}], commit_oid=M4_PREDECESSOR_COMMIT)
    prior_raw = prior_view.read_bytes(prior_ref["path"])
    if "bytes" in prior_ref and len(prior_raw) != prior_ref["bytes"]:
        raise p.PipelineError("M5 M4 input gate length differs")
    prior = _json(prior_raw, p)
    head = type(prior_view)._git(prior_view, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    type(prior_view)._git(prior_view, "merge-base", "--is-ancestor", M4_PREDECESSOR_COMMIT, head)
    guard.head = head; guard.git_views.append(prior_view)
    guard.git_bindings.append({"commit": M4_PREDECESSOR_COMMIT, "path": prior_ref["path"], "sha256": prior_ref["sha256"]})
    gate = _json(guard.add("data/editorial/gate.json"), p)
    decisions = p.validate_editorial_decisions(gate)
    locks = p.validate_gate_artifact_locks(gate, decisions)
    if not all(decisions.values()) or not all(locks["verified"].get(name) for name in decisions):
        raise p.PipelineError("M5 accepted upstream decisions or locks are incomplete")
    for key in decisions:
        if key not in {"pilot_translation_approved", "style_guide_frozen"}:
            if (prior.get("editorial_decisions", {}).get(key) is not True
                    or prior.get("artifact_locks", {}).get(key) != gate.get("artifact_locks", {}).get(key)):
                raise p.PipelineError("M5 current pre-M4 decision or its exact locks differ from the accepted M4 input")
    for refs in gate["artifact_locks"].values():
        for ref in refs:
            # Original validator above handles registered and legacy projections.
            # Separately watch physical bytes without interpreting its lock format.
            guard.add(ref["path"])
    _watch_receipts(p, guard, pilot_doc); _watch_receipts(p, guard, style_doc)
    pilot = p.validate_pilot_approval(corpus, critical, entry_authorized=True)
    style = p.validate_style_freeze(entry_authorized=True, pilot_report=pilot)
    if not pilot.get("valid") or not pilot.get("complete") or not style.get("valid") or not style.get("complete"):
        raise p.PipelineError("M5 current pilot/style P/C/A or original M4 validation failed")
    # Reuse an actual retained original M4 milestone row, not an invented QA report.
    original = _json(guard.add(M4_HISTORY, M4_HISTORY_SHA), p)
    matches = [row for row in original.get("milestones", []) if row.get("milestone_id") == "M4"]
    definition = next((row for row in contract["milestones"] if row["milestone_id"] == "M4"), None)
    if len(matches) != 1 or definition is None:
        raise p.PipelineError("M5 actual retained M4 milestone row is absent")
    row = matches[0]; payload = {key: value for key, value in row.items() if key != "evidence_digest"}
    if (p.canonical_payload_sha256(payload) != M4_ROW_SHA or row.get("evidence_digest") != M4_ROW_SHA
            or row.get("state") != "accepted" or row.get("dependencies") != {"M3": "accepted"}
            or row.get("title_zh") != definition["title_zh"] or row.get("machine_profile") != definition["machine_profile"]
            or row.get("machine_checks") != {"pilot_record_valid": pilot["valid"], "pilot_matrix_complete": pilot["complete"], "style_freeze_valid": style["valid"], "style_freeze_complete": style["complete"]}
            or row.get("progress") != {"current": len(pilot["approved_categories"]), "total": len(pilot["required_categories"]), "unit": "approved pilot categories"}
            or row.get("decisions") != {name: decisions[name] for name in definition["decision_names"]}
            or row.get("lock_groups") != {name: locks["states"][name] for name in definition["decision_names"]}
            or row.get("lock_state") != "verified" or row.get("machine_pass") is not True or row.get("blockers") != []):
        raise p.PipelineError("M5 actual retained M4 milestone does not match current verified M4 facts")
    return corpus, critical, row, guard, volume_plan


def _read_current_target(p: Any, corpus: Any, volume_plan: dict[str, Any], guard: ReadGuard,
                         *, m5_historical: bool) -> tuple[dict[str, Any], dict[str, Any]]:
    """Read today's target without binding it to an earlier accepted draft."""
    guard.record_units()
    entries = p._target_tree_entries(corpus)
    if len(corpus.units) != 2079 or len(corpus.volumes) != 13 or len(entries) != 2083:
        raise p.PipelineError("M5 bounded source/volume/target count differs from 2079/13/2083")
    if any(ref["sha256"] is None for ref in entries):
        raise p.PipelineError("M5 target tree contains missing files")
    for ref in entries:
        guard.add_ref(ref)
    package_doc = _json(guard.add("data/editorial/translation-work-packages.json"), p)
    _watch_receipts(p, guard, package_doc)
    metadata_source = p.build_metadata_source(corpus)
    translation = p.validate_translation_units(corpus, pilot_entry_authorized=True, formal_entry_authorized=True, validation_only=True)
    metadata = p.validate_metadata_translation(metadata_source, pilot_entry_authorized=True, formal_entry_authorized=True)
    packages = p.validate_translation_work_packages(corpus, volume_plan, metadata_source, translation, metadata, m5_historical=m5_historical)
    if not m5_historical and (packages.get("expected_packages") != 14 or packages.get("m5_produced_packages") != 14):
        raise p.PipelineError("M5 bounded production requires all 13 volumes and metadata packages")
    translation["metadata"], translation["work_packages"] = metadata, packages
    translation["valid"] = translation["valid"] and metadata["valid"] and packages["valid"]
    issues = p.validate_translation_issues(corpus)
    guard.verify()
    return translation, issues


def _prepare(p: Any, editorial: Any) -> PreparedM5:
    corpus, critical, row, guard, volume_plan = _prepare_upstream(p, editorial)
    translation, issues = _read_current_target(p, corpus, volume_plan, guard, m5_historical=False)
    facts = p._stage_machine_facts(quality_profile="full-draft-v1", corpus=corpus,
        translation_report=translation, metadata_report=translation["metadata"], translation_issues=issues)
    if not all(facts.values()):
        raise p.PipelineError("M5 quality profile is incomplete: " + str([name for name, ok in facts.items() if not ok]))
    return PreparedM5(corpus, critical, row, translation, issues, guard)


def prepare_m6(p: Any) -> PreparedM5:
    """Inherit the accepted immutable M5 tree; inspect the separate current M6 tree.

    The native historical snapshot validator replays M5's archive and receipts.
    Current M6 edits are not compared to M5's old target hashes or producer subject.
    Incomplete M6 quality is reportable here and still prevents actual freezing.
    """
    try:
        from . import editorial_delta as editorial
    except ImportError:
        import editorial_delta as editorial
    try:
        corpus, critical, m4_row, guard, plan = _prepare_upstream(p, editorial)
        delivery = p.validate_delivery_gate()
        if not (delivery["decisions"]["full_draft_accepted"]
                and delivery["artifact_locks"]["verified"]["full_draft_accepted"]):
            raise p.PipelineError("M6 requires the actual locked M5 acceptance")
        delivery_doc = _json(guard.add(p.DELIVERY_GATE_PATH.relative_to(p.ROOT).as_posix()), p)
        for ref in delivery_doc["artifact_locks"]["full_draft_accepted"]:
            guard.add_ref(ref)
        approval = _json(guard.add(p.FULL_DRAFT_APPROVAL_PATH.relative_to(p.ROOT).as_posix()), p)
        _watch_receipts(p, guard, approval)
        snapshot = _json(guard.add(p.M5_TARGET_SNAPSHOT_PATH.relative_to(p.ROOT).as_posix()), p)
        guard.add(p.M5_TARGET_ARCHIVE_PATH.relative_to(p.ROOT).as_posix())
        if (snapshot.get("status") != "frozen" or approval.get("status") != "approved"
                or approval.get("translation_snapshot_sha256") != snapshot.get("translation_snapshot_sha256")):
            raise p.PipelineError("M6 inherited M5 approval does not bind its exact frozen target")
        # Watch the actual archived M5 production outputs as well as today's M6
        # outputs; historical validation below checks their complete native chains.
        with p.zipfile.ZipFile(p.real_read_path(p.M5_TARGET_ARCHIVE_PATH), "r") as archive:
            archived_packages = _json(archive.read("data/editorial/translation-work-packages.json"), p)
        _watch_receipts(p, guard, archived_packages)
        translation, issues = _read_current_target(p, corpus, plan, guard, m5_historical=True)
        gate = _json(guard.add(p.GATE_PATH.relative_to(p.ROOT).as_posix()), p)
        upstream_decisions = p.validate_editorial_decisions(gate)
        upstream_locks = p.validate_gate_artifact_locks(gate, upstream_decisions)
        decisions = {**upstream_decisions, **delivery["decisions"]}
        locks = {"verified": {**upstream_locks["verified"], **delivery["artifact_locks"]["verified"]},
                 "states": {**upstream_locks["states"], **delivery["artifact_locks"]["states"]}}
        definitions = {row["milestone_id"]: row for row in p.validate_milestone_contract()["milestones"]}
        totals = p.build_translation_volume_rollup(corpus, translation, plan)["totals"]
        row, approval_report, snapshot_report = p._evaluate_m5_stage(
            audit={"critical": {"sha256": critical}}, corpus=corpus, volume_plan=plan,
            rows={"M4": m4_row}, definitions=definitions, delivery=delivery,
            decisions=decisions, locks=locks, translation_report=translation,
            translation_issues=issues, metadata=translation["metadata"], totals=totals,
            stable_historical_progress=True)
        guard.verify()
        if row["state"] != "accepted":
            raise p.PipelineError("M6 inherited M5 validation failed", report={
                "milestone": row, "approval": approval_report, "snapshot": snapshot_report})
        return PreparedM5(corpus, critical, row, translation, issues, guard)
    except (editorial.EditorialDeltaError, OSError, p.zipfile.BadZipFile, KeyError) as exc:
        raise p.PipelineError("M6 bounded evidence invalid: " + str(exc)) from exc
