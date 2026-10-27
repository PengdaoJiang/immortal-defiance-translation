"""Bounded interface replay and unit checks; not full N2-N4 QA or assembly."""
from __future__ import annotations

import ast
import copy
import csv
import difflib
import hashlib
import io
import json
import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline
from scripts import pipeline_governance as governance

CANDIDATE_ROOT = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/final-combination-20261022/install-ready/data"
REGISTRY = CANDIDATE_ROOT / "successor-registry.tsv"
INPUTS = {}


def lock(path):
    path = Path(path)
    raw = path.read_bytes()
    entry = {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw),
    }
    if entry["path"] in INPUTS:
        assert INPUTS[entry["path"]] == entry, "input drift: " + entry["path"]
    INPUTS[entry["path"]] = entry
    return raw


def load(path):
    return json.loads(lock(path).decode("utf-8-sig"))


def rows(path):
    return list(csv.DictReader(io.StringIO(lock(path).decode("utf-8-sig"), newline=""), delimiter="\t"))


def save(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def tail_code(path):
    tree = ast.parse(lock(path).decode("utf-8-sig"))
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                    and n.name == "validate_m3_n2n4_batch_artifacts")
    block = next(n for n in function.body if isinstance(n, ast.For)
                 and isinstance(n.iter, ast.Name) and n.iter.id == "inherited_interface_ids")
    return compile(ast.Module(body=[block], type_ignores=[]), str(path), "exec")


def replay(code, environment):
    environment = dict({"_m2_locked_reference": pipeline._m2_locked_reference,
                        "load_json": pipeline.load_json, "PipelineError": pipeline.PipelineError},
                       **environment, errors=[])
    exec(code, environment, environment)
    return sorted(environment["errors"])


def chain_errors(package, receipts):
    p, c, a = package["chain"]
    errors = pipeline.validate_receipt_chain(
        receipts, producer_receipt_id=p["receipt_id"], review_receipt_id=c["receipt_id"],
        adjudication_receipt_id=a["receipt_id"], stage="M3", scope_id=p["scope_id"],
        dossier_path=p["output_path"], subject_sha256=package["producer"]["subject_sha256"],
    )
    for child, parent in ((c, p), (a, c)):
        actual = receipts["by_id"][child["receipt_id"]]
        if actual["input_sha256"] != receipts["by_id"][parent["receipt_id"]]["output_sha256"]:
            errors.append("actual current chain input hash drift")
    return errors


