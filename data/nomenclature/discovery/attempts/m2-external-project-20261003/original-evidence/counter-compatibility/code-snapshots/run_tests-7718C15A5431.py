"""Focused standard-library tests with a hard job-only write guard."""
import ast
import copy
import hashlib
import importlib
import json
import sys
import unittest
from pathlib import Path
from unittest import mock
from candidate_loader import JOB, ROOT, installed, install_write_guard, apply_patch

sys.dont_write_bytecode = True
install_write_guard()
context = installed()
p = importlib.import_module('scripts.novel_pipeline')
s = importlib.import_module('scripts.m2_recovery_successor')

class SourceSuccessorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = p.load_json(p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH)
        cls.raw = p.TASK_RECEIPTS_PATH.read_bytes()
        cls.receipts = p.validate_task_receipts()
        cls.gate = p.load_json(p.GATE_PATH)
        cls.route = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
        cls.prior = p.load_json(p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)

    def authority(self, receipts=None, gate=None):
        return s.composite_authority(p, p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH,
            self.receipts if receipts is None else receipts,
            self.gate if gate is None else gate)

    def injected(self, evidence):
        original = p.load_json
        def load(path):
            return evidence if path == p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH else original(path)
        return mock.patch.object(p, 'load_json', side_effect=load)

    def test_byte_exact_registry_back_through_both_successors(self):
        restored = s.restore_registry_bytes(self.raw, self.evidence['registry_transition'], expected_count=546, expected_stage='M1')
        before = ROOT/'build/cli-construction/root-m1-merge-20261003-a/before/data/governance/task-receipts.tsv'
        self.assertEqual(restored, before.read_bytes())
        old = s.restore_registry_bytes(restored, self.route['registry_transition'])
        expected = self.prior['current_governance_prestate']['task_receipts']
        self.assertEqual(len(old), expected['length'])
        self.assertEqual(p.sha256_bytes(old), expected['sha256'])

    def test_only_declared_fields_composed_and_no_m2_receipts_imported(self):
        result = self.authority()
        for field in ('frozen_recovery_plan','inherited_recovery_evidence','predecessor_incident','continuation_id'):
            self.assertEqual(result[field], self.prior[field])
        self.assertEqual(self.prior['current_invalid_report']['error_count'], 2190)
        self.assertEqual(result['current_invalid_report']['error_count'], 2227)
        self.assertEqual(len(result['m1_relock_authority']['accepted_batch_chains']), 182)
        appended = self.evidence['registry_transition']['appended_rows']
        self.assertTrue(all(row['stage']=='M1' for row in appended))
        self.assertFalse(self.gate['editorial_decisions']['chinese_nomenclature_research_completed'])

    def test_old_entry_does_not_silently_follow_new_state(self):
        with self.assertRaisesRegex(p.PipelineError, 'current boundary'):
            s.composite_authority(p,p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH,self.receipts,self.gate)

    def test_m1_append_identity_order_and_count_are_exact(self):
        for mutation in ('task_id','output_sha256','order','count','stage'):
            with self.subTest(mutation=mutation):
                delta = copy.deepcopy(self.evidence['registry_transition'])
                rows = delta['appended_rows']
                if mutation == 'order': rows.reverse()
                elif mutation == 'count': rows.pop()
                else: rows[0][mutation] = 'M2' if mutation=='stage' else '0'*64
                with self.assertRaises(ValueError):
                    s.restore_registry_bytes(self.raw,delta,expected_count=546,expected_stage='M1')

    def test_lifecycle_changes_cannot_alter_identity_or_count(self):
        for mutation in ('task_id','count','duplicate','status'):
            with self.subTest(mutation=mutation):
                delta = copy.deepcopy(self.evidence['registry_transition'])
                changes = delta['lifecycle_changes']
                if mutation=='count': changes.pop()
                elif mutation=='duplicate': changes[-1] = copy.deepcopy(changes[0])
                elif mutation=='status': changes[0]['after']['status']='accepted'
                else: changes[0]['before']['task_id']='0'*64
                with self.assertRaises(ValueError):
                    s.restore_registry_bytes(self.raw,delta,expected_count=546,expected_stage='M1')

    def test_undeclared_historical_registry_change_rejected(self):
        evidence = copy.deepcopy(self.evidence)
        evidence['registry_transition']['lifecycle_changes'][0]['before']['notes'] += ' unauthorized'
        with self.injected(evidence), self.assertRaisesRegex(p.PipelineError,'undeclared historical registry changes'):
            self.authority()

    def test_manifest_hash_identity_and_unrecorded_path_rejected(self):
        with mock.patch.object(p,'M2_RECOVERY_M1_SOURCE_SUCCESSOR_SHA256','0'*64), self.assertRaisesRegex(p.PipelineError,'manifest hash'):
            self.authority()
        evidence = copy.deepcopy(self.evidence); evidence['new_literary_acceptance']=True
        with self.injected(evidence), self.assertRaisesRegex(p.PipelineError,'identity differs'):
            self.authority()
        with self.assertRaisesRegex(p.PipelineError,'path differs'):
            s.composite_authority(p,JOB/'unknown.json',self.receipts,self.gate)

    def test_missing_evidence_rejected(self):
        original = Path.is_file
        def exists(path):
            return False if path==p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH else original(path)
        with mock.patch.object(Path,'is_file',exists), self.assertRaisesRegex(p.PipelineError,'manifest hash'):
            self.authority()

    def test_real_receipt_identity_edges_and_status_cannot_be_overridden(self):
        rid = self.evidence['registry_transition']['appended_rows'][0]['receipt_id']
        for field in ('task_id','status','input_sha256','review_of_receipt_id'):
            with self.subTest(field=field):
                receipts=copy.deepcopy(self.receipts)
                receipts['by_id'][rid][field]='forbidden'
                with self.assertRaisesRegex(p.PipelineError,'receipt identity or lock differs'):
                    self.authority(receipts=receipts)

    def test_unrelated_gate_or_silent_m1_relock_rejected(self):
        for kind in ('decision','lock'):
            gate=copy.deepcopy(self.gate)
            if kind=='decision':gate['editorial_decisions']['chinese_nomenclature_research_completed']=True
            else:gate['artifact_locks']['full_text_alignment_completed'][0]['sha256']='0'*64
            with self.assertRaisesRegex(p.PipelineError,'current gate differs'):
                self.authority(gate=gate)

    def test_second_active_drift_and_m1_drift_rejected(self):
        states={name:'verified' for name in p.REQUIRED_EDITORIAL_DECISIONS}
        for name in ('target_language_confirmed','full_text_alignment_completed'):
            with self.subTest(name=name):
                changed={**states,name:'drifted'}
                with mock.patch.object(p,'validate_gate_artifact_locks',return_value={'states':changed}), self.assertRaisesRegex(p.PipelineError,'requires verified active locks'):
                    p._resolve_m2_repair_prestate({'valid':False,'errors':[]},'0'*64,
                        accidental_prewrite_recovery_manifest=p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH)

    def test_source_proof_and_snapshot_boundary_rejected_on_drift(self):
        for kind in ('source','snapshot','chains','stale'):
            evidence=copy.deepcopy(self.evidence)
            if kind=='source': evidence['historical_critical_transition']['to_sha256']='0'*64
            elif kind=='snapshot': evidence['current_governance_prestate']['m2_snapshot']['sha256']='0'*64
            elif kind=='chains': evidence['m1_relock_authority']['accepted_batch_chains'].pop()
            else: evidence['m1_relock_authority']['stale_predecessor_receipt_ids'].pop()
            with self.injected(evidence), self.assertRaises(p.PipelineError): self.authority()

    def test_accepted_m1_lock_and_m0_contract_drift_rejected(self):
        original=Path.read_bytes
        for relative in ('data/editorial/patches.json','data/governance/schema.md'):
            target=ROOT/relative
            def read(path):
                raw=original(path)
                return raw+b' unauthorized' if path==target else raw
            with mock.patch.object(Path,'read_bytes',read), self.assertRaises(p.PipelineError):self.authority()

    def test_registry_cannot_be_invalid_or_contain_unknown_ids(self):
        with self.assertRaisesRegex(p.PipelineError,'valid receipt registry'):self.authority(receipts={**self.receipts,'valid':False})
        changed=copy.deepcopy(self.receipts); changed['by_id']['unknown']={}
        with self.assertRaisesRegex(p.PipelineError,'receipt identity or lock differs'):self.authority(receipts=changed)

    def test_pipeline_whole_stage_requirements_are_unchanged(self):
        before=(ROOT/'scripts/novel_pipeline.py').read_text(encoding='utf-8').replace('\r\n','\n')
        after=apply_patch(before,(JOB/'novel_pipeline.py.patch').read_text(encoding='utf-8'))
        def functions(text):
            return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(text).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
        original=functions(before); candidate=functions(after)
        for name in ('_prepare_m2_repair_registry','_validate_m2_repair_scope_topology','validate_nomenclature','validate_m2_nomenclature_snapshot','validate_chinese_alignment','_m2_repair_stale_prestate','m2_nomenclature_snapshot_document'):
            self.assertEqual(candidate[name],original[name],name)

    def test_input_fingerprint_tracks_new_successor_evidence(self):
        config=p.load_config()
        initial=p.build_input_fingerprint(config)
        original=Path.read_bytes
        def changed(path):
            raw=original(path)
            return raw+b' drift' if path==p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH else raw
        with mock.patch.object(Path,'read_bytes',changed):
            self.assertNotEqual(p.build_input_fingerprint(config),initial)

    def test_new_assemble_route_retains_all_successor_and_compatibility_locks(self):
        before=(ROOT/'scripts/novel_pipeline.py').read_text(encoding='utf-8').replace('\r\n','\n')
        after=apply_patch(before,(JOB/'novel_pipeline.py.patch').read_text(encoding='utf-8'))
        assembler=next(node for node in ast.parse(after).body if isinstance(node,ast.FunctionDef) and node.name=='assemble_m2_repair')
        start=next(i for i,node in enumerate(assembler.body) if isinstance(node,ast.AnnAssign) and isinstance(node.target,ast.Name) and node.target.id=='recovery_locks')
        stop=next(i for i,node in enumerate(assembler.body) if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='gate_document' for t in node.targets))
        fragment=ast.Module(body=assembler.body[start:stop],type_ignores=[])
        scope={**vars(p),'incident':{},'continuation':{},'resolved_prestate':{'incident_manifest_path':p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.resolve()}}
        exec(compile(fragment,'candidate-recovery-locks','exec'),scope)
        expected={path.relative_to(ROOT).as_posix():digest for path,digest in (
            (p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH,p.M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256),
            (p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH,p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256),
            (p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH,p.M2_RECOVERY_ROUTE_SUCCESSOR_SHA256),
            (p.M0_OPERATIONAL_COMPATIBILITY_PATH,p.M0_OPERATIONAL_COMPATIBILITY_SHA256),
            (p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH,p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_SHA256))}
        self.assertEqual({row['path']:row['sha256'] for row in scope['recovery_locks']},expected)

    def test_unknown_current_source_and_failure_set_are_rejected(self):
        decisions=p.validate_editorial_decisions(self.gate)
        locks={'states':{name:'verified' for name in p.REQUIRED_EDITORIAL_DECISIONS}}
        report={'valid':False,'errors':['unrecorded failure'],
            'item_count':self.evidence['current_invalid_report']['item_count'],
            'chinese_projection_sha256':self.evidence['current_invalid_report']['chinese_projection_sha256']}
        for sha,expected in (('0'*64,'critical transition'),(self.evidence['critical_transition']['to_sha256'],'validation failure set')):
            with self.subTest(sha=sha), mock.patch.object(p,'validate_chinese_alignment',return_value=self.evidence['m1_relock_authority']['required_qa']):
                with self.assertRaisesRegex(p.PipelineError,expected):
                    p._validate_m2_accidental_prewrite_continuation(p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH,
                        report,sha,corpus=object(),receipts=self.receipts,gate=self.gate,decisions=decisions,locks=locks)

