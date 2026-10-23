"""Eight real allocated edits, four affected M1 packages; no build or installation."""
from pathlib import Path
import ast
import copy
import csv
import hashlib
import io
import json
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path[:0] = [str(ROOT), str(HERE)]
from scripts import novel_pipeline as live
from prepare_components import candidate_source, PRIOR, BASE
source, candidate, helpers = candidate_source()
exec(compile(helpers, "frozen-two-components", "exec"), live.__dict__)
READS, CASES = {}, []
ALLOCATION = "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-allocation-20261022"
CONFIRM = "build/native-construction/m4-bilingual-counter-20261018/m5-eight-source-author-confirmation-20261022"
def digest(raw): return hashlib.sha256(raw).hexdigest().upper()
def read(relative):
    raw = (ROOT / relative).read_bytes()
    READS[relative] = raw
    return raw
def document(relative): return json.loads(read(relative))
reviewed = document(ALLOCATION + "/patches.append.json")
assert digest(READS[ALLOCATION + "/patches.append.json"]) == "BE48635E5075C3423F8C4C84E3BAC37A1AA404B4582DB8F508BC3613CED6F7E2"
mapping = document(ALLOCATION + "/allocation-and-append-map.json")
assert digest(read(ALLOCATION + "/output-locks.json")) == "93051BDD73131FFDB624BDA4049FFD2C15564477C8244B36CB5401EB5261A5A6"
for label in (ALLOCATION, CONFIRM):
    locks = document(label + "/output-locks.json")
    for ref in locks.get("outputs", locks.get("files", [])):
        assert digest(read(ref["path"])) == ref["sha256"], ref["path"]
config = document("project.json")
chains = {}
registry_path = "data/governance/task-receipts.tsv"
rows = list(csv.DictReader(io.StringIO(read(registry_path).decode("utf-8")), delimiter="\t"))
by_id = {row["receipt_id"]: row for row in rows}
affected = {change["affected_m1_batch"] for change in mapping["changes"]}
assert affected == {"M1-V01-01", "M1-V01-04", "M1-V01-05", "M1-V02-01"}
for batch in sorted(affected | {"M1-V01-02"}):
    arows = [row for row in rows if row["stage"] == "M1" and row["scope_id"] == batch
             and row["role"] == "adjudicator" and row["status"] == "accepted"]
    assert len(arows) == 1
    a = arows[0]
    c, producer_row = by_id[a["review_of_receipt_id"]], by_id[by_id[a["review_of_receipt_id"]]["review_of_receipt_id"]]
    producer = document(producer_row["output_path"])
    prior = document(producer["input_manifest_path"])
    chains[batch] = (producer_row, c, a, producer, prior)
selected_ids = [row["receipt_id"] for p, c, a, _, _ in chains.values() for row in (p, c, a)]
selected_reader = read
receipts = live._pipeline_governance.validate_selected_task_receipts(selected_ids, workspace_root=ROOT, byte_reader=read)
assert receipts["valid"], receipts["errors"]
protected_paths = ["scripts/novel_pipeline.py", *live.M1_ALIGNMENT_INPUT_PATHS, "data/alignment/zh-review.tsv",
                   "data/editorial/m2-chinese-nomenclature-snapshot.json", "data/editorial/m3-english-naming-snapshot.json", registry_path]
protected_before = {path: digest(read(path)) for path in protected_paths}

# Reuse the previous component tests without running their old import-time
# baseline assumptions, fixtures or __main__ writes in the frozen directory.
tree = ast.parse((PRIOR / "targeted_tests.py").read_text(encoding="utf-8"))
node = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Components")
env = globals().copy()
exec(compile(ast.Module(body=[node], type_ignores=[]), "frozen-component-tests", "exec"), env)
PriorComponents = env["Components"]

