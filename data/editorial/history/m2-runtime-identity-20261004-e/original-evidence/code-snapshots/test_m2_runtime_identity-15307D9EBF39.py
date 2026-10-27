"""Existing host witnesses plus synthetic rejection contracts; no receipt issuance."""
import copy
import json
import unittest
from pathlib import Path
from unittest import mock

import test_m2_new_id_inheritance as previous

p = previous.p
REPOSITORY = previous.REPOSITORY
JOB = REPOSITORY/'build/cli-construction/resume-m2-runtime-identity-20261004-e/job-01'
PRIOR = REPOSITORY/'build/cli-construction/resume-m2-new-id-inheritance-20261004-d/job-01'
WITNESSES = json.loads((JOB/'runtime-witnesses.json').read_text(encoding='utf-8'))


class RealRuntimeTests(unittest.TestCase):
    def real_case(self, filename, witness_name):
        fixture = json.loads((PRIOR/filename).read_text(encoding='utf-8'))
        group = fixture['group']
        witness = next(x for x in WITNESSES if x['name']==witness_name)
        a = group['inherited_chain']['adjudication']
        self.assertEqual(a['artifact'], witness['artifact'])
        def validate():
            return p._validate_m2_external_inherited_chain(group,
                item_owners={fixture['item']['item_id']:fixture['item']}, tables=fixture['tables'],
                source_metadata=fixture['sources'],
                evidence_refs={(r['path'],r['sha256']) for r in group['evidence']},
                group_anchors={r['anchor']:r['sha256'] for r in group['local_anchors']},
                actual_addition_ids={fixture['item']['item_id']})
        with mock.patch.object(p, 'ROOT', REPOSITORY):
            self.assertEqual(validate()[1], fixture['after_errors'])
            # Read the identity from the locked actual witness, never from owner.
            a['task_id'] = witness['task_id']
            self.assertIn('task identities','\n'.join(validate()[1]))
            a['runtime_evidence'] = copy.deepcopy(witness['runtime_evidence'])
            group['evidence'].extend(a['runtime_evidence'].values())
            memberships, errors = validate()
            self.assertEqual(errors, [])
            self.assertIn(fixture['item']['item_id'], memberships)
            if witness_name=='three-social':
                self.assertEqual(group['inherited_chain']['producer']['task_id'], '/root/r1_n0_530_541_counter')
                self.assertEqual(group['inherited_chain']['counter_review']['task_id'], '/root/r1_n1_seven_counter')

    def test_real_three_social_existing_host_evidence_passes(self):
        self.real_case('real-three-social-nearmoon.fixture.json','three-social')

    def test_real_seven_existing_host_evidence_passes(self):
        self.real_case('real-eighteen-seven-first.fixture.json','seven')

    def test_eleven_and_tp_actual_host_artifact_binding_only(self):
        # Identity-only reuse: does not re-review TP or assert full member coverage.
        for witness in WITNESSES[2:]:
            with self.subTest(name=witness['name']), mock.patch.object(p, 'ROOT', REPOSITORY):
                refs={(x['path'],x['sha256']) for x in witness['runtime_evidence'].values()}
                p._validate_m2_inherited_adjudicator_runtime(witness, refs)


