"""Explicit Git reaches the real M3/M4 assembly receipt consumers.

Only disposable fixture files and fixture-local Git commits are used. No corpus
build, formal installation, source restoration, production patching or AST exec.
"""
from contextlib import ExitStack
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from scripts import novel_pipeline as p
from tests.receipt_helpers import ReceiptWorkspace


class ReachedNextConsumer(Exception):
    pass


class AssemblyGitBoundaryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="m3-receipt-boundary-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.stack = ExitStack(); self.addCleanup(self.stack.close)
        self.work = ReceiptWorkspace(p, self.root)
        self.chain = self.work.add_accepted_chain(stage="M3", scope_id="M3-N2N4-FIXTURE",
                                                  subject_sha256="A"*64, label="current")
        self.rows = copy.deepcopy(self.work._rows)
        self.candidate = self.root / "candidate"
        (self.candidate / "nomenclature").mkdir(parents=True)
        self.incoming = self.candidate / "receipts.tsv"
        self.split()
        self.producer = self.root / self.chain.dossier_path
        env = {k:v for k,v in os.environ.items() if not k.upper().startswith("GIT_")}
        def git(*args):
            return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}","-c","core.autocrlf=false","-C",str(self.root),*args],
                env=env,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.decode().strip()
        git("init","-q")
        git("-c","user.name=fixture","-c","user.email=fixture@example.invalid","commit","--allow-empty","-qm","without original")
        self.empty_revision = git("rev-parse","HEAD")
        git("add",self.chain.dossier_path)
        git("-c","user.name=fixture","-c","user.email=fixture@example.invalid","commit","-qm","exact original")
        self.revision = git("rev-parse","HEAD")
        self.original_producer_bytes = self.producer.read_bytes()
        self.producer.unlink()
        self.snapshot = self.root / "data/editorial/m2.json"
        self.snapshot.parent.mkdir(parents=True)
        self.snapshot.write_bytes((json.dumps({"schema_version":1,"chinese_projection_sha256":"B"*64})).encode('utf-8'))
        self.coverage = self.root / "data/nomenclature/n0-inventory-coverage.tsv"
        self.coverage.parent.mkdir(parents=True)
        self.coverage.write_bytes(b"unchanged fixture coverage\n")
        (self.candidate/"nomenclature/n0-inventory-coverage.tsv").write_bytes(self.coverage.read_bytes())
        for name, value in (("ROOT",self.root),("TASK_RECEIPTS_PATH",self.work.registry_path),
                            ("M2_NOMENCLATURE_SNAPSHOT_PATH",self.snapshot),
                            ("N0_INVENTORY_COVERAGE_PATH",self.coverage)):
            self.stack.enter_context(mock.patch.object(p,name,value))
        self.writer = self.stack.enter_context(mock.patch.object(p,"_install_with_evidence_handoff"))
        self.receipt_writer = self.stack.enter_context(mock.patch.object(p,"_install_receipt_registry"))
        self.formal_before = self.work.registry_path.read_bytes()

    def split(self):
        self.work._rows=[]; self.work._write_registry()
        self.incoming.write_bytes((p._tsv_rows_text(p.TASK_RECEIPT_HEADER,self.rows)).encode('utf-8'))

    def package(self, *, revision=None):
        options={} if revision is None else {"m3_evidence_commit_oid":revision}
        def next_consumer(*args,**kwargs):
            self.assertIsNone(p._m3_receipt_evidence_revision.get())
            self.assertIsNone(p._pipeline_governance._active_receipt_context())
            raise ReachedNextConsumer()
        with mock.patch.object(p,"_current_corpus_for_assembly",return_value=({},"",[],[],object(),"C"*64)), \
             mock.patch.object(p,"validate_nomenclature",return_value={"valid":True,"chinese_projection_sha256":"B"*64}), \
             mock.patch.object(p,"validate_m2_nomenclature_snapshot",return_value={"valid":True,"complete":True}), \
             mock.patch.object(p,"_load_nomenclature_table",side_effect=next_consumer):
            return p.assemble_m3_naming_system(self.candidate,registry_path=self.work.registry_path,**options)

    def no_write(self):
        self.writer.assert_not_called(); self.receipt_writer.assert_not_called()
        self.assertEqual(self.work.registry_path.read_bytes(),self.formal_before)
        self.assertIsNone(p._m3_receipt_evidence_revision.get())
        self.assertIsNone(p._pipeline_governance._active_receipt_context())

    def test_package_entry_reads_actual_git_and_closes_scope_before_next_consumer(self):
        with self.assertRaises(ReachedNextConsumer):
            self.package(revision=self.revision)
        self.no_write(); self.assertFalse(self.producer.exists())

    def test_unspecified_revision_remains_missing_not_an_implicit_default(self):
        with self.assertRaisesRegex(p.PipelineError,"output dossier is missing"):
            self.package()
        self.no_write(); self.assertFalse(self.producer.exists())

    def test_wrong_immutable_revision_does_not_supply_another_original(self):
        with self.assertRaises(p.PipelineError):
            self.package(revision=self.empty_revision)
        self.no_write(); self.assertFalse(self.producer.exists())

    def test_live_drift_is_not_hidden_by_correct_git(self):
        self.producer.write_bytes(b"live drift")
        with self.assertRaisesRegex(p.PipelineError,"output dossier is missing or has drifted"):
            self.package(revision=self.revision)
        self.no_write(); self.assertEqual(self.producer.read_bytes(),b"live drift")

    def test_wrong_registry_sha_is_not_hidden_by_git(self):
        self.rows[0]["output_sha256"]=self.rows[1]["input_sha256"]="D"*64
        self.split()
        with self.assertRaises(p.PipelineError):
            self.package(revision=self.revision)
        self.no_write(); self.assertFalse(self.producer.exists())

    def test_project_entry_preserves_exact_git_edge(self):
        for row in self.rows: row["scope_id"]="PROJECT"
        self.split()
        def next_consumer(*args,**kwargs):
            self.assertEqual(kwargs,{"m3_evidence_commit_oid":self.revision})
            self.assertIsNone(p._m3_receipt_evidence_revision.get())
            self.assertIsNone(p._pipeline_governance._active_receipt_context())
            raise ReachedNextConsumer()
        with mock.patch.object(p,"_preflight_m3_project_receipts",side_effect=next_consumer):
            with self.assertRaises(ReachedNextConsumer):
                p.assemble_m3_task_receipts(self.incoming,registry_path=self.work.registry_path,
                                                        m3_evidence_commit_oid=self.revision)
        self.no_write(); self.assertFalse(self.producer.exists())

    def test_m4_combined_edge_forwards_only_explicit_revision(self):
        self.work._rows=[]
        pilot=self.work.add_accepted_chain(stage="M4",scope_id="PROJECT-M4-PILOT",subject_sha256="A"*64,label="pilot")
        style=self.work.add_accepted_chain(stage="M4",scope_id="PROJECT-M4-STYLE",subject_sha256="B"*64,label="style")
        self.rows=copy.deepcopy(self.work._rows);self.split()
        pilot_path=self.root/"pilot.json";style_path=self.root/"style.json"
        pilot_path.write_bytes((json.dumps(pilot.artifact_fields())).encode('utf-8'))
        style_path.write_bytes((json.dumps(style.artifact_fields())).encode('utf-8'))
        for chosen in (None,self.revision):
            with self.subTest(revision=chosen), \
                 mock.patch.object(p,"PILOT_APPROVAL_PATH",pilot_path), \
                 mock.patch.object(p,"STYLE_FREEZE_PATH",style_path), \
                 mock.patch.object(p,"_current_corpus_for_assembly",side_effect=ReachedNextConsumer), \
                 mock.patch.object(p,"_validate_document_receipts",wraps=p._validate_document_receipts) as reads:
                with self.assertRaises(ReachedNextConsumer):
                    p.assemble_m4_task_receipts(self.incoming,registry_path=self.work.registry_path,
                        **({"m3_evidence_commit_oid":chosen} if chosen is not None else {}))
                combined=[call for call in reads.call_args_list if isinstance(call.args[0],list)]
                self.assertEqual(len(combined),1)
                self.assertEqual(combined[0].kwargs,{} if chosen is None else {"m3_evidence_commit_oid":chosen})
                self.no_write()


if __name__ == "__main__":
    unittest.main(verbosity=2)