class Components(PriorComponents):
    def setUp(self):
        self.fixture = tempfile.TemporaryDirectory(prefix="eight-source-fixture-", dir=HERE)
        self.fixture_root = Path(self.fixture.name)
        editorial = self.fixture_root / "data/editorial"
        editorial.mkdir(parents=True)
        header = {key: copy.deepcopy(value) for key, value in reviewed.items() if key != "patches"}
        self.before = {**header, "patches": [{"patch_id": "FIXTURE-ONLY-OLD", "issue_id": "ISSUE-FIXTURE-ONLY-OLD",
            "status": "proposed", "kind": "replace_line", "source_line": 10, "expected": "fixture old", "replacement": ["fixture new"], "reason": "fixture"}]}
        self.after = copy.deepcopy(self.before)
        self.after["patches"] += [{**copy.deepcopy(patch), "status": "approved"} for patch in reviewed["patches"]]
        issues = [{**dict.fromkeys(live.ISSUE_HEADER, ""), "issue_id": patch["issue_id"]} for patch in self.after["patches"]]
        (editorial / "issues.tsv").write_text(live._tsv_rows_text(live.ISSUE_HEADER, issues), encoding="utf-8")

    def test_exact_four(self):
        actual = self.delta()
        self.assertEqual([patch["source_line"] for patch in actual], [276,1753,1783,2060,2280,2281,2285,2288])
        self.assertEqual([patch["patch_id"] for patch in actual], [patch["patch_id"] for patch in reviewed["patches"]])
        self.assertTrue(all(patch["status"] == "proposed" for patch in reviewed["patches"]))
        CASES.append({"case": "exact eight assigned IDs and payload; approved state only in disposable fixture", "outcome": "equal"})

    def test_existing_patch_engine(self):
        lines = ["fixture untouched"] * 2289
        for patch in reviewed["patches"]: lines[patch["source_line"] - 1] = patch["expected"]
        (self.fixture_root / "data/editorial/patches.json").write_text(json.dumps(self.after, ensure_ascii=False), encoding="utf-8")
        with mock.patch.object(live, "ROOT", self.fixture_root): result, _ = live.apply_patches(lines, config)
        self.assertEqual(len(lines), len(result))
        targets = {patch["source_line"]: patch for patch in reviewed["patches"]}
        for number, record in enumerate(result, 1):
            self.assertEqual(record.text, targets[number]["replacement"][0] if number in targets else "fixture untouched")
        CASES.append({"case": "existing patch engine eight exact lines; synthetic surroundings only", "outcome": "equal"})

    def test_changed_m1_dependencies(self):
        super().test_changed_m1_dependencies()
        batch = "M1-V02-01"
        current = copy.deepcopy(chains[batch][4])
        count = 0
        for scope in current["scope_inputs"]:
            for paragraph in scope["paragraphs"]:
                patch = next((patch for patch in reviewed["patches"] if patch["source_line"] == paragraph["source_line"]), None)
                if patch:
                    paragraph["critical_sha256"] = digest(patch["replacement"][0].encode())
                    paragraph["patch_ids"] = [patch["patch_id"]]
                    count += 1
        self.assertEqual(count, 4)
        with self.assertRaises(live.PipelineError): self.inherit(batch, current=current)
        CASES.append({"case": "actual four corrected paragraph metadata in M1-V02-01 needs real successor", "outcome": "rejected"})

    def test_actual_433_plus_eight_and_exact_existing_issue_ids(self):
        before = document("data/editorial/patches.json")
        after = {**copy.deepcopy(before), "patches": copy.deepcopy(before["patches"]) + [{**copy.deepcopy(p), "status": "approved"} for p in reviewed["patches"]]}
        old_issues = list(csv.DictReader(io.StringIO(read("data/editorial/issues.tsv").decode("utf-8-sig")), delimiter="\t"))
        append = list(csv.DictReader(io.StringIO(read(ALLOCATION + "/issues.append.tsv").decode("utf-8-sig")), delimiter="\t"))
        path = self.fixture_root / "data/editorial/issues.tsv"
        path.write_text(live._tsv_rows_text(live.ISSUE_HEADER, old_issues + append), encoding="utf-8")
        with mock.patch.object(live, "ROOT", self.fixture_root):
            self.assertEqual(live._source_anchored_patch_delta(before, after, reviewed, config), after["patches"][433:])
        self.assertEqual(len(after["patches"]), 441)
        CASES.append({"case": "actual old433 + exact8; private issue145; necessary comparison only", "outcome": "equal"})

    def test_assigned_patch_and_issue_ids_cannot_be_renamed(self):
        for field in ("patch_id", "issue_id"):
            after = copy.deepcopy(self.after)
            # Another already-existing fixture issue is syntactically valid,
            # but cannot replace the one locked by the confirmed allocation.
            after["patches"][1][field] = "RENAMED-ONLY" if field == "patch_id" else self.before["patches"][0]["issue_id"]
            with self.assertRaises(live.PipelineError): self.delta(after=after)
            CASES.append({"case": "confirmed allocated " + field + " rename", "outcome": "rejected"})

    def test_reviewed_append_header_does_not_relax_formal_policy_or_baseline(self):
        before, after = copy.deepcopy(self.before), copy.deepcopy(self.after)
        before["policy"] = after["policy"] = "retain exact old policy"
        self.assertEqual(len(self.delta(before, after, reviewed)), 8)
        for label, mutate in [
            ("formal policy drift", lambda a, e: a.__setitem__("policy", "changed")),
            ("reviewed extra policy conflicts", lambda a, e: e.__setitem__("policy", "different")),
            ("reviewed missing required baseline", lambda a, e: e.pop("baseline_sha256")),
            ("reviewed unknown header", lambda a, e: e.__setitem__("not_formal", "invented")),
        ]:
            actual, expected = copy.deepcopy(after), copy.deepcopy(reviewed)
            mutate(actual, expected)
            with self.assertRaises(live.PipelineError): self.delta(before, actual, expected)
            CASES.append({"case": label, "outcome": "rejected"})
        CASES.append({"case": "reviewed three-key append header preserves full formal policy", "outcome": "equal"})


