"""Bounded, read-only witnesses for this reader delta; never installs artifacts."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data/editorial/m7/technical/final-reception"))
import check_current as a


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def refuse(label, action):
    try:
        action()
    except a.p.PipelineError as exc:
        print(json.dumps({"refused": label, "reason": str(exc)}, ensure_ascii=False))
    else:
        raise AssertionError("unexpected admission: " + label)


def main():
    reader = "data/editorial/m7/technical/final-reception/check_current.py"
    writer = "data/editorial/m7/technical/final-reception/write_steps.py"
    expected = {
        reader: "29C51279304D05751CE5B46940BF98D10069A56CB9E2F10A7CF003668EE5C4E9",
        writer: "1F7C0BEA5C849B68EA13754D44DF93FDD2696F04BC13B477DEEFAD3EFBF2EB0D",
        "scripts/novel_pipeline.py": "1A2BB912AEA78DCC677B859BF5576114D9C3A6DBAAF60629F7B2732F06780DC2",
        "scripts/master_note_text.py": "61C9BE28A7FAF62206FCE94E6D378939F3E6C3429AE0326B95ADC5869F521AB2",
        "scripts/read_master_chapter.py": "7D2B7CFC9FB7D1E495130FA63528BC0F705444C61320C74A7C20C27076250F20",
        "tests/test_m7_master_domain_witness.py": "067F13ABE69EFCF2D07E57885CB6402056E7CB542CE85CC028F22754C851DEF5",
    }
    for name, digest in expected.items():
        assert sha((ROOT / name).read_bytes()) == digest, name
    old = subprocess.check_output(["git", "--no-optional-locks", "show", "b6274baa8:" + reader], cwd=ROOT)
    assert sha(old) == "BBF945CFA93544B517469EEBA6042D296BC8CD65A86C290CC9C552DFDB805049"
    def functions(raw):
        return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
                if isinstance(n, ast.FunctionDef)}
    before, after = functions(old), functions((ROOT / reader).read_bytes())
    assert before.keys() == after.keys()
    changed = [name for name in before if before[name] != after[name]]
    assert changed == ["watch_selection_origins", "prepare_current"], changed
    assert subprocess.check_output(["git", "--no-optional-locks", "show", "b6274baa8:" + writer], cwd=ROOT) == (ROOT / writer).read_bytes()
    print(json.dumps({"changed_functions": changed, "writer_byte_identical_to_b6274baa8": True}))

    spec = importlib.util.spec_from_file_location("bounded_domain_witness", ROOT / "tests/test_m7_master_domain_witness.py")
    witness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(witness)
    samples = []
    build = a.p.build_expected_master_artifacts
    def audit_and_render(corpus, **kwargs):
        selection = copy.deepcopy(a.p._read_master_selection())
        guard = a.bounded.ReadGuard(a.p)
        guard.record_units()
        a.watch_selection_origins(guard, selection)
        cache = {}
        for row in selection["placements"]:
            a.p._master_external_text(row, cache)
        result = build(corpus, **kwargs)
        guard.verify()
        samples.append(selection)
        print(json.dumps({"real_preview": len(samples), "units": len(corpus.units),
                          "placements": len(selection["placements"]),
                          "composites": [r["target_id"] for r in selection["placements"] if "parts" in r],
                          "watched_files": len(guard.files),
                          "outputs": {name: sha(raw) for name, raw in result.items()}}, ensure_ascii=False))
        return result
    with patch.object(a.p, "build_expected_master_artifacts", side_effect=audit_and_render):
        for name in ("test_real_missing_keys_and_mixed_unit_title_without_touching_originals",
                     "test_frozen_v06_v08_composite_and_unmarked_apparatus_preview"):
            witness.RealMasterDomainWitness(name).debug()
    rows = [row for sample in samples for row in sample["placements"]]
    references = [(row, part) for row in rows for part in row.get("parts", [row])]
    composite = next(row for row in rows if "parts" in row)
    def watch(row):
        guard = a.bounded.ReadGuard(a.p)
        guard.record_units()
        a.watch_selection_origins(guard, {"placements": [row]})
        guard.verify()
    bad = copy.deepcopy(composite)
    bad["parts"][-1]["source"]["sha256"] = "0" * 64
    refuse("later real part: wrong whole-file SHA", lambda: watch(bad))
    bad = copy.deepcopy(composite)
    bad["parts"][-1]["reader_sha256"] = "0" * 64
    watch(bad)  # A watcher authenticates files; text authentication is the exporter's job.
    refuse("later real part: wrong text SHA", lambda: a.p._master_external_text(bad, {}))
    bad = copy.deepcopy(composite)
    bad["reader_sha256"] = "0" * 64
    refuse("real composite: wrong ordered-list SHA", lambda: a.p._master_external_text(bad, {}))
    bad = copy.deepcopy(composite)
    bad["parts"].reverse()
    refuse("real composite: reversed parts with unchanged SHA", lambda: a.p._master_external_text(bad, {}))

    pairs = [(r, x, s, y) for r, x in references for s, y in references
             if "pointer" in x["source"] and "pointer" in y["source"]
             and x["source"]["path"] == y["source"]["path"]
             and x["source"]["pointer"] != y["source"]["pointer"]
             and x["reader_sha256"] != y["reader_sha256"]]
    assert pairs, "real same-file/different-pointer witness absent"
    r, x, s, y = pairs[0]
    first, second = dict(x, target_id=r["target_id"]), dict(y, target_id=s["target_id"])
    cache = {}
    first_text = a.p._master_external_text(first, cache)
    second_text = a.p._master_external_text(second, cache)
    assert first_text != second_text and len(cache) == 1
    print(json.dumps({"same_file_distinct_pointers": x["source"]["path"],
                      "file_sha256": x["source"]["sha256"],
                      "fields": [{"pointer": p["source"]["pointer"], "reader_sha256": p["reader_sha256"]}
                                 for p in (x, y)]}, ensure_ascii=False))
    bad = copy.deepcopy(second)
    bad["source"]["pointer"] = first["source"]["pointer"]
    refuse("cached same file: wrong existing pointer", lambda: a.p._master_external_text(bad, cache))
    bad = copy.deepcopy(second)
    bad["source"]["sha256"] = "0" * 64
    refuse("cached same file: conflicting file SHA", lambda: a.p._master_external_text(bad, cache))
    for path in ("scripts/read_master_chapter.py", "../translation/en/units/SU-000001.json"):
        bad = copy.deepcopy(first)
        bad["source"]["path"] = path
        refuse("wrong domain/root: " + path, lambda: watch(bad))
    refuse("unaccepted en selection: no groups", lambda: a.verify_approved_en_successors(None, []))
    guard = a.bounded.ReadGuard(a.p)
    guard.record_units()
    refuse("unaccepted en group: absent real role roots", lambda: a.bind_en_role_locks(guard, {}, {}, {}, "0" * 64, "PROJECT"))
    for name, digest in expected.items():
        assert sha((ROOT / name).read_bytes()) == digest, "input changed during review: " + name
    print(json.dumps({"bounded_review_checks": "passed", "real_placements": len(rows),
                      "real_source_edges": len(references), "formal_outputs_written": False,
                      "new_literary_approval": False}))


if __name__ == "__main__":
    main()
