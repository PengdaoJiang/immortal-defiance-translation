"""Bounded independent review: job-local disposable mechanics, no formal writes.

Synthetic en groups test composition only and have no fabricated literary chain.
Real receipts remain the actual 0007/0008/0009; no Git subprocess is permitted.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
import zipfile

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[5]
CODE = ROOT / "data/editorial/m7/technical/final-reception"
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
tempfile.tempdir = str(JOB)


def audit(event, args):
    if event == "subprocess.Popen":
        raise AssertionError("No subprocess/Git in this independent review")
    paths = []
    if event == "open":
        name, mode, flags = args
        if ((mode and any(x in mode for x in "wax+"))
                or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
            paths = [name]
    elif event in {"os.mkdir", "os.remove", "os.rmdir"}:
        paths = [args[0]]
    elif event in {"os.rename", "os.link", "os.symlink"}:
        paths = [args[0], args[1]]
    for name in paths:
        if isinstance(name, (str, bytes, os.PathLike)):
            target = Path(os.fsdecode(name)).resolve()
            if not target.is_relative_to(JOB):
                raise AssertionError(f"Out-of-job mutation refused: {target}")


sys.addaudithook(audit)
import write_steps as w
import check_current as a
import preflight_successor as preflight
import test_write_steps
import test_adapter


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def ref(name):
    raw = (ROOT / name).read_bytes()
    return {"path": name, "sha256": sha(raw), "bytes": len(raw)}


def guard(root=ROOT):
    result = a.bounded.ReadGuard(NS(ROOT=root, PipelineError=w.p.PipelineError))
    result.record_units()
    return result


PINNED = {
    "write_steps.py": "1F7C0BEA5C849B68EA13754D44DF93FDD2696F04BC13B477DEEFAD3EFBF2EB0D",
    "check_current.py": "BBF945CFA93544B517469EEBA6042D296BC8CD65A86C290CC9C552DFDB805049",
}
for name, digest in PINNED.items():
    assert sha((CODE / name).read_bytes()) == digest, (name, "version drift")

DELTA = "data/editorial/m7/literary/producer/proposed-changes.json"
CANDIDATE = "data/editorial/m7/literary/reception/receipt-candidate.tsv"
P_LOCK = "data/editorial/m7/literary/producer/output-locks.json"
C_LOCK = "data/editorial/m7/literary/counter/job-01/output-locks.json"
A_LOCK = "data/editorial/m7/literary/adjudication/output-locks.json"
FACTS = {}


class GroupReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Exactly one complete retained-source read, no admission/native/history replay.
        original = a.load_corpus
        def remember(g):
            cls.corpus = original(g)
            return cls.corpus
        with patch.object(a, "load_corpus", side_effect=remember):
            cls.actual = preflight.preflight(ref(DELTA), ref(CANDIDATE), ref(A_LOCK),
                                             P_LOCK, C_LOCK, source_and_compose=True)
        cls.group = {"delta": ref(DELTA), "receipt_candidate": ref(CANDIDATE),
                     "receipts": cls.actual["receipt_binding"], "role_locks": cls.actual["role_locks"]}
        cls.frozen = a.document((ROOT / "data/editorial/m6-bilingual-approved-snapshot.json").read_bytes())
        cls.merged = w.en_receipt_groups(guard(), [cls.group])
        cls.report, cls.chain = w.selected_chain(guard(), cls.merged, cls.group["receipts"],
            stage="M7", scope="PROJECT", subject=cls.group["delta"]["sha256"])
        cls.composed = a.compose_en_deltas(guard(), cls.corpus, cls.frozen, [ref(DELTA)])
        FACTS["actual_preflight"] = cls.actual
        FACTS["merged_registry_sha256"] = sha(cls.merged)
        FACTS["actual_distinct_tasks"] = [cls.report["by_id"][cls.group["receipts"][f]]["task_id"]
                                          for f in a.RECEIPT_FIELDS]

    def test_real_chain_three_distinct_and_old_registry_exact_prefix(self):
        self.assertTrue(self.chain["receipt_chain_accepted"])
        self.assertEqual(len(set(FACTS["actual_distinct_tasks"])), 3)
        self.assertTrue(self.merged.startswith((ROOT / w.REGISTRY).read_bytes()))
        self.assertEqual(len(self.composed.raw_afters), 2)
        self.assertEqual(len(a.document((ROOT / DELTA).read_bytes())["changes"]), 2)

    def test_real_chain_rejects_third_operation_added_to_same_subject(self):
        value = a.document((ROOT / DELTA).read_bytes())
        value["changes"].append(copy.deepcopy(value["changes"][0]))
        with self.assertRaisesRegex(w.p.PipelineError, "subject_sha256"):
            w.selected_chain(guard(), self.merged, self.group["receipts"], stage="M7",
                             scope="PROJECT", subject=sha(w.encode(value)))

    def test_new_group_cannot_borrow_real_triple_for_unadjudicated_delta(self):
        with tempfile.TemporaryDirectory(prefix="third-operation-") as folder:
            g = guard(Path(folder))
            value = a.document((ROOT / DELTA).read_bytes())
            value["changes"] = [value["changes"][0]]
            (g.root / "unadjudicated.json").write_bytes(w.encode(value))
            subject = sha(w.encode(value))
            # Actual selected-output validator, actual original dossiers, changed subject.
            with self.assertRaisesRegex(w.p.PipelineError, "subject_sha256"):
                w.selected_chain(guard(), self.merged, self.group["receipts"], stage="M7",
                                 scope="PROJECT", subject=subject)
            self.assertEqual(list(g.root.iterdir()), [g.root / "unadjudicated.json"])

    def test_real_chain_self_review_rejected(self):
        rows = list(csv.DictReader(io.StringIO(self.merged.decode(), newline=""), delimiter="\t"))
        by_id = {r["receipt_id"]: r for r in rows}
        by_id[self.group["receipts"]["review_receipt_id"]]["task_id"] = FACTS["actual_distinct_tasks"][0]
        raw = w.p._tsv_rows_text(w.p.TASK_RECEIPT_HEADER, rows).encode()
        with self.assertRaisesRegex(w.p.PipelineError, "distinct|own|itself"):
            w.selected_chain(guard(), raw, self.group["receipts"], stage="M7", scope="PROJECT",
                             subject=self.group["delta"]["sha256"])

    def test_wrong_scope_receipt_or_role_root_rejected(self):
        with self.assertRaises(w.p.PipelineError):
            w.selected_chain(guard(), self.merged, self.group["receipts"], stage="M7", scope="TR-V01",
                             subject=self.group["delta"]["sha256"])
        locks = copy.deepcopy(self.group["role_locks"])
        locks["counter-reviewer"] = locks["producer"]
        with self.assertRaisesRegex(w.p.PipelineError, "freeze root"):
            a.bind_en_role_locks(guard(), locks, self.report, self.group["receipts"],
                                self.group["delta"]["sha256"], "PROJECT")

    def mechanism_fixture(self, folder):
        root = Path(folder)
        paths = [f"translation/en/units/SU-{n:06d}.json" for n in (1, 2, 3)]
        bodies = {name: w.encode({"segments": [
            {"target_segment_id": f"SU-{i:06d}-T{n:04d}",
             "source_paragraph_ids": [f"SU-{i:06d}-P{n:04d}"], "en": f"fixture {i} {n} old", "notes": "unchanged"}
            for n in (1, 2)], "other": ["keep bytes"]}) for i, name in enumerate(paths, 1)}
        meta = "translation/en/metadata.json"
        bodies[meta] = b'{"fixture_metadata":"unchanged"}\r\n'
        archive = root / "data/editorial/history/M6-bilingual-approved.zip"
        archive.parent.mkdir(parents=True)
        with zipfile.ZipFile(archive, "w") as z:
            for name, raw in bodies.items():
                z.writestr(name, raw)
        for name, raw in bodies.items():
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        entries = [{"path": name, "sha256": sha(raw)} for name, raw in bodies.items()]
        frozen = {"files": entries, "translation_snapshot_sha256": w.p._target_tree_digest(entries)}
        corpus = NS(paragraphs=[NS(paragraph_id=f"SU-{i:06d}-P{n:04d}", source_unit_id=f"SU-{i:06d}",
                     source_line=i * 10 + n, critical_sha256=sha(f"source {i} {n}".encode()))
                     for i in (1, 2, 3) for n in (1, 2)])
        def delta(label, fields, basis=None, base_bytes=None, mutate=None):
            changes = []
            for i, n in fields:
                path = paths[i - 1]
                raw = (base_bytes or bodies)[path]
                changes.append(dict(source_paragraph_id=f"SU-{i:06d}-P{n:04d}", target_segment_id=f"SU-{i:06d}-T{n:04d}",
                    source_line=i*10+n, source_paragraph_critical_sha256=sha(f"source {i} {n}".encode()),
                    path=path, base_file_sha256=sha(raw), pointer=f"/segments/{n-1}/en",
                    before=f"fixture {i} {n} old", after=f"fixture {i} {n} changed"))
            obj = dict(stage="M7", author="synthetic mechanism only; no task or literary acceptance",
                       base_commit="0"*40, base_target_tree_sha256=basis or frozen["translation_snapshot_sha256"], changes=changes)
            if mutate:
                mutate(obj)
            raw = w.encode(obj)
            (root / (label + ".json")).write_bytes(raw)
            return {"path": label + ".json", "sha256": sha(raw)}
        return root, guard(root), corpus, frozen, bodies, delta

    def test_multirange_same_file_and_untouched_tree_and_order_equivalence(self):
        with tempfile.TemporaryDirectory(prefix="multi-range-") as folder:
            root, g, corpus, frozen, bodies, delta = self.mechanism_fixture(folder)
            refs = [delta("one", [(1, 1)]), delta("two", [(1, 2), (2, 1)])]
            union = a.compose_en_deltas(g, corpus, frozen, refs)
            reverse = a.compose_en_deltas(g, corpus, frozen, refs[::-1])
            self.assertEqual(union.raw_afters, reverse.raw_afters)
            self.assertEqual(union.tree, reverse.tree)
            self.assertEqual(len(union.entries), len(bodies))
            self.assertEqual(set(union.raw_bases), set(union.raw_afters))
            for name, raw in union.raw_afters.items():
                self.assertEqual(union.raw_bases[name], bodies[name])
                self.assertEqual(a.document(raw)["other"], ["keep bytes"])
                self.assertEqual([s["notes"] for s in a.document(raw)["segments"]], ["unchanged"]*2)
            prefix = a.compose_en_deltas(g, corpus, frozen, refs[:1])
            prefix_ref = delta("prefix-two", [(1, 2), (2, 1)], prefix.tree, {**bodies, **prefix.raw_afters})
            ordered = a.compose_en_deltas(g, corpus, frozen, [refs[0], prefix_ref])
            self.assertEqual(union.raw_afters, ordered.raw_afters)
            self.assertEqual(union.tree, ordered.tree)
            FACTS["synthetic_multirange"] = {"groups": 2, "en_fields": 3, "changed_files": 2,
                "full_tree_entries": len(union.entries), "order_and_prefix_equivalent": True,
                "synthetic_tree_sha256": union.tree, "literary_approval": False}

    def test_same_m6_groups_separate_transactions_equal_one_transaction(self):
        finals = []
        for split in (False, True):
            with tempfile.TemporaryDirectory(prefix="split-union-") as folder:
                root, g, corpus, frozen, bodies, delta = self.mechanism_fixture(folder)
                refs = [delta("one", [(1, 1)]), delta("two", [(1, 2), (2, 1)])]
                for run, count in enumerate((1, 2) if split else (2,)):
                    comp = a.compose_en_deltas(guard(root), corpus, frozen, refs[:count])
                    payloads = {name: raw for name, raw in comp.raw_afters.items() if (root/name).read_bytes() != raw}
                    result = f"result{run}.json"
                    before = {name: sha((root/name).read_bytes()) for name in payloads}
                    before[result] = None
                    w.apply_transaction(guard(root), before=before, initial=payloads, verify=lambda post: {"mechanics_only": True},
                        result_path=result, context={"operation": "synthetic-mechanism-no-acceptance"})
                finals.append({name: (root/name).read_bytes() for name in bodies})
        self.assertEqual(*finals)

    def test_bad_anchor_pointer_basis_extra_object_and_overlap_rejected(self):
        mutations = [
            lambda d: d["changes"][0].update(source_line=999),
            lambda d: d["changes"][0].update(source_paragraph_critical_sha256="0"*64),
            lambda d: d["changes"][0].update(pointer="/segments/0/notes"),
            lambda d: d["changes"][0].update(target_segment_id="SU-000002-T0001"),
            lambda d: d["changes"][0].update(path="translation/en/metadata.json"),
            lambda d: d["changes"][0].update(base_file_sha256="0"*64),
            lambda d: d["changes"][0].update(op="replace"),
            lambda d: d.update(unadjudicated="extra object"),
            lambda d: d.update(base_target_tree_sha256="0"*64),
        ]
        for i, mutation in enumerate(mutations):
            with self.subTest(i=i), tempfile.TemporaryDirectory(prefix="bad-delta-") as folder:
                root, g, corpus, frozen, bodies, delta = self.mechanism_fixture(folder)
                with self.assertRaises(w.p.PipelineError):
                    a.compose_en_deltas(g, corpus, frozen, [delta("bad", [(1,1)], mutate=mutation)])
                self.assertEqual({name: (root/name).read_bytes() for name in bodies}, bodies)

    def test_multirange_m6_pushback_uses_exact_original_documents(self):
        with tempfile.TemporaryDirectory(prefix="m6-pushback-") as folder:
            root, g, corpus, frozen, bodies, delta = self.mechanism_fixture(folder)
            comp = a.compose_en_deltas(g, corpus, frozen, [delta("a", [(1,1)]), delta("b", [(1,2), (2,1)])])
            docs = {Path(name).stem: a.document(raw) for name, raw in bodies.items() if "/units/" in name}
            for name, doc in comp.afters.items():
                docs[Path(name).stem] = doc
            before = copy.deepcopy(docs)
            # Observe the real delegation boundary, without manufacturing package PASS.
            with patch.object(w.p, "build_metadata_source", return_value={"fixture": True}), \
                 patch.object(w.p, "validate_translation_work_packages", return_value={"observed_only": True}) as validate:
                result = a.inherited_package_check(corpus, {}, {}, {}, docs, {"metadata":"kept"}, comp.bases)
            self.assertEqual(result, {"observed_only": True})
            kw = validate.call_args.kwargs
            self.assertTrue(kw["m5_historical"])
            self.assertEqual(kw["captured_metadata"], {"metadata":"kept"})
            self.assertEqual(kw["captured_documents"], {Path(name).stem: a.document(raw) for name, raw in bodies.items() if "/units/" in name})
            self.assertEqual(docs, before)

    def test_real_group_complete_tree_rejects_unlisted_metadata_drift(self):
        prepared = NS(guard=guard(), corpus=self.corpus, frozen=self.frozen)
        entries = copy.deepcopy(self.composed.entries)
        next(row for row in entries if row["path"] == "translation/en/metadata.json")["sha256"] = "0"*64
        # Receipt report was genuinely validated above; only simulated tree bytes vary.
        with patch.object(a.bounded, "_watch_receipts", return_value=self.report), \
             patch.object(w.p, "_target_tree_entries", return_value=entries):
            with self.assertRaisesRegex(w.p.PipelineError, "complete accepted en union"):
                a.verify_approved_en_successors(prepared, [self.group])
        FACTS["real_complete_tree_entries_checked"] = len(entries)

    def test_authority_head_bytes_actual_caller_each_refuse(self):
        raw = (ROOT / w.ENTRY).read_bytes()
        owner = w.entry_authorized_writer(raw)
        req = {"expected_head": "a"*40, "writer_task_id": owner,
               "execution_entry": {"path":w.ENTRY, "sha256":sha(raw)}}
        g = NS(add_ref=lambda ref: raw, add=lambda *args: raw)
        # No Git invocation; this is the authority protocol's exact-byte boundary only.
        with patch.object(w.subprocess, "check_output", return_value=raw), \
             patch.object(a, "require_head") as head_check:
            boundary = w.bind_formal_authority(g, req, owner)
            boundary()
            head_check.assert_called_once_with("a"*40)
            with self.assertRaisesRegex(w.p.PipelineError, "authorized formal writer"):
                w.bind_formal_authority(g, req, "01a1d7ef-2641-7052-aa41-7be025bfc826")
            bad = copy.deepcopy(req)
            bad["execution_entry"]["sha256"] = "0"*64
            with self.assertRaisesRegex(w.p.PipelineError, "exact expected HEAD"):
                w.bind_formal_authority(g, bad, owner)
            with self.assertRaisesRegex(w.p.PipelineError, "working execution entry"):
                w.bind_formal_authority(NS(add_ref=lambda ref: raw+b"\n"), req, owner)
        with self.assertRaises(w.p.PipelineError):
            w.entry_authorized_writer(raw + b"\n## \xe5\xbd\x93\xe5\x89\x8d\xe6\x89\xa7\xe8\xa1\x8c\xe5\x85\xa5\xe5\x8f\xa3\n")

    def test_post_payload_cas_and_late_boundary_states(self):
        for point in (3, 4, 5):
            with self.subTest(point=point), tempfile.TemporaryDirectory(prefix="boundary-") as folder:
                root = Path(folder)
                (root/"old").write_bytes(b"old")
                before = {"old":sha(b"old"), "new":None, "result.json":None}
                calls = []
                def boundary():
                    calls.append(1)
                    if len(calls) == point:
                        raise RuntimeError("injected authority drift")
                with self.assertRaisesRegex(Exception, "authority drift|COMMITTED_BUT_POSTCHECK_FAILED") as caught:
                    w.apply_transaction(guard(root), before=before, initial={"old":b"after", "new":b"new"},
                        verify=lambda post:{"mechanics":True}, boundary_check=boundary,
                        result_path="result.json", context={"operation":"synthetic"})
                if point < 5:
                    self.assertEqual((root/"old").read_bytes(), b"old")
                    self.assertFalse((root/"result.json").exists())
                    self.assertFalse((root/"new").exists())
                else:
                    self.assertIn("COMMITTED_BUT_POSTCHECK_FAILED", str(caught.exception))
                    self.assertEqual((root/"old").read_bytes(), b"after")
                    self.assertTrue((root/"result.json").exists())

    def test_cas_race_during_backups_refuses_result(self):
        with tempfile.TemporaryDirectory(prefix="backup-race-") as folder:
            root = Path(folder)
            (root/"old").write_bytes(b"old")
            original = a.bounded.shutil.copyfile
            def copy_and_drift(src, dst):
                answer = original(src, dst)
                Path(src).write_bytes(b"outside drift")
                return answer
            with patch.object(a.bounded.shutil, "copyfile", side_effect=copy_and_drift):
                with self.assertRaises(w.p.PipelineError):
                    w.apply_transaction(guard(root), before={"old":sha(b"old"),"result.json":None},
                        initial={"old":b"new"}, verify=lambda post:{}, result_path="result.json", context={"operation":"synthetic"})
            self.assertEqual((root/"old").read_bytes(), b"old")
            self.assertFalse((root/"result.json").exists())

    def test_parts_syntax_supported_but_adapter_rejects(self):
        # Exact allowed transport schema; synthetic text only, not a selected literary note.
        with tempfile.TemporaryDirectory(prefix="parts-witness-") as folder:
            root = Path(folder)
            parts = []
            for n in (1,2):
                value = f"mechanical part {n}".encode()
                (root/f"part{n}.txt").write_bytes(value)
                parts.append({"source":{"path":(root/f"part{n}.txt").relative_to(ROOT).as_posix(), "sha256":sha(value).lower()},
                              "reader_sha256":sha(value).lower()})
            row = {"target_id":"SU-000001-T0001", "source_ids":["SU-000001-P0001"],
                "en_sha256":"1"*64,"reader_sha256":sha(json.dumps(["mechanical part 1","mechanical part 2"],separators=(",",":")).encode()).lower(),
                "position":"adjacent", "parts":parts}
            selection = {"coverage":"whole-book", "segments":{},"placements":[row]}
            with patch.object(w.p,"_read_master_selection",return_value=selection):
                selected, grouped = w.p._master_reader_notes(preview=False)
                self.assertEqual(grouped[row["target_id"]],[row])
            with self.assertRaisesRegex(w.p.PipelineError,"selected reader origin missing") as caught:
                a.watch_selection_origins(guard(root),selection)
            FACTS["parts_adapter_refusal"] = str(caught.exception)

    def test_real_payload_transaction_and_actual_chain_in_job_only(self):
        with tempfile.TemporaryDirectory(prefix="real-payload-") as folder:
            root = Path(folder)
            payloads = {**self.composed.raw_afters, w.REGISTRY:self.merged}
            before = {}
            for name in payloads:
                dest = root/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                raw = (ROOT/name).read_bytes()
                dest.write_bytes(raw)
                before[name] = sha(raw)
            before["result.json"] = None
            def verify(post):
                for name, raw in payloads.items():
                    self.assertEqual(post.add(name),raw)
                _, chain = w.selected_chain(guard(),post.add(w.REGISTRY),self.group["receipts"],
                    stage="M7",scope="PROJECT",subject=self.group["delta"]["sha256"])
                self.assertTrue(chain["receipt_chain_accepted"])
                return {"actual_chain_validated":True,"formal_installation":False}
            result = w.apply_transaction(guard(root),before=before,initial=payloads,verify=verify,
                result_path="result.json",context={"operation":"isolated-real-payload-no-formal-acceptance"})
            self.assertEqual(set(result["installed_exact_outputs"][n]["path"] for n in range(3)),set(payloads))
            self.assertFalse(list(root.rglob(".m5-rollback-*")))
            FACTS["real_payload_isolated_transaction"] = {"exact_payloads_and_chain_verified":True,"formal_installation":False}

    def test_cached_preparation_must_match_exact_selected_successors(self):
        raw = (ROOT/w.ENTRY).read_bytes()
        owner = w.entry_authorized_writer(raw)
        code = [ref("scripts/novel_pipeline.py"),ref(w.ADAPTER),ref(w.WRITER)]
        for matching in (False,True):
            with self.subTest(matching=matching), tempfile.TemporaryDirectory(prefix="cached-binding-") as folder:
                root = Path(folder)
                request = {"operation":"install-successor","writer_task_id":owner,"expected_head":"a"*40,
                    "execution_entry":{"path":w.ENTRY,"sha256":sha(raw)},"code":code,
                    "before":{},"result_path":"data/editorial/m7/nonexistent-review-output.json",
                    "inputs":{"groups":[]},"current_successors":[]}
                (root/"request.json").write_bytes(w.encode(request))
                prepared = NS(guard=guard(),selected_successor=None if matching else [self.group],
                              snapshot="fixture-snapshot",current_tree="fixture-tree")
                prepared.guard.add("scripts/novel_pipeline.py",code[0]["sha256"])
                with patch.object(w.subprocess,"check_output",return_value=raw),patch.object(a,"require_head"), \
                     patch.object(w.p,"translation_snapshot_sha256",return_value="fixture-snapshot"), \
                     patch.object(w.p,"_target_tree_entries",return_value=[]), \
                     patch.object(w.p,"_target_tree_digest",return_value="fixture-tree"):
                    prepared.corpus = NS()
                    text = "nonempty explicitly adjudicated" if matching else "cached preparation"
                    with self.assertRaisesRegex(w.p.PipelineError,text):
                        w.execute_request(ref((root/"request.json").relative_to(ROOT).as_posix()),owner,prepared=prepared)
                self.assertFalse((ROOT/request["result_path"]).exists())

    def test_current_partial_and_absent_final_roles_do_not_accept(self):
        with self.assertRaisesRegex(w.p.PipelineError,"partial"):
            w.p._master_reader_notes(preview=False)
        with self.assertRaisesRegex(w.p.PipelineError,"actual approved"):
            a.distinct_master_originals(guard())
        states = {name:a.document((ROOT/name).read_bytes())["status"] for name in (w.QA,w.MASTER,w.CHECKSUMS)}
        self.assertTrue(all(v == "not-started" for v in states.values()))
        FACTS["actual_final_control_states"] = states


def main():
    inputs = ["AGENTS.md", "docs/workflow/milestones.md", "docs/workflow/continuation-20260919.md",
        "scripts/novel_pipeline.py", "scripts/pipeline_governance.py", "scripts/m5_bounded_freeze.py",
        "scripts/optimized_translation/mainline_bridge.py", "scripts/master_note_text.py",
        "scripts/translation_presentation.py", "scripts/read_master_chapter.py",
        "tests/test_m7_master_domain_witness.py",
        *["data/editorial/m7/technical/final-reception/"+name for name in
          ("write_steps.py","check_current.py","preflight_successor.py","test_adapter.py","test_write_steps.py","WRITE_STEPS.md")],
        "data/editorial/m7/technical/final-reception-independent/job-01/output-locks.json",
        "data/editorial/m7/technical/final-reception-independent/job-01/review.md",
        DELTA,CANDIDATE,P_LOCK,C_LOCK,A_LOCK,w.REGISTRY,w.SELECTION,w.QA,w.MASTER,w.CHECKSUMS,w.GATE,
        "data/editorial/m6/project-20261114/reception/actual-bounded-accepted-report.json",
        "data/editorial/m6-bilingual-approved-snapshot.json", "data/editorial/history/M6-bilingual-approved.zip",
        "translation/en/units/SU-000920.json","translation/en/units/SU-001761.json"]
    start = [ref(name) for name in inputs]
    suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(test_write_steps),
        unittest.defaultTestLoader.loadTestsFromModule(test_adapter),
        unittest.defaultTestLoader.loadTestsFromTestCase(GroupReview)])
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    transcript = stream.getvalue()
    end = [ref(name) for name in inputs]
    evidence = {"reviewer_task_id":"01a1d7ef-2641-7052-aa41-7be025bfc826", "tests_run":result.testsRun,
        "failures":len(result.failures),"errors":len(result.errors),"successful":result.wasSuccessful(),
        "input_versions_unchanged":start==end, "inputs":end,"test_code":ref(Path(__file__).relative_to(ROOT).as_posix()),
        "facts":FACTS,"test_transcript":transcript,"test_transcript_sha256":sha(transcript.encode()),
        "formal_writes":False,"git_invocations":False,"literary_acceptance":False,"M7_acceptance":False}
    output = w.encode(evidence)
    sys.stdout.write(output.decode())
    sys.stdout.write("OUTPUT_SHA256="+sha(output)+"\n")
    return 0 if result.wasSuccessful() and start==end else 1


if __name__ == "__main__":
    raise SystemExit(main())