def local_interface_facts():
    paragraphs = document(ALLOCATION + "/source-neighbors.json")["paragraphs"]
    by_paragraph = {row["paragraph_id"]: row for row in paragraphs}
    by_scope = {scope["scope_id"]: scope for _, _, _, _, manifest in chains.values() for scope in manifest["scope_inputs"]}
    future = []
    for change, patch in zip(mapping["changes"], reviewed["patches"], strict=True):
        row = by_paragraph[change["paragraph_id"]]
        self_scope = by_scope[change["source_unit_id"]]
        canonical = next(paragraph for paragraph in self_scope["paragraphs"] if paragraph["paragraph_id"] == change["paragraph_id"])
        assert row["source_line"] == canonical["source_line"] == patch["source_line"]
        assert row["zh_critical"] == row["zh_diplomatic"] == patch["expected"]
        assert row["critical_sha256"] == canonical["critical_sha256"] == change["current_critical_sha256"]
        future.append({"paragraph_id": change["paragraph_id"], "source_line": change["source_line"],
                       "batch_id": change["affected_m1_batch"], "patch_id": patch["patch_id"],
                       "before_paragraph_sha256": canonical["critical_sha256"],
                       "reviewed_after_paragraph_sha256": digest(patch["replacement"][0].encode()),
                       "not_a_generated_successor": True})
    old_issues = {row["issue_id"]: row for row in csv.DictReader(io.StringIO(read("data/editorial/issues.tsv").decode("utf-8-sig")), delimiter="\t")}
    assert all(old_issues[row["issue_id"]] == row for row in mapping["retained_issue_rows"])
    scopes = list(csv.DictReader(io.StringIO(read(ALLOCATION + "/issue-scopes.append.tsv").decode("utf-8-sig")), delimiter="\t"))
    assert next(row for row in scopes if row["issue_id"] == "ISSUE-M5-20261022-L2285")["relation"] == "unresolved-source-condition"
    return {"scope": "Eight exact payload / four real old M1 package interfaces; not generated source or new acceptance",
            "actual_affected_batches": sorted(affected), "targets": future,
            "old_packages": [{"batch_id": batch, "producer": {"path": p["output_path"], "sha256": p["output_sha256"]},
                "canonical_input": producer["input_manifest_path"], "canonical_input_sha256": p["input_sha256"],
                "old_chain_ids": [p["receipt_id"], c["receipt_id"], a["receipt_id"]]} for batch, (p,c,a,producer,_) in chains.items()],
            "retained": ["SU5 L264 issue", "SU55 composite chapter boundary", "SU60 P25 remainder/hold"],
            "topology_not_generated": True, "M2_same_source_guard_unchanged": True}

if __name__ == "__main__":
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Components))
    facts = local_interface_facts()
    protected_after = {path: digest((ROOT / path).read_bytes()) for path in protected_paths}
    assert protected_after == protected_before
    for case in CASES:
        case["case"] = case["case"].replace("fifth correction", "ninth correction")
    evidence = {"component_only": True, "methods": result.testsRun, "cases": CASES, "case_count": len(CASES),
                "failures": len(result.failures), "errors": len(result.errors), "formal_protection": protected_after,
                "base_raw_sha256": BASE, "virtual_candidate_lf_sha256": digest(candidate.encode()),
                "ast_changes": "Exactly two added functions, no changed original AST or production callsite", **facts}
    (HERE / "test-results.log").write_text(stream.getvalue(), encoding="utf-8", newline="\n")
    (HERE / "bounded-results.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    inputs = {"files": [{"path": path, "sha256": digest(raw), "bytes": len(raw)} for path, raw in sorted(READS.items())]}
    (HERE / "test-input-locks.json").write_text(json.dumps(inputs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(stream.getvalue())
    print(json.dumps({"methods": result.testsRun, "cases": len(CASES), "failures": len(result.failures), "errors": len(result.errors)}))
    raise SystemExit(not result.wasSuccessful())
