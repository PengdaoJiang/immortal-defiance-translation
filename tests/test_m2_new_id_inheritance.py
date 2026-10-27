"""Late NOM allocation only. Synthetic passes are not literary receipts.

The real fixtures deliberately preserve, and assert, identity-binding failures.
They must not manufacture old task UUIDs or insert a future UUID into old A.
"""
import copy
import json
import unittest
from pathlib import Path
from unittest import mock

import test_m2_inherited_counter as previous

p = previous.p
REPOSITORY = previous.REPOSITORY
REPO_INPUT_LOCKS = p.M2_EXTERNAL_INPUT_LOCKS
REPO_TP_COUNT = p.M2_EXTERNAL_TP_COUNT
JOB = REPOSITORY / 'build/cli-construction/resume-m2-new-id-inheritance-20261004-d/job-01'


class NewIdTests(unittest.TestCase):
    setUp = previous.CounterTests.setUp
    prepare_inherited = previous.CounterTests.prepare_inherited
    replace_chain_texts = previous.CounterTests.replace_chain_texts
    rehash = previous.CounterTests.rehash
    project_with_reviews = previous.CounterTests.project_with_reviews
    assert_inherited_invalid = previous.CounterTests.assert_inherited_invalid

    def addition(self, token='OLD-PROPOSAL'):
        # Each subcase starts with the same inventory, not leftovers from a
        # preceding deliberately invalid addition.
        self.fx.tables['items'] = [self.fx.item]
        group, member = self.prepare_inherited()
        item = copy.deepcopy(self.fx.item)
        item.update(item_id='NOM-003338', zh_form='凡尘')
        self.fx.tables['items'].append(item)
        group.update(input_ids=['item:NOM-003338'], item_ids=['NOM-003338'])
        member.update(item_id='NOM-003338', input_ids=['item:NOM-003338'])
        self.fx.tables['chinese-origins'][0]['item_id'] = 'NOM-003338'
        self.fx.screening['dispositions'][1].update(
            input_ids=['item:NOM-000001', 'TP-001'], item_ids=['NOM-000001'])
        chain = group['inherited_chain']
        replacements = {}
        for role in ('producer', 'counter_review'):
            path = self.fx.root / chain[role]['artifact']['path']
            replacements['producer' if role == 'producer' else 'review'] = (
                path.read_text(encoding='utf-8').replace('NOM-000001', token) + ' 「凡尘」。')
        self.replace_chain_texts(group, member, **replacements)
        member['reviewed_scope']['original_member_token'] = token
        self.rehash(group, member)
        return group, member

    def valid_report(self):
        self.fx.sync()
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        return report

    def record(self, group):
        return dict(group_id=group['group_id'], record_sha256=p.canonical_payload_sha256(group),
                    disposition='pass', checked_input_ids=list(group['input_ids']))

    def test_future_id_maps_exact_old_key_and_needs_full_project(self):
        group, member = self.addition()
        report = self.valid_report()
        self.assertEqual(report['external_screening']['inherited_item_ids'], ['NOM-003338'])
        for role in ('producer', 'counter_review', 'adjudication'):
            self.assertNotIn('NOM-003338', (self.fx.root / group['inherited_chain'][role]['artifact']['path']).read_text(encoding='utf-8'))
        self.assertFalse(self.project_with_reviews(report, [])['complete'])
        for checked in ([], ['item:NOM-000001']):
            record = self.record(group)
            record['checked_input_ids'] = checked
            self.assertFalse(self.project_with_reviews(report, [record], create=False)['complete'])
        snapshot = self.project_with_reviews(report, [self.record(group)], create=False)
        self.assertTrue(snapshot['complete'], snapshot['errors'])

    def test_future_id_without_declared_mapping_still_rejected(self):
        group, member = self.addition()
        del member['reviewed_scope']['original_member_token']
        self.rehash(group, member)
        self.assert_inherited_invalid('absent from the exact reviewed scope')

    def test_existing_nom_cannot_opt_into_mapping_even_if_only_in_repair(self):
        for repair_only in (False, True):
            with self.subTest(repair_only=repair_only):
                group, member = self.prepare_inherited()
                member['reviewed_scope']['original_member_token'] = '合成文化义与本书改写有别'
                if repair_only:
                    witness = copy.deepcopy(self.fx.item)
                    witness['item_id'] = 'NOM-000002'
                    self.fx.tsv(self.fx.root/'frozen-formal.tsv', p.NOMENCLATURE_TABLE_SCHEMAS['items'], [witness])
                    self.fx.locks[0].update(self.fx.ref(self.fx.root/'frozen-formal.tsv'))
                    retired = copy.deepcopy(self.fx.screening['dispositions'][1])
                    retired.update(group_id='M2-SCREEN-OLD-002', input_ids=['item:NOM-000002'],
                                   mode='historical-exit', destination='retained-history')
                    self.fx.screening['dispositions'].append(retired)
                self.rehash(group, member)
                self.assert_inherited_invalid('requires one actual-addition input')

    def test_exact_chinese_form_allowed_but_embedded_substrings_rejected(self):
        group, member = self.addition('凡尘')
        self.valid_report()
        for full, short in [('OLD-PROPOSAL-LONG', 'OLD-PROPOSAL'), ('行云流水术', '行云流水'), ('大行云流水', '行云流水')]:
            with self.subTest(full=full):
                group, member = self.addition(full)
                member['reviewed_scope']['original_member_token'] = short
                self.rehash(group, member)
                self.assert_inherited_invalid('absent from the exact reviewed scope')

    def test_invalid_or_existing_id_tokens_fail_closed(self):
        for token in (None, {}, '', ' ', '**', 'OLD\nPROPOSAL', ' OLD-PROPOSAL', 'NOM-000001', 'TP-001'):
            with self.subTest(token=token):
                group, member = self.addition()
                member['reviewed_scope']['original_member_token'] = token
                self.rehash(group, member)
                self.assert_inherited_invalid('exact proposal key or Chinese form')

    def test_mapping_cannot_absorb_tp_or_another_inventory_input(self):
        group, member = self.addition()
        member['input_ids'].append('TP-001')
        group['input_ids'].append('TP-001')
        self.fx.screening['dispositions'][1]['input_ids'].remove('TP-001')
        self.rehash(group, member)
        self.assert_inherited_invalid('requires one actual-addition input')

    def test_token_and_reviewed_scope_drift_are_projection_bound(self):
        for field, value, message in [('original_member_token', '凡尘', 'projection has drifted'),
                                       ('sha256', '0'*64, 'reviewed scope text hash has drifted'),
                                       ('end_line', 999, 'reviewed scope line range is invalid')]:
            group, member = self.addition()
            member['reviewed_scope'][field] = value
            self.assert_inherited_invalid(message)

    def test_rehashed_mapping_invalidates_project_subject(self):
        group, member = self.addition()
        report = self.valid_report()
        self.assertTrue(self.project_with_reviews(report, [self.record(group)])['complete'])
        before = p.governed_subject_sha256(p.m2_nomenclature_snapshot_document(report, self.fx.critical))
        member['reviewed_scope']['original_member_token'] = '凡尘'
        self.rehash(group, member)
        changed = self.valid_report()
        after = p.governed_subject_sha256(p.m2_nomenclature_snapshot_document(changed, self.fx.critical))
        self.assertNotEqual(before, after)
        self.assertFalse(p.validate_m2_nomenclature_snapshot(changed, self.fx.critical,
            snapshot_path=self.fx.snapshot, receipt_path=self.fx.registry)['complete'])

    def test_original_member_cannot_map_twice_within_or_across_groups(self):
        for scenario in ('same-group', 'across-groups', 'aliased-producer'):
            group, member = self.addition()
            item = copy.deepcopy(self.fx.tables['items'][-1])
            item.update(item_id='NOM-003339', zh_form='大道无情')
            self.fx.tables['items'].append(item)
            claim = copy.deepcopy(self.fx.tables['chinese-origins'][0])
            claim.update(claim_id='ZHOR-000002', item_id=item['item_id'])
            self.fx.tables['chinese-origins'].append(claim)
            second = copy.deepcopy(member)
            second.update(item_id=item['item_id'], input_ids=['item:'+item['item_id']], claim_ids=[claim['claim_id']])
            if scenario != 'same-group':
                other = copy.deepcopy(group)
                other.update(group_id='M2-SCREEN-SECOND', input_ids=second['input_ids'],
                             item_ids=[item['item_id']], required_claim_ids=second['claim_ids'])
                other['inherited_chain']['members'] = [second]
                if scenario == 'aliased-producer':
                    old = other['inherited_chain']['producer']['artifact']
                    path = self.fx.root/'same-producer-bytes.md'
                    path.write_bytes((self.fx.root/old['path']).read_bytes())
                    ref = self.fx.ref(path)
                    other['inherited_chain']['producer']['artifact'] = ref
                    other['evidence'] = [ref if r==old else r for r in other['evidence']]
                self.fx.screening['dispositions'].append(other)
            else:
                other = group
                group['input_ids'] += second['input_ids']
                group['item_ids'].append(item['item_id'])
                group['required_claim_ids'] += second['claim_ids']
                group['inherited_chain']['members'].append(second)
            self.rehash(other, second)
            self.assert_inherited_invalid('original member token maps to multiple actual additions')

    def test_original_scope_must_still_belong_to_locked_chain(self):
        group, member = self.addition()
        path = self.fx.root/'unlocked.md'
        path.write_text('OLD-PROPOSAL\n', encoding='utf-8')
        ref = self.fx.ref(path)
        group['evidence'].append(ref)
        member['reviewed_scope'].update(artifact=ref, sha256=p.sha256_text('OLD-PROPOSAL\n'))
        self.rehash(group, member)
        self.assert_inherited_invalid('outside the original reviewed chain')

    def test_new_id_preserves_three_tasks_predecessor_and_artifact_locks(self):
        for mutation, message in [('same-task', 'three distinct task_id'), ('predecessor', 'does not lock the inherited producer'),
                                  ('artifact', 'missing or drifted')]:
            group, member = self.addition()
            chain = group['inherited_chain']
            if mutation == 'same-task': chain['counter_review']['task_id'] = chain['producer']['task_id']
            if mutation == 'predecessor': chain['counter_review']['locks_producer_sha256'] = '0'*64
            if mutation == 'artifact': chain['producer']['artifact']['sha256'] = '0'*64
            self.assert_inherited_invalid(message)

    def test_new_id_preserves_source_anchor_and_limit_checks(self):
        for mutation, message in [('source', 'projection has drifted'), ('limit', 'projection has drifted'),
                                  ('anchor', 'local source anchor is unknown')]:
            group, member = self.addition()
            if mutation == 'source': self.fx.source_rows[0]['title'] += 'changed'
            if mutation == 'limit': group['limits'] += 'changed'
            if mutation == 'anchor': group['local_anchors'][0]['sha256'] = '0'*64
            self.assert_inherited_invalid(message)

    def test_new_id_project_task_identity_still_independent(self):
        group, _ = self.addition()
        report = self.valid_report()
        self.fx.project(report, tasks=['11111111-1111-1111-1111-111111111111']*3)
        checked = self.project_with_reviews(report, [self.record(group)], create=False)
        self.assertFalse(checked['complete'])

    def test_new_id_failed_registered_chain_not_revived(self):
        group, _ = self.addition()
        chain = group['inherited_chain']
        row = dict(task_id=chain['adjudication']['task_id'], role='adjudicator', stage='M2', status='unresolved',
                   output_path=chain['adjudication']['artifact']['path'], output_sha256=chain['adjudication']['artifact']['sha256'],
                   input_sha256=chain['counter_review']['artifact']['sha256'])
        _, errors = p._validate_m2_external_inherited_chain(group,
            item_owners={r['item_id']:r for r in self.fx.tables['items']}, tables=self.fx.tables,
            source_metadata={r['source_id']:r for r in self.fx.source_rows},
            evidence_refs={(r['path'],r['sha256']) for r in group['evidence']},
            group_anchors={r['anchor']:r['sha256'] for r in group['local_anchors']},
            actual_addition_ids={'NOM-003338'}, receipts={'by_id':{'old':row}})
        self.assertIn('receipt is failed', '\n'.join(errors))