class RuntimeTests(unittest.TestCase):
    setUp = previous.NewIdTests.setUp
    prepare_inherited = previous.NewIdTests.prepare_inherited
    replace_chain_texts = previous.NewIdTests.replace_chain_texts
    rehash = previous.NewIdTests.rehash
    project_with_reviews = previous.NewIdTests.project_with_reviews
    assert_inherited_invalid = previous.NewIdTests.assert_inherited_invalid
    valid_report = previous.NewIdTests.valid_report
    record = previous.NewIdTests.record

    def prepare_runtime(self):
        group, member = self.prepare_inherited()
        a = group['inherited_chain']['adjudication']
        text = (self.fx.root/a['artifact']['path']).read_text(encoding='utf-8')
        self.replace_chain_texts(group, member, adjudication=text.replace(a['task_id'], '宿主thread.started绑定'))
        job = self.fx.root/'build/cli-construction/synthetic-runtime/job-01'
        job.mkdir(parents=True, exist_ok=True)
        (job/'adjudication.md').write_bytes((self.fx.root/a['artifact']['path']).read_bytes())
        result = 'Completed synthetic fixture: adjudication.md\n'
        (job/'result.md').write_text(result, encoding='utf-8')
        self.events = [
            dict(type='thread.started',thread_id=a['task_id']),
            dict(type='item.completed',item=dict(id='item_1',type='command_execution',
                command="Get-FileHash -LiteralPath 'adjudication.md'", status='completed',exit_code=0,
                aggregated_output='SHA256 '+a['artifact']['sha256'])),
            dict(type='item.completed',item=dict(id='item_2',type='agent_message',text=result)),
            dict(type='turn.completed'),
        ]
        self.request = dict(status='completed',task_id=a['task_id'],owner_task_id=group['inherited_chain']['producer']['task_id'],
            exit_code=0,result_sha256=p.sha256_bytes((job/'result.md').read_bytes()).lower(),
            args=['codex','--cd',str(job),'--output-last-message',str(job/'result.md')])
        (job/'request.json').write_text(json.dumps(self.request), encoding='utf-8')
        (job/'stdout.jsonl').write_text('\n'.join(map(json.dumps,self.events))+'\n', encoding='utf-8')
        a['runtime_evidence'] = {key:self.fx.ref(job/name) for key,name in
            [('request','request.json'),('stdout','stdout.jsonl'),('result','result.md'),('artifact','adjudication.md')]}
        group['evidence'].extend(a['runtime_evidence'].values())
        self.group, self.member, self.a, self.job = group, member, a, job
        self.fx.sync()
        return group, member

    def save(self, key):
        ref = self.a['runtime_evidence'][key]
        path = self.fx.root/ref['path']
        if key=='request':
            path.write_text(json.dumps(self.request),encoding='utf-8')
        elif key=='stdout':
            path.write_text('\n'.join(map(json.dumps,self.events))+'\n',encoding='utf-8')
        ref.update(self.fx.ref(path))

    def test_completed_runtime_is_valid_and_owner_has_no_identity_role(self):
        self.prepare_runtime()
        self.request['owner_task_id'] = 'not-a-task'
        self.save('request')
        self.valid_report()

    def test_no_runtime_evidence_preserves_original_rejection(self):
        self.prepare_runtime()
        del self.a['runtime_evidence']
        self.assert_inherited_invalid('adjudication does not identify all three task identities')

    def test_native_adjudicator_keeps_original_prose_route(self):
        group, member = self.prepare_inherited()
        a = group['inherited_chain']['adjudication']
        text = (self.fx.root/a['artifact']['path']).read_text(encoding='utf-8')
        native = '/root/existing_native_adjudicator'
        self.replace_chain_texts(group, member, adjudication=text.replace(a['task_id'], native))
        a['task_id'] = native
        self.valid_report()

    def test_bad_optional_runtime_cannot_hide_behind_valid_prose_route(self):
        group, _ = self.prepare_inherited()
        group['inherited_chain']['adjudication']['runtime_evidence'] = {}
        self.assert_inherited_invalid('runtime evidence keys mismatch')

    def test_owner_cannot_substitute_for_runtime_task(self):
        self.prepare_runtime()
        self.request['owner_task_id'] = self.a['task_id']
        self.request['task_id'] = 'dddddddd-dddd-dddd-dddd-dddddddddddd'
        self.save('request')
        self.assert_inherited_invalid('runtime task_id must match')

    def test_requested_identity_must_match_first_event(self):
        for mutation in ('wrong_id','later_start','duplicate_start'):
            with self.subTest(mutation=mutation):
                self.prepare_runtime()
                if mutation=='wrong_id': self.events[0]['thread_id']='dddddddd-dddd-dddd-dddd-dddddddddddd'
                if mutation=='later_start': self.events.insert(0,dict(type='item.started'))
                if mutation=='duplicate_start': self.events.insert(1,self.events[0].copy())
                self.save('stdout')
                self.assert_inherited_invalid('runtime task_id must match')

    def test_uncompleted_request_nonzero_exit_and_unfinished_turn_rejected(self):
        for field,value in [('status','failed'),('status','running'),('exit_code',1),('exit_code',None),('exit_code',False)]:
            with self.subTest(field=field,value=value):
                self.prepare_runtime()
                self.request[field]=value
                self.save('request')
                self.assert_inherited_invalid('not completed with exit 0')
        self.prepare_runtime()
        self.events[-1]['type']='turn.failed'
        self.save('stdout')
        self.assert_inherited_invalid('completed turn')

    def test_each_runtime_lock_must_match_and_be_in_group_evidence(self):
        for key in ('request','stdout','result','artifact'):
            with self.subTest(key=key):
                self.prepare_runtime()
                self.a['runtime_evidence'][key]['sha256']='0'*64
                self.assert_inherited_invalid('evidence missing or drifted')
                self.prepare_runtime()
                self.group['evidence'].remove(self.a['runtime_evidence'][key])
                self.assert_inherited_invalid('absent from dispositions.evidence')

    def test_mixed_jobs_and_wrong_invocation_rejected(self):
        self.prepare_runtime()
        ref=self.a['runtime_evidence']['stdout']
        path=self.fx.root/'build/cli-construction/other/job-01/stdout.jsonl'
        path.parent.mkdir(parents=True)
        path.write_bytes((self.fx.root/ref['path']).read_bytes())
        ref.update(self.fx.ref(path))
        self.assert_inherited_invalid('same original job')
        self.prepare_runtime()
        self.request['args'][2]=str(path.parent)
        self.save('request')
        self.assert_inherited_invalid('invocation job/result path differs')

    def test_wrong_artifact_bytes_cannot_bind_archive(self):
        self.prepare_runtime()
        (self.job/'adjudication.md').write_text('Some other output.',encoding='utf-8')
        self.save('artifact')
        self.assert_inherited_invalid('differs from its archived adjudication')

    def test_changed_archive_and_job_cannot_borrow_old_runtime_lock(self):
        self.prepare_runtime()
        path=self.fx.root/self.a['artifact']['path']
        path.write_bytes(path.read_bytes()+b'\nFuture payload\n')
        self.a['artifact'].update(self.fx.ref(path))
        (self.job/'adjudication.md').write_bytes(path.read_bytes())
        self.save('artifact')
        self.assert_inherited_invalid('stdout does not attest the exact completed artifact hash')

    def test_completed_result_requires_host_hash_and_last_message(self):
        self.prepare_runtime()
        self.request['result_sha256']='0'*64
        self.save('request')
        self.assert_inherited_invalid('request does not lock its completed result')
        self.prepare_runtime()
        (self.job/'result.md').write_text('Future adjudication.md',encoding='utf-8')
        self.save('result')
        self.request['result_sha256']=self.a['runtime_evidence']['result']['sha256'].lower()
        self.save('request')
        self.assert_inherited_invalid('does not match its delivered artifact message')

    def test_hash_in_command_or_failed_output_is_not_completion_attestation(self):
        for mutation in ('command_only','failed_command','wrong_file','no_hash','substring'):
            with self.subTest(mutation=mutation):
                self.prepare_runtime()
                item=self.events[1]['item']
                if mutation=='command_only':
                    item['command']+=' '+item['aggregated_output']; item['aggregated_output']=''
                if mutation=='failed_command': item['exit_code']=1
                if mutation=='wrong_file': item['command']="Get-FileHash 'future.md'"
                if mutation=='no_hash': item['aggregated_output']='file exists'
                if mutation=='substring': item['aggregated_output']='0'+self.a['artifact']['sha256']+'F'
                self.save('stdout')
                self.assert_inherited_invalid('stdout does not attest')

    def test_same_identity_still_rejected_with_matching_host_evidence(self):
        self.prepare_runtime()
        task=self.group['inherited_chain']['producer']['task_id']
        self.a['task_id']=self.request['task_id']=self.events[0]['thread_id']=task
        self.save('request'); self.save('stdout')
        self.assert_inherited_invalid('three distinct task_id')

    def test_existing_failed_receipt_not_revived_by_runtime(self):
        self.prepare_runtime()
        for status in ('unresolved','rework-required','stale','superseded'):
            row=dict(task_id=self.a['task_id'],role='adjudicator',stage='M2',status=status,
                output_path=self.a['artifact']['path'],output_sha256=self.a['artifact']['sha256'],
                input_sha256=self.group['inherited_chain']['counter_review']['artifact']['sha256'])
            _, errors=p._validate_m2_external_inherited_chain(self.group,
                item_owners={x['item_id']:x for x in self.fx.tables['items']},tables=self.fx.tables,
                source_metadata={x['source_id']:x for x in self.fx.source_rows},
                evidence_refs={(x['path'],x['sha256']) for x in self.group['evidence']},
                group_anchors={x['anchor']:x['sha256'] for x in self.group['local_anchors']},
                receipts={'by_id':{'old':row}})
            self.assertIn('receipt is failed','\n'.join(errors))

    def test_predecessor_identity_locks_and_disposition_requirements_unchanged(self):
        for mutation,message in [('P_lock','does not lock the inherited producer'),
                                 ('C_lock','does not lock the inherited counter-review'),
                                 ('disposition','has no adopting disposition'),
                                 ('excerpt','disposition is not explicit'),
                                 ('P_identity','does not identify all three task identities')]:
            with self.subTest(mutation=mutation):
                self.prepare_runtime()
                if mutation=='P_lock': self.group['inherited_chain']['counter_review']['locks_producer_sha256']='0'*64
                if mutation=='C_lock': self.a['locks_counter_review_sha256']='0'*64
                if mutation=='disposition': self.a['disposition']='unresolved'
                if mutation=='excerpt': self.a['disposition_excerpt']='not in the old A'
                if mutation=='P_identity': self.group['inherited_chain']['producer']['task_id']='eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee'
                self.assert_inherited_invalid(message)

    def test_runtime_only_allowed_for_cli_adjudicator_not_native_or_other_roles(self):
        self.prepare_runtime()
        self.a['task_id']=self.request['task_id']=self.events[0]['thread_id']='/root/native_history'
        self.save('request'); self.save('stdout')
        self.assert_inherited_invalid('runtime task_id must match')
        self.prepare_runtime()
        self.group['inherited_chain']['producer']['runtime_evidence']=self.a['runtime_evidence']
        self.assert_inherited_invalid('inherited producer structure differs')

    def test_malformed_runtime_fails_closed(self):
        for invalid in (None,[],{},dict(owner_task_id='cccccccc-cccc-cccc-cccc-cccccccccccc')):
            self.prepare_runtime()
            self.a['runtime_evidence']=invalid
            self.assert_inherited_invalid('runtime evidence keys mismatch')
        for malformed in ('not json','null','[1]'):
            self.prepare_runtime()
            (self.job/'request.json').write_text(malformed,encoding='utf-8')
            self.a['runtime_evidence']['request'].update(self.fx.ref(self.job/'request.json'))
            self.assert_inherited_invalid('runtime evidence is invalid')
        for malformed in ([],[None],[{'type':'thread.started','item':None}]):
            self.prepare_runtime()
            self.events = malformed
            self.save('stdout')
            self.assert_inherited_invalid('runtime evidence is invalid')

    def test_current_project_still_reviews_full_mapping_and_runtime_evidence(self):
        group,_=self.prepare_runtime()
        report=self.valid_report()
        self.assertFalse(self.project_with_reviews(report,[])['complete'])
        record=self.record(group)
        record['checked_input_ids']=[]
        self.assertFalse(self.project_with_reviews(report,[record],create=False)['complete'])
        self.assertTrue(self.project_with_reviews(report,[self.record(group)],create=False)['complete'])
        # Even an irrelevant host owner change changes the locked current group;
        # the old PROJECT review cannot sign the new evidence silently.
        before=p.canonical_payload_sha256(group)
        self.request['owner_task_id']='changed owner ignored for identity'
        self.save('request')
        self.assertNotEqual(before,p.canonical_payload_sha256(group))
        report=self.valid_report()
        self.assertFalse(p.validate_m2_nomenclature_snapshot(report,self.fx.critical,
            snapshot_path=self.fx.snapshot,receipt_path=self.fx.registry)['complete'])


if __name__=='__main__':
    unittest.main()