def prepare():
    original_reference = pipeline._m2_locked_reference

    def observed_reference(reference):
        path = original_reference(reference)
        lock(path)
        return path

    # Observation only: original resolver/hash judgment is always called intact.
    pipeline._m2_locked_reference = observed_reference
    registry_rows = rows(REGISTRY)
    by_id = {row["receipt_id"]: row for row in registry_rows}
    active_a = [row for row in registry_rows if row["stage"] == "M3"
                and row["scope_id"].startswith("M3-N2N4-20261011-")
                and row["role"] == "adjudicator" and row["status"] == "accepted"]
    assert len(active_a) == 18
    ids = []
    for a in active_a:
        c = by_id[a["review_of_receipt_id"]]
        p = by_id[c["review_of_receipt_id"]]
        ids.extend(row["receipt_id"] for row in (p, c, a))
    receipts = governance.validate_selected_task_receipts(ids, REGISTRY, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"]
    tables = {path.stem: rows(path) for path in (CANDIDATE_ROOT / "nomenclature").glob("*.tsv")}
    termbase = {path.stem: rows(path) for path in (CANDIDATE_ROOT / "termbase").glob("*.tsv")}
    owners = {row["item_id"]: row for row in tables["items"]}
    sources = {row["source_id"]: row for row in rows(CANDIDATE_ROOT / "research/sources.tsv")}
    renderings = defaultdict(list)
    precedents = defaultdict(list)
    for row in tables["rendering-candidates"]:
        renderings[row["item_id"]].append(row)
    for row in tables["english-precedents"]:
        precedents[row["item_id"]].append(row)
    before = tail_code(HERE / "novel_pipeline.before.py")
    after = tail_code(HERE / "novel_pipeline.candidate.py")
    packages, interfaces, initial_errors, candidate_errors, upper_errors = [], [], [], [], []
    for a in active_a:
        c, p = by_id[a["review_of_receipt_id"]], None
        p = by_id[c["review_of_receipt_id"]]
        producer, review, adjudication = [load(ROOT / r["output_path"]) for r in (p, c, a)]
        package = {"chain": (p, c, a), "producer": producer, "review": review, "adjudication": adjudication}
        package["chain_errors"] = chain_errors(package, receipts)
        assert not package["chain_errors"], package["chain_errors"]
        # These same root field checks remain in the actual standard validator.
        expected_c = {"producer_receipt_id": p["receipt_id"], "producer_output_sha256": p["output_sha256"],
                      "subject_sha256": producer["subject_sha256"], "batch_id": p["scope_id"]}
        expected_a = {"producer_receipt_id": p["receipt_id"], "review_receipt_id": c["receipt_id"],
                      "review_output_sha256": c["output_sha256"], "subject_sha256": producer["subject_sha256"],
                      "batch_id": p["scope_id"], "disposition": "accepted"}
        assert all(review.get(k) == v for k, v in expected_c.items())
        assert all(adjudication.get(k) == v for k, v in expected_a.items())
        for ref_name in ("readable_review", "actual_reading_scope", "input_lock", "effective_family_chain_index"):
            ref = review.get(ref_name)
            if isinstance(ref, dict):
                pipeline._m2_locked_reference({k: ref[k] for k in ("path", "sha256")})
        inherited_ids, item_subjects, context, package_interfaces = set(), {}, None, []
        p_by_id = {r["item_id"]: r for r in producer["item_records"]}
        c_by_id = {r["item_id"]: (i, r) for i, r in enumerate(review["item_reviews"])}
        a_by_id = {r["item_id"]: (i, r) for i, r in enumerate(adjudication["item_adjudications"])}
        for index, record in enumerate(producer["item_records"]):
            item_id = record["item_id"]
            n4, n2 = record.get("n4_system_review"), record.get("n2_correspondence")
            declaration = n4.get("promotion_representation") if isinstance(n4, dict) else None
            orthographic_ids = {
                row["source_id"] for row in precedents[item_id]
                if row["status"] == "verified" and row["evidence_type"] == "analytical-equivalent"
                and row["source_id"] in n2.get("source_ids", [])
                and pipeline._is_chinese_orthographic_reference(sources.get(row["source_id"]))
            } if isinstance(n2, dict) and n2.get("disposition") == "proper-name-pinyin-route" else set()
            paths = []
            if isinstance(declaration, dict) and declaration.get("producer_task_id") != p["task_id"]:
                paths.append((("n4_system_review", "promotion_representation"), declaration["producer_task_id"], "N4"))
            if orthographic_ids and (not isinstance(n2.get("justification"), str) or not n2["justification"].strip()):
                apps = n2.get("source_applications")
                authors = {app.get("producer_task_id") for app in apps if isinstance(app, dict)} if isinstance(apps, list) else set()
                assert len(authors) == 1
                paths.append((("n2_correspondence",), next(iter(authors)), "N2"))
            for field_path, author, kind in paths:
                if context is None:
                    context = pipeline._m3_locked_inherited_item_context(producer, p, receipts, REGISTRY)
                resolved = pipeline._m3_inherited_item_carrier_author(context, record, field_path, author)
                inherited_ids.add(item_id)
                approved = [r for r in renderings[item_id] if r["status"] == "approved"]
                if kind == "N4":
                    errors = pipeline._validate_m3_promotion_representation(
                        declaration, item=owners[item_id], approved_renderings=approved,
                        termbase_tables=termbase, producer_task_id=resolved, label=item_id,
                        nomenclature_tables=tables, item_record=record, producer_attachments=producer.get("attachments", []),
                    )
                else:
                    errors = pipeline._validate_m3_pinyin_source_applications(
                        n2, item=owners[item_id], approved_renderings=approved, precedents=precedents[item_id],
                        source_metadata=sources, expected_author=resolved, orthographic_source_ids=orthographic_ids, label=item_id,
                    )
                upper_errors.extend(errors)
                item_subjects[item_id] = pipeline.nomenclature_item_subject_sha256(
                    item_id, "M3", item_owners=owners, tables=tables, research_source_metadata=sources, termbase_tables=termbase,
                )
                assert item_subjects[item_id] == record["item_subject_sha256"]
                info = {"batch_id": p["scope_id"], "item_id": item_id, "kind": kind,
                        "producer_record_pointer": f"/item_records/{index}", "selected_rendering_id": record["selected_rendering_id"],
                        "carrier_field": "/" + "/".join(field_path), "historical_author": resolved,
                        "review_pointer": f"/item_reviews/{c_by_id[item_id][0]}",
                        "adjudication_pointer": f"/item_adjudications/{a_by_id[item_id][0]}",
                        "review_basis": c_by_id[item_id][1].get("review_basis"),
                        "reason_source": "item_reviews.reason" if c_by_id[item_id][1].get("reason") else
                            "review_scope.inherited_review" if c_by_id[item_id][1].get("review_basis") == "unchanged-effective-chain-inherited"
                            else "review_scope.current_review + locked current reading_scope",
                        "producer_path": p["output_path"], "review_path": c["output_path"], "adjudication_path": a["output_path"],
                        "item_subject_sha256": item_subjects[item_id], "upper_errors": errors}
                interfaces.append(info)
                package_interfaces.append(info)
        environment = {"inherited_interface_ids": inherited_ids,
                       "review_records": {r["item_id"]: (i, r) for i, r in enumerate(review["item_reviews"])},
                       "adjudication_records": {r["item_id"]: (i, r) for i, r in enumerate(adjudication["item_adjudications"])},
                       "producer": producer, "review": review, "item_subjects": item_subjects,
                       "renderings_by_item": renderings, "dossier_path": p["output_path"],
                       "review_receipt": c, "producer_receipt": p}
        old_errors, new_errors = replay(before, environment), replay(after, environment)
        initial_errors.extend(old_errors)
        candidate_errors.extend(new_errors)
        package.update(environment=environment, context=context, interfaces=package_interfaces,
                       before_errors=old_errors, after_errors=new_errors, p_by_id=p_by_id)
        packages.append(package)
    pipeline._m2_locked_reference = original_reference
    return {"packages": packages, "interfaces": interfaces, "before_errors": initial_errors,
            "after_errors": candidate_errors, "upper_errors": upper_errors, "before_code": before,
            "after_code": after, "receipts": receipts}


class InheritedReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = prepare()
        cls.example = next(p for p in cls.data["packages"] if p["chain"][0]["scope_id"].endswith("-0079"))
        cls.current_example = next(p for p in cls.data["packages"] if p["chain"][0]["scope_id"].endswith("-MATERIALS"))
        cls.item = "NOM-000053"

    def environment(self):
        env = copy.deepcopy(self.example["environment"])
        env["inherited_interface_ids"] = {self.item}
        return env

    def reject(self, env):
        self.assertTrue(replay(self.data["after_code"], env))

    def current_environment(self):
        env = copy.deepcopy(self.current_example["environment"])
        env["inherited_interface_ids"] = {"NOM-000469"}
        return env

    def test_all_actual_interfaces(self):
        self.assertEqual(len(self.data["interfaces"]), 372)
        self.assertEqual(Counter(r["kind"] for r in self.data["interfaces"]), {"N4": 99, "N2": 273})
        self.assertEqual(len(self.data["before_errors"]), 99)
        self.assertTrue(all("current review disposition/reason" in e for e in self.data["before_errors"]))
        self.assertEqual(self.data["upper_errors"], [])
        self.assertEqual(self.data["after_errors"], [])

    def test_existing_explicit_reason_needs_no_new_scope(self):
        env = self.environment()
        env["review_records"][self.item][1]["reason"] = "Existing signed item explanation."
        env["producer"].pop("current_cultural_transfer_scope")
        env["review"].pop("review_scope")
        self.assertEqual(replay(self.data["after_code"], env), [])

    def test_tag_without_explanation_rejected(self):
        for value in (None, "", "  ", [], True):
            with self.subTest(value=value):
                env = self.environment()
                env["review"]["review_scope"]["inherited_review"] = value
                self.reject(env)

    def test_missing_or_false_basis_rejected(self):
        for value in (None, "accepted", "unchanged"):
            with self.subTest(value=value):
                env = self.environment()
                env["review_records"][self.item][1]["review_basis"] = value
                self.reject(env)

    def test_nonaccepted_c_rejected(self):
        for value in (None, "rework-required", "unresolved"):
            with self.subTest(value=value):
                env = self.environment()
                env["review_records"][self.item][1]["recommendation"] = value
                self.reject(env)

    def test_exact_p_and_c_changed_sets_exclude_item(self):
        for owner, key in (("p", "literary_item_ids"), ("p", "route_only_item_ids"),
                           ("c", "current_literary_successor_items"), ("c", "current_route_only_items")):
            with self.subTest(owner=owner, key=key):
                env = self.environment()
                target = env["producer"]["current_cultural_transfer_scope"] if owner == "p" else env["review"]["review_scope"]
                target[key].append(self.item)
                self.reject(env)

    def test_both_changed_sets_cannot_misuse_inherited_tag(self):
        env = self.environment()
        env["producer"]["current_cultural_transfer_scope"]["literary_item_ids"].append(self.item)
        env["review"]["review_scope"]["current_literary_successor_items"].append(self.item)
        self.reject(env)

    def test_p_must_explicitly_include_unchanged_item(self):
        env = self.environment()
        env["producer"]["current_cultural_transfer_scope"]["inherited_other_item_ids"].remove(self.item)
        self.reject(env)

    def test_missing_malformed_duplicate_scope_rejected(self):
        for value in (None, self.item, {}, [self.item, self.item], [self.item, 1]):
            with self.subTest(value=value):
                env = self.environment()
                env["producer"]["current_cultural_transfer_scope"]["inherited_other_item_ids"] = value
                self.reject(env)

    def test_inconsistent_p_c_change_scope_rejected(self):
        env = self.environment()
        env["review"]["review_scope"]["current_literary_successor_items"].append("NOM-009999")
        self.reject(env)

    def test_actual_changed_item_cannot_take_inherited_reason(self):
        env = self.current_environment()
        env["review_records"]["NOM-000469"][1]["review_basis"] = "unchanged-effective-chain-inherited"
        self.reject(env)

    def test_current_review_requires_real_reason(self):
        for value in (None, "", "  ", []):
            with self.subTest(value=value):
                env = self.current_environment()
                env["review"]["review_scope"]["current_review"] = value
                self.reject(env)

    def test_current_review_requires_pointer_family_and_locked_evidence(self):
        for key, value in (("producer_item_pointer", "/item_records/9999"),
                           ("effective_families", []), ("effective_families", ["unknown-family"]),
                           ("recommendation", "unresolved")):
            with self.subTest(key=key, value=value):
                env = self.current_environment()
                env["review_records"]["NOM-000469"][1][key] = value
                self.reject(env)
        for key in ("readable_review", "actual_reading_scope"):
            with self.subTest(key=key):
                env = self.current_environment()
                env["review"][key]["sha256"] = "0" * 64
                self.reject(env)

    def test_current_review_reading_record_must_bind_actual_p_and_scope(self):
        source = pipeline.load_json(ROOT / self.current_example["review"]["actual_reading_scope"]["path"])
        for mode in ("author", "P-hash", "changed-set"):
            with self.subTest(mode=mode):
                scope = copy.deepcopy(source)
                if mode == "author":
                    scope["task_id"] = "/root/not-this-C"
                else:
                    row = next(row for row in scope["confirmed_package_scope"] if row["batch_id"].endswith("-MATERIALS"))
                    if mode == "P-hash":
                        row["producer"]["sha256"] = "0" * 64
                    else:
                        row["literary_item_ids"].remove("NOM-000469")
                env = self.current_environment()
                env["load_json"] = lambda path: scope
                self.reject(env)

    def test_subject_and_current_p_c_pointers_still_rejected(self):
        for role, key, value in (("review_records", "item_subject_sha256", "0" * 64),
                                 ("adjudication_records", "item_subject_sha256", "0" * 64),
                                 ("review_records", "current_P_pointer", "/item_records/9999"),
                                 ("adjudication_records", "current_C_pointer", "/item_reviews/9999")):
            with self.subTest(role=role, key=key):
                env = self.environment()
                env[role][self.item][1][key] = value
                self.reject(env)

    def test_a_requires_own_reason_acceptance_and_exact_rend(self):
        for key, value in (("reason", ""), ("reason", None), ("disposition", "rework-required"),
                           ("selected_rendering_id", "REND-999999")):
            with self.subTest(key=key):
                env = self.environment()
                env["adjudication_records"][self.item][1][key] = value
                self.reject(env)

    def test_existing_carrier_requires_original_author_and_unchanged_payload(self):
        record = self.example["p_by_id"][self.item]
        path = ("n4_system_review", "promotion_representation")
        author = record["n4_system_review"]["promotion_representation"]["producer_task_id"]
        for mode in ("author", "selected", "carrier"):
            with self.subTest(mode=mode):
                altered, selected_author = copy.deepcopy(record), author
                if mode == "author":
                    selected_author = "/root/not-the-author"
                elif mode == "selected":
                    altered["selected_rendering_id"] = "REND-999999"
                else:
                    altered["n4_system_review"]["promotion_representation"]["literary_disposition"] = "different"
                with self.assertRaises(pipeline.PipelineError):
                    pipeline._m3_inherited_item_carrier_author(self.example["context"], altered, path, selected_author)

    def test_existing_current_chain_identity_hash_edge_and_scope_rejected(self):
        p, c, a = self.example["chain"]
        for receipt_id, key, value in ((c["receipt_id"], "task_id", p["task_id"]),
                                       (c["receipt_id"], "review_of_receipt_id", "RCP-unknown"),
                                       (a["receipt_id"], "scope_id", "M3-wrong-scope"),
                                       (c["receipt_id"], "input_sha256", "0" * 64)):
            with self.subTest(key=key):
                receipts = copy.deepcopy(self.data["receipts"])
                receipts["by_id"][receipt_id][key] = value
                self.assertTrue(chain_errors(self.example, receipts))

    def test_locked_current_output_cannot_use_bad_hash(self):
        for row in self.example["chain"]:
            with self.subTest(role=row["role"]):
                with self.assertRaises(pipeline.PipelineError):
                    pipeline._m2_locked_reference({"path": row["output_path"], "sha256": "0" * 64})

    def test_inherited_origin_requires_current_confirmation_and_real_registry_witness(self):
        p = self.example["chain"][0]
        for mode in ("confirmation", "witness", "prior-hash"):
            with self.subTest(mode=mode):
                producer = copy.deepcopy(self.example["producer"])
                if mode == "confirmation":
                    producer.pop("current_producer_confirmation")
                elif mode == "witness":
                    producer["final_binding_and_inheritance"]["actual_prior_receipts_not_new_signatures"] = []
                else:
                    producer["final_binding_and_inheritance"]["actual_prior_P"]["sha256"] = "0" * 64
                with self.assertRaises(pipeline.PipelineError):
                    pipeline._m3_locked_inherited_item_context(producer, p, self.data["receipts"], REGISTRY)

    def test_only_the_existing_interface_tail_changed(self):
        trees = [ast.parse((HERE / name).read_text(encoding="utf-8"))
                 for name in ("novel_pipeline.before.py", "novel_pipeline.candidate.py")]
        functions = [next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                          and n.name == "validate_m3_n2n4_batch_artifacts") for tree in trees]
        indices = [next(i for i, n in enumerate(fun.body) if isinstance(n, ast.For)
                        and isinstance(n.iter, ast.Name) and n.iter.id == "inherited_interface_ids") for fun in functions]
        functions[1].body[indices[1]] = copy.deepcopy(functions[0].body[indices[0]])
        self.assertEqual(ast.dump(trees[0], include_attributes=False), ast.dump(trees[1], include_attributes=False))
        compile((HERE / "novel_pipeline.candidate.py").read_text(encoding="utf-8"), "candidate", "exec")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(InheritedReviewTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    data = InheritedReviewTests.data
    save("interface-replay.json", {
        "scope": "Exact inherited interface helpers and extracted current tail; not whole N2-N4 validator/M2 guard/assembly.",
        "packages": [{"batch_id": p["chain"][0]["scope_id"], "chain_ids": [r["receipt_id"] for r in p["chain"]],
                      "interface_counts": dict(Counter(i["kind"] for i in p["interfaces"])),
                      "before_error_count": len(p["before_errors"]), "after_error_count": len(p["after_errors"])}
                     for p in data["packages"]],
        "interfaces": data["interfaces"], "before_errors": sorted(data["before_errors"]),
        "after_errors": data["after_errors"], "upper_errors": data["upper_errors"],
        "tests_run": result.testsRun, "failures": [(str(t), s) for t, s in result.failures],
        "errors": [(str(t), s) for t, s in result.errors], "successful": result.wasSuccessful(),
    })
    for path in (ROOT / "AGENTS.md", ROOT / "scripts/novel_pipeline.py", ROOT / "scripts/pipeline_governance.py", Path(__file__)):
        lock(path)
    for entry in list(INPUTS.values()):
        lock(ROOT / entry["path"])
    save("input-locks.json", {"files": sorted(INPUTS.values(), key=lambda v: v["path"])})
    before = (HERE / "novel_pipeline.before.py").read_text(encoding="utf-8")
    after = (HERE / "novel_pipeline.candidate.py").read_text(encoding="utf-8")
    patch = "".join(difflib.unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True),
                                      fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
    (HERE / "candidate.patch").write_text(patch, encoding="utf-8", newline="")
    sys.exit(0 if result.wasSuccessful() else 1)
