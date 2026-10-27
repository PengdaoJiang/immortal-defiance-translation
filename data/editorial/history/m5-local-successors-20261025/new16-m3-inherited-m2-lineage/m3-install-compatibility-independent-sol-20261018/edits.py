"""Exact private edits only. No formal write, accepted-state or cache."""
from pathlib import Path
import ast
import difflib
import hashlib

ROOT = Path(__file__).resolve().parents[4]
BASE_SHA = "01E28051AE44EB6F5556AABFE0F45BF98F1448FA646CBD1DEB262EE8ECB18486"


def build():
    path = ROOT / "scripts/novel_pipeline.py"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest().upper() == BASE_SHA
    source = raw.decode("utf-8-sig").replace("\r\n", "\n")
    old_carrier = '''        snapshot = load_json(_m2_locked_reference({key: current_m2.get(key) for key in ("path", "sha256")}))
'''
    new_carrier = '''        snapshot_ref = {key: current_m2.get(key) for key in ("path", "sha256")}
        try:
            snapshot = load_json(_m2_locked_reference(snapshot_ref))
        except PipelineError:
            # Only this exact signed immediate predecessor may replace a
            # historical logical snapshot; do not search archives by hash.
            if snapshot_ref["path"] != M2_NOMENCLATURE_SNAPSHOT_PATH.relative_to(ROOT).as_posix():
                raise
            live_m2 = load_json(M2_NOMENCLATURE_SNAPSHOT_PATH)
            originals, _ = _m2_accepted_successor_evidence(live_m2, receipts)
            prior_raw = originals[M2_NOMENCLATURE_SNAPSHOT_PATH]
            if snapshot_ref["sha256"] != sha256_bytes(prior_raw):
                raise PipelineError("current statement is not bound to the exact accepted M2 predecessor")
            snapshot = json.loads(prior_raw)
'''
    old_hop = '''        if (prior_path.read_bytes() != earlier[M2_NOMENCLATURE_SNAPSHOT_PATH]
                or earlier_doc.get("status") != "captured"
                or earlier_doc.get("source_critical_sha256") != old.get("source_critical_sha256")):
            raise PipelineError("M3 older M2 input is not the exact same-source signed predecessor")
        originals = earlier
'''
    new_hop = '''        if (prior_path.read_bytes() != earlier[M2_NOMENCLATURE_SNAPSHOT_PATH]
                or earlier_doc.get("status") != "captured"):
            raise PipelineError("M3 older M2 input is not the exact signed predecessor")
        if earlier_doc.get("source_critical_sha256") != old.get("source_critical_sha256"):
            # This must be the original source endpoint reached through the
            # current accepted PROJECT, with its own exact 24 and real M1 rows.
            endpoint, source_history, source_root, source_originals, watched = _m2_source_evidence_endpoint(
                snapshot, receipts, snapshot["source_critical_sha256"])
            if (endpoint != old or source_originals != earlier
                    or source_root != (ROOT / root).resolve()):
                raise PipelineError("M3 older M2 input does not match the signed source endpoint")
            checked, _ = _m2_accepted_successor_evidence(old, source_history,
                _m2_acceptance_reuse=_m2_acceptance_reuse)
            if checked != earlier:
                raise PipelineError("M3 source endpoint predecessor bytes changed")
            for ref in watched:
                _m2_locked_reference(ref)
        originals = earlier
'''
    assert source.count(old_carrier) == source.count(old_hop) == 1
    candidate = source.replace(old_carrier, new_carrier).replace(old_hop, new_hop)
    before = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(source).body if hasattr(n, "name")}
    after = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(candidate).body if hasattr(n, "name")}
    assert before.keys() == after.keys()
    assert {n for n in before if before[n] != after[n]} == {"_m3_locked_package_predecessor_context", "_m3_inherited_m2_input_sha256"}
    patch = "".join(difflib.unified_diff(source.splitlines(keepends=True), candidate.splitlines(keepends=True),
        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    return candidate, patch


if __name__ == "__main__":
    import json
    candidate, patch = build()
    print(json.dumps({"candidate_lf_sha256": hashlib.sha256(candidate.encode()).hexdigest().upper(), "patch": patch}, ensure_ascii=True))
