"""Private, bounded component tests. No formal pipeline entry point is run."""
from __future__ import annotations

import ast
import copy
import csv
import difflib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from scripts import novel_pipeline as live

BASE = "4946CF6ECA18C65097FB166A4CC338B7FF5697F56C6074AC3F4AE304C88603A8"
P_PATH = "build/native-construction/m4-bilingual-counter-20261018/m5-local-source-repairs-20261022/patch-candidates.json"
READS: dict[str, bytes] = {}
CASES: list[dict] = []


def read(relative: str) -> bytes:
    raw = (ROOT / relative).read_bytes()
    READS[relative] = raw
    return raw


def document(relative: str) -> dict:
    return json.loads(read(relative))


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


source_bytes = read("scripts/novel_pipeline.py")
assert digest(source_bytes) == BASE
source = source_bytes.decode("utf-8").replace("\r\n", "\n")
helpers = (HERE / "source_delta_helpers.py").read_text(encoding="utf-8")
marker = "def _is_timezone_aware_iso8601(value: Any) -> bool:\n"
assert source.count(marker) == 1
candidate = source.replace(marker, helpers.rstrip() + "\n\n\n" + marker)
compile(candidate, "virtual-novel-pipeline.py", "exec")
original_ast, candidate_ast = ast.parse(source), ast.parse(candidate)
names = {"_source_anchored_patch_delta", "_m1_reconstruct_unchanged_input_sha256"}
added = [node for node in candidate_ast.body if isinstance(node, ast.FunctionDef) and node.name in names]
assert len(added) == 2
candidate_ast.body = [node for node in candidate_ast.body if node not in added]
assert ast.dump(original_ast, include_attributes=False) == ast.dump(candidate_ast, include_attributes=False)
# Add helpers in memory to the unchanged live module; no production fallback is installed.
exec(compile(helpers, str(HERE / "source_delta_helpers.py"), "exec"), live.__dict__)
reviewed = document(P_PATH)
assert digest(READS[P_PATH]) == "780D6326460FE50D99F369100CD85481DE7243EAD76A617BEB0BBAB8C9B5117A"
config = document("project.json")
chains = {}
registry_path = "data/governance/task-receipts.tsv"
rows = list(csv.DictReader(io.StringIO(read(registry_path).decode("utf-8")), delimiter="\t"))
for batch in ("M1-V01-01", "M1-V01-02", "M1-V01-04", "M1-V01-05"):
    adjudicators = [row for row in rows if row["stage"] == "M1" and row["scope_id"] == batch
                    and row["role"] == "adjudicator" and row["status"] == "accepted"]
    assert len(adjudicators) == 1
    by_id = {row["receipt_id"]: row for row in rows}
    a = adjudicators[0]
    c = by_id[a["review_of_receipt_id"]]
    p = by_id[c["review_of_receipt_id"]]
    producer = document(p["output_path"])
    old = document(producer["input_manifest_path"])
    chains[batch] = (p, c, a, producer, old)
selected_ids = [row["receipt_id"] for p, c, a, _, _ in chains.values() for row in (p, c, a)]


def selected_reader(relative: str) -> bytes:
    return read(relative)


receipts = live._pipeline_governance.validate_selected_task_receipts(
    selected_ids, workspace_root=ROOT, byte_reader=selected_reader,
)
assert receipts["valid"], receipts["errors"]
assert set(receipts["validated_output_receipt_ids"]) == set(selected_ids)
protected_paths = ["scripts/novel_pipeline.py", *live.M1_ALIGNMENT_INPUT_PATHS,
                   "data/alignment/zh-review.tsv", "data/editorial/m2-chinese-nomenclature-snapshot.json",
                   "data/editorial/m3-english-naming-snapshot.json", registry_path]
protected_before = {path: digest(read(path)) for path in protected_paths}