def main():
    milestone=importlib.import_module('tests.test_milestones')
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(SourceSuccessorTests)
    for name in ('test_post_m1_m2_recovery_keeps_stage_acceptance_separate',
        'test_m0_subject_ignores_m1_writing_level_changes','test_m0_ordered_topology_signature_ignores_wording_only',
        'test_m0_subject_drifts_for_baseline_topology_and_contract_changes'):
        suite.addTest(milestone.MilestoneTests(name))
    historical=importlib.import_module('tests.test_m2_recovery_successor')
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(historical.M2RecoverySuccessorTests))
    protected=[ROOT/rel for rel in ('AGENTS.md','scripts/novel_pipeline.py','scripts/m2_recovery_successor.py',
        'tests/test_milestones.py','tests/test_m2_recovery_successor.py','data/governance/schema.md','data/governance/task-receipts.tsv','data/editorial/gate.json',
        'data/editorial/patches.json','data/editorial/m2-chinese-nomenclature-snapshot.json','data/termbase/entities.tsv')]
    protected.extend([p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH,p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH,p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH,p.M0_OPERATIONAL_COMPATIBILITY_PATH])
    def physical_hash(path):
        with path.open('rb') as stream:
            return hashlib.sha256(stream.read()).hexdigest().upper()
    hashes={x.relative_to(ROOT).as_posix():physical_hash(x) for x in protected}
    with (JOB/'targeted-tests.log').open('w',encoding='utf-8') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    after={x.relative_to(ROOT).as_posix():physical_hash(x) for x in protected}
    assert hashes==after,'Protected project files changed'
    summary={'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
        'success':result.wasSuccessful(),'write_guard':'all mutations outside job rejected',
        'protected_hashes_unchanged':hashes,'formal_write_executed':False}
    (JOB/'test-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='protected_hashes_unchanged'}),flush=True)
    context.close()
    return 0 if result.wasSuccessful() else 1

if __name__=='__main__':sys.exit(main())