class RealLockedExamples(unittest.TestCase):
    """Full relevant C row/section, original source metadata and declared anchors.

    Do not read novel text or source webpages. Failure here is an asserted,
    documented identity-binding boundary, not a false success report.
    """
    def locked(self, ref):
        ref = {k:ref[k] for k in ('path','sha256')}
        path = REPOSITORY/ref['path']
        self.assertEqual(p.sha256_bytes(path.read_bytes()), ref['sha256'])
        return ref, path.read_text(encoding='utf-8')

    def check_real(self, name, item_id, original_token, refs, texts, tasks, scope_start, scope_end,
                   item, claims, sources, anchor, limit, a_excerpt):
        rows = texts[1].splitlines(keepends=True)
        start = next(i for i,line in enumerate(rows) if line.startswith(scope_start))
        end = next((i for i in range(start+1,len(rows)) if rows[i].startswith(scope_end)),len(rows))
        scope = dict(artifact=refs[1], start_line=start+1, end_line=end,
                     sha256=p.sha256_text(''.join(rows[start:end])), original_member_token=original_token)
        item = dict(item, item_id=item_id)
        for index, claim in enumerate(claims,1):
            claim.update(item_id=item_id, status='supported')
        tables = {'chinese-origins':claims, 'name-analysis':[]}
        chain = dict(schema_version=2, producer=dict(task_id=tasks[0], artifact=refs[0]),
            counter_review=dict(task_id=tasks[1], artifact=refs[1], locks_producer_sha256=refs[0]['sha256']),
            adjudication=dict(task_id=tasks[2], artifact=refs[2], locks_counter_review_sha256=refs[1]['sha256'],
                              disposition='adopted-with-limits', disposition_excerpt=a_excerpt), members=[])
        group = dict(group_id='M2-SCREEN-REAL-ADDITION', mode='reuse', input_ids=['item:'+item_id], item_ids=[item_id],
            required_claim_ids=[c['claim_id'] for c in claims], local_anchors=[anchor], evidence=refs,
            inherited_chain=chain, in_book_interpretation=item['notes'], limits=limit,
            later_translation_guidance='按锁定A差分、完整C和P未冲突部分消费；本载荷仅供技术测试。')
        member = dict(item_id=item_id, input_ids=group['input_ids'], claim_ids=group['required_claim_ids'],
            source_ids=sorted(sources), name_analysis_ids=[], external_claims=[], local_anchors=[anchor],
            adjudication_excerpt=a_excerpt, reviewed_scope=scope, projection_sha256='')
        chain['members'] = [member]
        def rehash():
            member['projection_sha256'] = p.canonical_payload_sha256(
                p._m2_external_inherited_member_projection(group,member,tables=tables,source_metadata=sources))
        def validate(addition_ids):
            return p._validate_m2_external_inherited_chain(group,item_owners={item_id:item},tables=tables,
                source_metadata=sources,evidence_refs={(r['path'],r['sha256']) for r in refs},
                group_anchors={anchor['anchor']:anchor['sha256']}, actual_addition_ids=addition_ids)[1]
        with mock.patch.object(p,'ROOT',REPOSITORY), mock.patch.object(p,'M2_EXTERNAL_INPUT_LOCKS',REPO_INPUT_LOCKS), \
                mock.patch.object(p,'M2_EXTERNAL_TP_COUNT',REPO_TP_COUNT):
            census = p.m2_external_input_census({item_id:item})
            addition_ids = {v['item_id'] for v in census.values() if v.get('variants') and
                            all(x['source']=='actual-addition' for x in v['variants'])}
            self.assertIn(item_id, addition_ids)
            del scope['original_member_token']
            rehash()
            before = validate(addition_ids)
            self.assertIn('absent from the exact reviewed scope', '\n'.join(before))
            scope['original_member_token'] = original_token
            rehash()
            after = validate(addition_ids)
            self.assertTrue(after, 'Real unresolved identity must not be bypassed')
            self.assertFalse(any('scope' in e or 'projection' in e or 'source locator' in e for e in after), after)
            self.assertTrue(all('task_id' in e or 'task identities' in e for e in after), after)
        output = dict(name=name, fixture_only=True, group=group, tables=tables, sources=sources,
            item=item, before_errors=before, after_errors=after,
            limitation='保留原身份拒绝，不接受整链；七项新ID只为本job测试配对，不代表主线分配表。')
        target = JOB/(name+'.fixture.json')
        payload = json.dumps(output,ensure_ascii=False,indent=2)+'\n'
        self.assertTrue(target.is_file(), 'Original reviewed real fixture must remain available')
        self.assertEqual(target.read_text(encoding='utf-8'), payload, 'Do not overwrite an existing real fixture')

    def test_real_three_social_nearmoon_original_key(self):
        assembly_ref = dict(path='data/nomenclature/discovery/r1-20261004-three-social-idioms.assembly-input.json',
                            sha256='4E2898D6192017047C45E8113C167084AA3E06F273A1DE4D52354369B5AB5C55')
        _, text = self.locked(assembly_ref)
        assembly = json.loads(text)
        _, payload_text = self.locked(assembly['producer'])
        payload = json.loads(payload_text)
        pairs = [self.locked(assembly[key]) for key in ('producer_readable','counter_reviewer','adjudicator')]
        refs, texts = map(list,zip(*pairs))
        token = 'N11982-C-NEARMOON'
        item_id = assembly['item_ids'][token]
        proposal = next(x for x in payload['payload']['n1_proposals'] if x['item_proposal_key']==token)
        item = proposal['proposed_item_record_without_stable_id']
        origin = next(x for x in payload['input_manifest']['key_anchors'] if x['paragraph_id']==item['context_anchor'])
        anchor = dict(anchor=origin['paragraph_id'],sha256=origin['critical_sha256'])
        claims = []
        for old in payload['payload']['claim_proposals']:
            if old['item_proposal_key']!=token or old['claim_type']=='novel-sense': continue
            row = {k:'' for k in p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins']}
            row.update({k:old[k] for k in ('claim_type','lineage','source_id','locator','accessed_at','notes')})
            row.update(claim_id=assembly['claim_ids'][old['proposal_key']],claim_text=old['claim_zh'],
                       evidence_excerpt_or_fact=old['claim_zh'])
            claims.append(row)
        sources = {x['record']['source_id']:x['record'] for x in payload['input_manifest']['source_rows']
                   if x['record']['source_id']=='SRC-MOE-REVISED'}
        self.check_real('real-three-social-nearmoon',item_id,token,refs,texts,
            [assembly[k]['task_id'] for k in ('producer','counter_reviewer','adjudicator')],
            '### SSI-N1-NEARMOON', '### SSI-N1-RICE',item,claims,sources,anchor,
            '人物戏语不证明王林来意或已得女子；辞典释义与苏麟故事转引分开，不声称亲校《清夜录》或作者直接引用；不增四字alias。',
            'SSI-N1-NEARMOON：近水楼台先得月 — accepted')

    def test_real_eighteen_first_seven_member_exact_chinese_form(self):
        _, text = self.locked(dict(path='data/nomenclature/discovery/r1-20261004-eighteen-known.mechanical-draft.json',
                                  sha256='147962ACD098CA26C248604941D18B2BF8A00E6DA0366B95376A6A6C509BF3D4'))
        draft = json.loads(text)
        pairs = [self.locked(next(x for x in draft['input_locks'] if x['path'].endswith('seven-new-idioms.'+suffix+'.md')))
                 for suffix in ('producer','counter-review','adjudication')]
        refs,texts = map(list,zip(*pairs))
        obj = draft['objects'][0]
        self.assertEqual(obj['zh_form'],'人不犯我，我不犯人')
        item = obj['item_row_candidate']
        claims = []
        for index,old in enumerate(obj['external_claims'],1):
            row={k:old.get(k,'') for k in p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins']}
            row['claim_id']=f'ZHOR-{7208+index:06d}'  # fixture IDs only; no formal allocation asserted
            claims.append(row)
        sources = {x['source_id']:{k:x.get(k,'') for k in p.RESEARCH_SOURCE_HEADER}
                   for x in draft['source_keys'] if x['source_id'] in {c['source_id'] for c in claims}}
        self.check_real('real-eighteen-seven-first','NOM-003341',obj['zh_form'],refs,texts,
            [draft['chains']['seven']['P_task'],draft['chains']['seven']['C_task'],''],
            '| 人不犯我，我不犯人 |','| 行云流水 |',item,claims,sources,
            dict(anchor=obj['candidate_anchor']['context_anchor'],sha256=obj['candidate_anchor']['current_critical_sha256']),
            item['notes'], '1．人不犯我，我不犯人——采用。')


if __name__ == '__main__':
    unittest.main()
