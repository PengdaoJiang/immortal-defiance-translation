"""Exact technical inheritance tests; historical authorship is never reassigned."""
import copy
import json
import unittest
from pathlib import Path
from unittest import mock
import test_m2_external_route as fixtures
p, successor = fixtures.p, fixtures.successor

PROJECT=Path('.')
CANDIDATE=Path(__file__).resolve().parents[1]
PRE_LEGACY=PROJECT/'build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/before'


class ExternalFoundationTests(unittest.TestCase):
    setUp=fixtures.ExternalRouteTests.setUp

    def foundation(self, include_chain=True):
        prior=json.loads((PROJECT/'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json').read_text(encoding='utf-8'))
        prior_path=self.fx.root/'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json'
        prior_path.parent.mkdir(parents=True,exist_ok=True)
        prior_path.write_bytes((PROJECT/prior_path.relative_to(self.fx.root)).read_bytes())
        previous=json.loads((PROJECT/prior['predecessor']['path']).read_text(encoding='utf-8'))
        refs=prior['current_files']+[prior[key] for key in ('predecessor','continuation','incident')]+previous['m0_authority']['locked_files']
        for ref in refs:
            path=self.fx.root/ref['path']
            path.parent.mkdir(parents=True,exist_ok=True)
            # Exercise the historical route with its actual frozen governance,
            # not the later seven-edit successor's live document.
            source = PRE_LEGACY/'codex-governance.md' if ref['path']=='docs/editorial/codex-governance.md' else PROJECT/ref['path']
            path.write_bytes(source.read_bytes())
        before_path=self.fx.root/'before-milestones.json'
        before_path.write_bytes((PROJECT/'data/editorial/history/milestones-before-m2-external-route-FD9C9CB137A8590340A192563B64119822061D1B2EB43384938D7B0F5B328E02.json').read_bytes())
        after_path=self.fx.root/'data/editorial/milestones.json'
        after_path.write_bytes((PRE_LEGACY/'milestones.json').read_bytes())
        self.after=json.loads(after_path.read_text(encoding='utf-8'))
        self.payload=copy.deepcopy(prior['foundation']['current_payload'])
        self.payload['milestone_contract_sha256']=p.sha256_bytes(after_path.read_bytes())
        self.compat=dict(schema_version=2,compatibility_id='M0-M2-EXTERNAL-COMPATIBILITY-20261003',predecessor=self.fx.ref(prior_path),before_milestones=self.fx.ref(before_path),
            file_transitions=[dict(path='AGENTS.md',before_sha256=next(r['sha256'] for r in prior['current_files'] if r['path']=='AGENTS.md'),after_sha256=p.sha256_bytes((self.fx.root/'AGENTS.md').read_bytes())),
                dict(path='data/editorial/milestones.json',before_sha256=prior['foundation']['current_payload']['milestone_contract_sha256'],after_sha256=p.sha256_bytes(after_path.read_bytes()))],
            current_payload=copy.deepcopy(self.payload),stable_projection_sha256=p.canonical_payload_sha256({k:v for k,v in self.payload.items() if k!='milestone_contract_sha256'}),
            new_literary_acceptance=False,technical_evidence=[],notes='仅技术承接，合成夹具；M0原subject与M1全文文学批准不重签。')
        self.compat_path=self.fx.root/'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
        self.fx.receipts=copy.deepcopy(previous['registry_transition']['appended_rows'])
        self.historical_receipts=copy.deepcopy(self.fx.receipts)
        if include_chain:
            subject=p.canonical_payload_sha256({k:v for k,v in self.compat.items() if k not in {'technical_evidence','notes'}})
            readable=self.fx.root/'data/technical.md'
            readable.write_text('合成技术核验；不是新增文学批准。',encoding='utf-8')
            for index in range(2):
                doc=dict(subject_sha256=subject,task_id=fixtures.TASKS[index],readable_evidence=self.fx.ref(readable))
                if index:
                    doc.update(producer_output_sha256=self.compat['technical_evidence'][0]['artifact']['sha256'],disposition='verified-technical-only')
                path=self.fx.root/f'data/technical-{index}.json'
                self.fx.write(path,doc)
                self.compat['technical_evidence'].append(dict(task_id=fixtures.TASKS[index],artifact=self.fx.ref(path)))
        self.fx.write(self.compat_path,self.compat)
        self.fx.tsv(self.fx.registry,p.TASK_RECEIPT_HEADER,self.fx.receipts)
        for name in ('M0_OPERATIONAL_COMPATIBILITY_PATH','M2_RECOVERY_ROUTE_SUCCESSOR_PATH','M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH','M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH'):
            original=getattr(p,name)
            relative=original.relative_to(CANDIDATE)
            self.stack.enter_context(mock.patch.object(p,name,self.fx.root/relative))
        self.stack.enter_context(mock.patch.object(p,'MILESTONE_CONTRACT_PATH',after_path))
        self.stack.enter_context(mock.patch.object(p,'m0_foundation_payload',side_effect=lambda audit:copy.deepcopy(self.payload)))
        real_contract_validator=p.validate_milestone_contract
        self.stack.enter_context(mock.patch.object(p,'validate_milestone_contract',side_effect=lambda path=after_path:real_contract_validator(path)))

    def compatibility(self):
        return successor.m0_external_route_compatibility(p,{'synthetic':True},p.validate_task_receipts(self.fx.registry))

    def test_positive_exact_transition_keeps_m0_subject_and_m1_unsigned(self):
        self.foundation()
        result=self.compatibility()
        self.assertTrue(result['valid'],result['errors'])
        self.assertFalse(result['new_literary_acceptance'])
        self.assertFalse(result['m1_re_signed'])
        self.assertFalse(result['receipt_input_rewritten'])
        self.assertEqual(self.fx.receipts[:3],self.historical_receipts)
        self.assertNotEqual(result['accepted_historical_subject_sha256'],result['current_subject_sha256'])

    def test_missing_technical_chain_does_not_inherit_acceptance(self):
        self.foundation(include_chain=False)
        with self.assertRaisesRegex(p.PipelineError,'technical evidence'):
            self.compatibility()

    def test_m0_core_target_identity_use_governance_are_rejected(self):
        self.foundation()
        original=copy.deepcopy(self.payload)
        for key,value in [('target_language','fr'),('project_id','other-project'),('use_scope',{'current_scope':'publication'}),('codex_governance_sha256','0'*64)]:
            with self.subTest(key=key):
                self.payload=copy.deepcopy(original)
                self.payload[key]=value
                with self.assertRaises(p.PipelineError):
                    self.compatibility()

    def test_m0_dag_and_non_m2_changes_are_rejected(self):
        self.foundation()
        for mutate in ('dag','M1'):
            with self.subTest(mutate=mutate):
                changed=copy.deepcopy(self.after)
                if mutate=='dag':
                    changed['milestones'][3]['depends_on']=['M2']
                else:
                    changed['milestones'][1]['exit_criteria']=['无需阅读全文的伪造M1改变。']
                self.fx.write(self.fx.root/'data/editorial/milestones.json',changed)
                with self.assertRaises(p.PipelineError):
                    self.compatibility()

    def test_m0_after_agents_and_before_witness_hash_drift_rejected(self):
        self.foundation()
        (self.fx.root/'AGENTS.md').write_text('unauthorized changed content',encoding='utf-8')
        with self.assertRaisesRegex(p.PipelineError,'drifted'):
            self.compatibility()
        (self.fx.root/'AGENTS.md').write_bytes((PROJECT/'AGENTS.md').read_bytes())
        (self.fx.root/'before-milestones.json').write_text('{}',encoding='utf-8')
        with self.assertRaisesRegex(p.PipelineError,'drifted'):
            self.compatibility()

    def test_m0_technical_self_review_is_rejected(self):
        self.foundation()
        self.compat['technical_evidence'][1]['task_id']=self.compat['technical_evidence'][0]['task_id']
        self.fx.write(self.compat_path,self.compat)
        with self.assertRaisesRegex(p.PipelineError,'technical review'):
            self.compatibility()

    def test_m2_progress_uses_input_dispositions_while_m1_remains_accepted(self):
        report=self.fx.validate()
        self.fx.project(report)
        snapshot=p.validate_m2_nomenclature_snapshot(report,self.fx.critical,snapshot_path=self.fx.snapshot,receipt_path=self.fx.registry)
        contract=json.loads((CANDIDATE/'data/editorial/milestones.json').read_text(encoding='utf-8'))
        config=json.loads((PROJECT/'project.json').read_text(encoding='utf-8'))
        expected=config['expected_structure']
        decisions={name:False for row in contract['milestones'] for name in row['decision_names']}
        for name in ('local_source_structure_policy_accepted','target_language_confirmed','intended_use_confirmed','full_text_alignment_completed'):
            decisions[name]=True
        audit=dict(source={'sha256':config['expected_source']['sha256']}, structure=dict(volumes=expected['volumes'],source_units=expected['source_units'],coverage=dict(missing_declared_numbers_after_range_expansion=[],repeated_declared_numbers_after_range_expansion=expected['repeated_declared_numbers'])),
            critical=dict(quote_balance=0,unicode_anomalies={},body_lines_with_four_ascii_spaces=0),search_index={'valid':True},termbase={'valid':True},task_receipts={'valid':True,'m0_project_chain':{'valid':True}},
            chinese_alignment={'valid':True,'complete_for_translation':True,'final_scope_count':2093,'scope_total':2093,'reviewed_scope_count':2093},nomenclature=report,m2_nomenclature_snapshot=snapshot)
        with mock.patch.object(p,'load_json',return_value={}),mock.patch.object(p,'load_config',return_value=config),mock.patch.object(p,'validate_editorial_decisions',return_value=decisions),mock.patch.object(p,'validate_gate_artifact_locks',return_value={'verified':decisions,'states':{}}):
            state=p.compute_pretranslation_milestones(audit,contract,{'valid':True})
            self.assertEqual(state['rows']['M1']['state'],'accepted')
            self.assertEqual(state['rows']['M2']['progress']['total'],2)
            self.assertEqual(state['rows']['M2']['progress']['unit'],'M2 locked input dispositions')
            self.assertNotEqual(state['rows']['M2']['state'],'accepted')
            self.assertNotEqual(state['rows']['M3']['state'],'accepted')
            decisions['chinese_nomenclature_research_completed']=True
            accepted=p.compute_pretranslation_milestones(audit,contract,{'valid':True})
            self.assertEqual(accepted['rows']['M2']['state'],'accepted')
            self.assertEqual(accepted['rows']['M1'],state['rows']['M1'])
            self.assertNotEqual(accepted['rows']['M3']['state'],'accepted')


if __name__=='__main__':
    unittest.main()