class Components(unittest.TestCase):
    def setUp(self):
        self.fixture = tempfile.TemporaryDirectory(prefix="component-fixture-", dir=HERE)
        self.fixture_root = Path(self.fixture.name)
        editorial = self.fixture_root / "data/editorial"
        editorial.mkdir(parents=True)
        with (editorial / "issues.tsv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(live.ISSUE_HEADER)
            for index in range(5):
                writer.writerow([f"ISSUE-FIXTURE-ONLY-{index}"] + [""] * (len(live.ISSUE_HEADER) - 1))
        self.before = {key: copy.deepcopy(value) for key, value in reviewed.items() if key != "patches"}
        self.before["patches"] = [{"patch_id": "FIXTURE-ONLY-OLD", "issue_id": "ISSUE-FIXTURE-ONLY-4",
                                  "status": "proposed", "kind": "replace_line", "source_line": 10,
                                  "expected": "fixture old", "replacement": ["fixture new"], "reason": "fixture"}]
        self.after = copy.deepcopy(self.before)
        for index, patch in enumerate(reviewed["patches"]):
            actual = copy.deepcopy(patch)
            actual.update(patch_id=f"FIXTURE-ONLY-NEW-{index}", issue_id=f"ISSUE-FIXTURE-ONLY-{index}", status="approved")
            self.after["patches"].append(actual)

    def tearDown(self):
        self.fixture.cleanup()

    def delta(self, before=None, after=None, expected=None):
        prior_root = live.ROOT
        try:
            live.ROOT = self.fixture_root
            return live._source_anchored_patch_delta(
                self.before if before is None else before,
                self.after if after is None else after,
                reviewed if expected is None else expected, config)
        finally:
            live.ROOT = prior_root

    def reject_delta(self, label, mutate):
        before, after, expected = map(copy.deepcopy, (self.before, self.after, reviewed))
        mutate(before, after, expected)
        with self.assertRaises(live.PipelineError):
            self.delta(before, after, expected)
        CASES.append({"case": label, "outcome": "rejected"})

    def inherit(self, batch="M1-V01-02", current=None, old=None, producer=None, report=None):
        p, c, a, real_producer, prior = chains[batch]
        return live._m1_reconstruct_unchanged_input_sha256(
            current=copy.deepcopy(prior) if current is None else current,
            predecessor=prior if old is None else old,
            producer=real_producer if producer is None else producer,
            receipts=receipts if report is None else report,
            producer_receipt_id=p["receipt_id"], review_receipt_id=c["receipt_id"], adjudication_receipt_id=a["receipt_id"])

    def test_exact_four(self):
        actual = self.delta()
        self.assertEqual([entry["source_line"] for entry in actual], [276, 1753, 1783, 2060])
        self.assertEqual([entry["status"] for entry in reviewed["patches"]], ["proposed"] * 4)
        self.assertTrue(all(entry["patch_id"] is None for entry in reviewed["patches"]))
        CASES.append({"case": "exact accepted payload; fixture IDs only", "outcome": "equal"})

    def test_current_no_delta_ledger(self):
        current = document("data/editorial/patches.json")
        self.assertEqual(len(current["patches"]), 433)
        approved = live.validate_patch_ledger(current, config)
        self.assertEqual(approved, [patch for patch in current["patches"] if patch["status"] == "approved"])
        CASES.append({"case": "existing current 433-record ledger; unchanged normal validator", "outcome": "equal",
                      "approved_records": len(approved)})

    def test_delta_rejections(self):
        for field, value in (("source_line", 277), ("expected", "wrong original"),
                             ("replacement", ["wrong correction"]), ("reason", "changed rationale"),
                             ("status", "proposed"), ("issue_id", "ISSUE-UNKNOWN"),
                             ("patch_id", "FIXTURE-ONLY-OLD"), ("depends_on", ["FIXTURE-ONLY-OLD"]),
                             ("replacement", ["split", "line"]), ("kind", "replace_text")):
            with self.subTest(field=field, value=value):
                self.reject_delta(f"delta {field}={value!r}", lambda b, a, e, k=field, v=value: a["patches"][1].__setitem__(k, v))
        for label, mutate in (
            ("wrong baseline", lambda b, a, e: a.__setitem__("baseline_sha256", "0" * 64)),
            ("old record rewrite", lambda b, a, e: a["patches"][0].__setitem__("reason", "rewrite")),
            ("missing correction", lambda b, a, e: a["patches"].pop()),
            ("fifth correction", lambda b, a, e: a["patches"].append({**a["patches"][1], "patch_id": "FIXTURE-ONLY-FIFTH", "source_line": 1791})),
            ("duplicate anchor", lambda b, a, e: a["patches"][2].__setitem__("source_line", 276)),
            ("reviewed assigned ID renamed", lambda b, a, e: e["patches"][0].__setitem__("patch_id", "FIXTURE-LOCKED-ID")),
            ("reviewed rejected", lambda b, a, e: e["patches"][0].__setitem__("status", "rejected")),
        ):
            with self.subTest(case=label):
                self.reject_delta(label, mutate)

    def test_existing_patch_engine(self):
        lines = ["fixture untouched"] * 2061
        for patch in reviewed["patches"]:
            lines[patch["source_line"] - 1] = patch["expected"]
        (self.fixture_root / "data/editorial/patches.json").write_text(json.dumps(self.after, ensure_ascii=False), encoding="utf-8")
        prior_root = live.ROOT
        try:
            live.ROOT = self.fixture_root
            result, _ = live.apply_patches(lines, config)
        finally:
            live.ROOT = prior_root
        self.assertEqual(len(lines), len(result))
        changed = {patch["source_line"]: patch for patch in self.after["patches"][1:]}
        for index, record in enumerate(result, start=1):
            self.assertEqual(record.text, changed[index]["replacement"][0] if index in changed else "fixture untouched")
        CASES.append({"case": "existing apply_patches exact four with synthetic non-novel surroundings", "outcome": "equal"})

    def test_old_unchanged_chain_and_no_delta(self):
        for batch, (p, c, a, producer, old) in chains.items():
            self.assertEqual(self.inherit(batch), p["input_sha256"])
            CASES.append({"case": f"existing real old chain {batch}; no delta", "outcome": "equal"})
        current = copy.deepcopy(chains["M1-V01-02"][4])
        for lock in current["locked_inputs"]:
            lock["sha256"] = "A" * 64
        self.assertEqual(self.inherit(current=current), chains["M1-V01-02"][0]["input_sha256"])
        CASES.append({"case": "unchanged full M1 scope with only four different ledger locks; necessary equality only", "outcome": "equal"})

    def test_existing_selected_receipt_byte_boundary(self):
        p, c, a, producer, old = chains["M1-V01-02"]
        for row in (p, c, a):
            def drifted_reader(relative):
                raw = selected_reader(relative)
                return raw + b"\nfixture byte drift\n" if relative == row["output_path"] else raw
            report = live._pipeline_governance.validate_selected_task_receipts(
                selected_ids, workspace_root=ROOT, byte_reader=drifted_reader)
            self.assertFalse(report["valid"])
            with self.assertRaises(live.PipelineError):
                self.inherit(report=report)
            CASES.append({"case": "actual selected " + row["role"] + " output-byte drift", "outcome": "rejected"})

    def test_changed_m1_dependencies(self):
        mutations = [
            ("actual paragraph critical", lambda m: m["scope_inputs"][0]["paragraphs"][0].__setitem__("critical_sha256", "F" * 64)),
            ("paragraph stable ID", lambda m: m["scope_inputs"][0]["paragraphs"][0].__setitem__("paragraph_id", "SU-999999-P0001")),
            ("paragraph anchor", lambda m: m["scope_inputs"][0]["paragraphs"][0].__setitem__("source_line", 999999)),
            ("paragraph patch IDs", lambda m: m["scope_inputs"][0]["paragraphs"][0].__setitem__("patch_ids", ["FIXTURE-ONLY"])),
            ("scope hash", lambda m: m["scope_inputs"][0].__setitem__("source_critical_sha256", "F" * 64)),
            ("previous neighbor hash", lambda m: m["scope_inputs"][0]["previous_scope"].__setitem__("source_critical_sha256", "F" * 64)),
            ("following neighbor identity", lambda m: m["scope_inputs"][0]["following_scope"].__setitem__("scope_id", "SU-999999")),
            ("batch scope missing", lambda m: m["scope_inputs"].pop()),
            ("extra lock", lambda m: m["locked_inputs"].append({"path": "unexpected", "sha256": "F" * 64})),
            ("duplicate lock", lambda m: m["locked_inputs"].__setitem__(1, m["locked_inputs"][0])),
            ("bad hash shape", lambda m: m["locked_inputs"][0].__setitem__("sha256", "anything")),
        ]
        for label, mutate in mutations:
            with self.subTest(case=label):
                current = copy.deepcopy(chains["M1-V01-02"][4])
                mutate(current)
                with self.assertRaises(live.PipelineError):
                    self.inherit(current=current)
                CASES.append({"case": label, "outcome": "rejected"})
        for batch in ("M1-V01-01", "M1-V01-04", "M1-V01-05"):
            current = copy.deepcopy(chains[batch][4])
            changed = 0
            for scope in current["scope_inputs"]:
                for paragraph in scope["paragraphs"]:
                    patch = next((p for p in reviewed["patches"] if p["source_line"] == paragraph["source_line"]), None)
                    if patch:
                        paragraph["critical_sha256"] = digest(patch["replacement"][0].encode())
                        changed += 1
            self.assertGreater(changed, 0)
            with self.assertRaises(live.PipelineError):
                self.inherit(batch, current=current)
            CASES.append({"case": f"actual corrected paragraph metadata in {batch}; needs genuine successor", "outcome": "rejected", "changed_paragraphs": changed})

    def test_chain_rejections(self):
        p, c, a, producer, old = chains["M1-V01-02"]
        for label, receipt_id, field, value in (
            ("same actual identity", c["receipt_id"], "task_id", p["task_id"]),
            ("wrong scope", a["receipt_id"], "scope_id", "M1-V01-01"),
            ("unaccepted", a["receipt_id"], "status", "unresolved"),
            ("wrong review edge", c["receipt_id"], "review_of_receipt_id", a["receipt_id"]),
            ("wrong old P input", p["receipt_id"], "input_sha256", "0" * 64),
            ("drifted P output hash", p["receipt_id"], "output_sha256", "0" * 64),
        ):
            with self.subTest(case=label):
                report = copy.deepcopy(receipts)
                report["by_id"][receipt_id][field] = value
                with self.assertRaises(live.PipelineError):
                    self.inherit(report=report)
                CASES.append({"case": label, "outcome": "rejected"})
        for label, mutate in (("uncovered bytes", lambda r: r["validated_output_receipt_ids"].remove(c["receipt_id"])),
                              ("invalid selected report", lambda r: r.__setitem__("valid", False))):
            report = copy.deepcopy(receipts)
            mutate(report)
            with self.assertRaises(live.PipelineError):
                self.inherit(report=report)
            CASES.append({"case": label, "outcome": "rejected"})
        altered = copy.deepcopy(producer)
        altered["scope_records"][0]["notes"] += " fixture alteration"
        with self.assertRaises(live.PipelineError):
            self.inherit(producer=altered)
        CASES.append({"case": "substituted readable old P", "outcome": "rejected"})


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Components))
    protected_after = {path: digest((ROOT / path).read_bytes()) for path in protected_paths}
    assert protected_before == protected_after, "Relevant formal inputs changed during this bounded run"
    patch = "".join(difflib.unified_diff(source.splitlines(keepends=True), candidate.splitlines(keepends=True),
                                        fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="\n")
    evidence = {"responsibility": "/root/m3_install_compatibility_independent_sol", "component_only": True,
                "no_acceptance_branch_activated": True, "unittest_methods": result.testsRun,
                "cases": CASES, "case_count": len(CASES), "failures": len(result.failures), "errors": len(result.errors),
                "base_sha256": BASE, "virtual_candidate_lf_sha256": digest(candidate.encode()),
                "ast_changes": "exactly two added functions; all original AST nodes unchanged",
                "selected_output_receipt_ids": selected_ids, "formal_protection": protected_after,
                "not_done": ["full QA", "guard", "assembly", "source regeneration", "new M1/M2/M3 acceptance", "Git"]}
    (HERE / "test-results.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    inputs = {"scope": "Direct component-test inputs; selected receipt outputs only; no recursive payload copies",
              "files": [{"path": path, "sha256": digest(raw), "bytes": len(raw)} for path, raw in sorted(READS.items())]}
    (HERE / "test-input-locks.json").write_text(json.dumps(inputs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"methods": result.testsRun, "cases": len(CASES), "failures": len(result.failures), "errors": len(result.errors)}))
    raise SystemExit(not result.wasSuccessful())
