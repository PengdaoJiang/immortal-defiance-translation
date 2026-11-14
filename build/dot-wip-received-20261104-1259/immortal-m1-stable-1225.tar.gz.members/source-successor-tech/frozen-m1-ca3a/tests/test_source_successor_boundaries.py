"""Mechanical boundary tests only, not manufactured literary acceptance."""
import copy
import inspect
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from pathlib import Path
import unittest
from unittest import mock
from scripts import novel_pipeline as p
from scripts import source_preserved_successor as bound


class PurePatchApplicationTests(unittest.TestCase):
    def setUp(self):
        self.config={"expected_source":{"sha256":"F"*64,"crlf_count":1},"patches_path":"patches.json"}
        self.doc={"schema_version":1,"application_model":"line-anchored-first-then-ordered-global",
                  "baseline_sha256":"F"*64,"patches":[dict(patch_id="PATCH-TEST-0001",
                  issue_id="ISSUE-TEST-0001",status="approved",kind="replace_line",source_line=1,
                  expected="甲",replacement=["乙"],reason="Synthetic test only.",depends_on=[])]}
        values=["ISSUE-TEST-0001","high","structural","accepted","1","甲","Synthetic","high","Synthetic","Synthetic"]
        self.issues=("\t".join(p.ISSUE_HEADER)+"\n"+"\t".join(values)+"\n").encode()

    def test_no_path_hooks_or_io_are_used(self):
        old=p.Path.open;native=Path.open
        with mock.patch.object(p.Path,"open",side_effect=AssertionError("IO forbidden")):
            rows,_=p._apply_patch_document(["甲"],self.config,self.doc,self.issues)
        self.assertEqual(rows[0].text,"乙")
        self.assertIs(p.Path.open,old);self.assertIs(Path.open,native)
        self.assertFalse(hasattr(p,"_m1_source_ledger_reads"))

    def test_two_interleaved_read_domains_are_independent(self):
        barrier=Barrier(2);old=p.Path.open
        def apply(value):
            doc=copy.deepcopy(self.doc);doc["patches"][0]["replacement"]=[value]
            barrier.wait(timeout=5)
            results=[]
            for _ in range(30):
                rows,_=p._apply_patch_document(["甲"],self.config,doc,self.issues)
                results.append(rows[0].text)
            barrier.wait(timeout=5)
            return results
        with ThreadPoolExecutor(max_workers=2) as pool:
            a=pool.submit(apply,"A");b=pool.submit(apply,"B")
            self.assertEqual(a.result(),["A"]*30);self.assertEqual(b.result(),["B"]*30)
        self.assertIs(p.Path.open,old)

    def test_exception_cannot_leave_a_reader_or_mutate_input(self):
        doc=copy.deepcopy(self.doc);doc["patches"][0]["expected"]="不符"
        old=p.Path.open;before=copy.deepcopy(doc)
        with self.assertRaises(p.PipelineError):p._apply_patch_document(["甲"],self.config,doc,self.issues)
        self.assertIs(p.Path.open,old);self.assertEqual(doc,before)
        self.assertEqual(p._apply_patch_document(["甲"],self.config,self.doc,self.issues)[0][0].text,"乙")

    def test_exact_issue_domain_is_not_replaced_by_live_superset(self):
        missing=("\t".join(p.ISSUE_HEADER)+"\n").encode()
        with self.assertRaisesRegex(p.PipelineError,"unknown issue_id"):
            p._apply_patch_document(["甲"],self.config,self.doc,missing)

    def test_public_missing_issue_error_contract_is_retained(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(p,"ROOT",p.Path(directory)), mock.patch.object(p,"load_json",return_value=self.doc):
                with self.assertRaisesRegex(p.PipelineError,"Issue ledger is missing"):
                    p.apply_patches(["甲"],self.config)

    def test_original_patch_guards_remain(self):
        for field,value in [("baseline_sha256","A"*64),("application_model","anything")]:
            doc=copy.deepcopy(self.doc);doc[field]=value
            with self.assertRaises(p.PipelineError):p._apply_patch_document(["甲"],self.config,doc,self.issues)


class RegisteredBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.reviewed={"anchors":[dict(zip(("issue_id","paragraph_id","source_line","start","end","observed","paragraph_sha256"),row)) for row in bound.ANCHORS]}

    def test_only_exact_three_real_anchors_allowed(self):
        bound._exact_three_anchors(self.reviewed)
        for count in [1,2,4]:
            reviewed=copy.deepcopy(self.reviewed)
            reviewed["anchors"]=(reviewed["anchors"]*2)[:count]
            with self.assertRaises(p.PipelineError):bound._exact_three_anchors(reviewed)

    def test_forged_or_malformed_anchor_rejected(self):
        for value in ["INVENTED",[],None]:
            reviewed=copy.deepcopy(self.reviewed);reviewed["anchors"][0]["issue_id"]=value
            with self.assertRaises(p.PipelineError):bound._exact_three_anchors(reviewed)

    def test_full_scope_set_is_independent_of_two_sided_omission(self):
        canonical=[{"scope_id":"A"},{"scope_id":"B"}]
        bound._canonical_rows(canonical,canonical,"test")
        with self.assertRaises(p.PipelineError):bound._canonical_rows(canonical[:1],canonical,"test")
        with self.assertRaises(p.PipelineError):bound._canonical_rows(canonical[::-1],canonical,"test")

    def test_fake_batch_governance_and_path_rejected(self):
        ids=("P","C","A");receipts={"by_id":{"P":{"output_path":"real"},"C":{},"A":{"created_at":"now"}}}
        rows={"S":dict(producer_receipt_id="P",review_receipt_id="C",adjudication_receipt_id="A",dossier_path="real",updated_at="now")}
        batch={"batch_id":"TEST","scope_ids":["S"]}
        bound._governance_rows(rows,batch,receipts,ids)
        for key in rows["S"]:
            changed=copy.deepcopy(rows);changed["S"][key]="MADE-UP"
            with self.assertRaises(p.PipelineError):bound._governance_rows(changed,batch,receipts,ids)

    def test_only_actual_chain_lifecycle_change_and_append_allowed(self):
        oldids=("P1","C1","A1");newids=("P2","C2","A2")
        before=[{"receipt_id":i,"status":s,"other":"kept"} for i,s in zip(oldids,("completed","completed","accepted"))]
        after=[{**r,"status":"superseded"} for r in before]+[{"receipt_id":i} for i in newids]
        bound._registry_transition(before,after,oldids,newids)
        for altered in [after[:-1], after+[dict(receipt_id="EXTRA")], [{**after[0],"other":"forged"},*after[1:]]]:
            with self.assertRaises(p.PipelineError):bound._registry_transition(before,altered,oldids,newids)

    def test_public_validator_cannot_receive_old_raw_ledgers(self):
        params=inspect.signature(p.validate_m1_alignment_batch_artifacts).parameters
        self.assertNotIn("_locked_ledgers",params)
        self.assertNotIn("input_manifest",params)

    def test_entry_cannot_receive_caller_scope_source_or_receipt_parameters(self):
        params=set(inspect.signature(bound.check_registered_preserved_successor).parameters)
        self.assertEqual(params,{"historical_evidence_view","historical_source_inputs"})

    def test_arbitrary_history_callback_cannot_issue_reconstructor(self):
        with self.assertRaises(p.PipelineError):
            p._m1_source_successor_reconstructor(None,{"valid":True},({}, {}, {}),evidence_view=lambda _:b"fake")

    def test_fake_report_or_callback_cannot_authorize_m2_history(self):
        for value in [{"verified_delta_only":True}, (lambda *_:b"fake",object()), True]:
            with self.assertRaises(p.PipelineError):p._m1_use_preserved_source_registry(value)

    def test_sealed_issuer_cannot_be_registered_by_a_caller(self):
        self.assertFalse(hasattr(p,"_m1_bind_source_reconstructor_issuer"))
        self.assertFalse(hasattr(p,"_m1_preserved_source_precheck"))

    def test_fake_reconstructor_remains_rejected(self):
        with self.assertRaises(p.PipelineError):p._m1_use_source_reconstructor((lambda *_:"A"*64,object()),{}, {},("P","C","A"))


if __name__=="__main__":unittest.main()
