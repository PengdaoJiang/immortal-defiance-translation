"""Independent C contracts. Synthetic projections do not issue formal IDs/receipts."""
import copy
import csv
import json
import unittest
from pathlib import Path
from unittest import mock

import test_m2_inherited_chain as inherited

p = inherited.p
REPOSITORY = Path('.')


class CounterTests(unittest.TestCase):
    setUp = inherited.InheritedChainTests.setUp
    prepare_inherited = inherited.InheritedChainTests.prepare_inherited
    project_with_reviews = inherited.InheritedChainTests.project_with_reviews
    assert_inherited_invalid = inherited.InheritedChainTests.assert_inherited_invalid

    def rehash(self, group, member):
        member['projection_sha256'] = p.canonical_payload_sha256(
            p._m2_external_inherited_member_projection(group, member, tables=self.fx.tables,
                source_metadata={r['source_id']: r for r in self.fx.source_rows}))
        self.fx.sync()

    def replace_chain_texts(self, group, member, *, producer=None, review=None, adjudication=None):
        chain = group['inherited_chain']
        previous_old = previous_new = None
        for role, replacement in [('producer', producer), ('counter_review', review), ('adjudication', adjudication)]:
            ref = chain[role]['artifact']
            path = self.fx.root / ref['path']
            text = path.read_text(encoding='utf-8') if replacement is None else replacement
            if previous_old:
                text = text.replace(previous_old, previous_new)
            previous_old = ref['sha256']
            path.write_text(text, encoding='utf-8')
            ref.update(self.fx.ref(path))
            previous_new = ref['sha256']
        chain['counter_review']['locks_producer_sha256'] = chain['producer']['artifact']['sha256']
        chain['adjudication']['locks_counter_review_sha256'] = chain['counter_review']['artifact']['sha256']
        text = (self.fx.root / chain['counter_review']['artifact']['path']).read_text(encoding='utf-8')
        member['reviewed_scope'] = dict(artifact=chain['counter_review']['artifact'], start_line=1,
            end_line=len(text.splitlines()), sha256=p.sha256_text(text))
        self.rehash(group, member)

    def tp(self):
        group, member = self.prepare_inherited()
        item_negative = self.fx.screening['dispositions'][1]
        item_negative.update(input_ids=['item:NOM-000001'], item_ids=['NOM-000001'])
        group.update(input_ids=['TP-001'], item_ids=[], required_claim_ids=[])
        claim = self.fx.tables['chinese-origins'][0]
        member.update(item_id='', input_ids=['TP-001'], claim_ids=[], name_analysis_ids=[],
            external_claims=[{k: v for k, v in claim.items() if k not in {'claim_id','item_id','evidence_receipt_id','status'}}])
        self.fx.tables['chinese-origins'] = []
        ref = group['inherited_chain']['counter_review']['artifact']
        text = (self.fx.root/ref['path']).read_text(encoding='utf-8').replace('NOM-000001', 'TP-001')
        self.replace_chain_texts(group, member, review=text)
        return group, member

    def test_tp_positive_without_nom_is_counted_and_project_bound(self):
        group, _ = self.tp()
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        self.assertEqual(report['external_screening']['external_required_inputs'], 1)
        self.assertEqual(report['external_screening']['external_satisfied_inputs'], 1)
        self.assertEqual(report['external_screening']['inherited_item_ids'], [])
        self.assertEqual(report['accepted_m2_dossiers'], 0)
        self.assertFalse(self.project_with_reviews(report, [])['complete'])
        record = dict(group_id=group['group_id'], record_sha256=p.canonical_payload_sha256(group),
                      checked_input_ids=['TP-001'], disposition='pass')
        result = self.project_with_reviews(report, [record], create=False)
        self.assertTrue(result['complete'], result['errors'])

    def test_tp_missing_claim_or_source_or_wrong_language_rejected(self):
        for mutation in ('claim', 'source', 'language', 'date', 'platform'):
            with self.subTest(mutation=mutation):
                group, member = self.tp()
                if mutation == 'claim': member['external_claims'] = []
                if mutation == 'source': member['source_ids'] = []
                if mutation == 'language': self.fx.source_rows[0]['language'] = 'en'
                if mutation == 'date': member['external_claims'][0]['accessed_at'] = 'yesterday'
                if mutation == 'platform': self.fx.source_rows[0]['locator'] = 'https://webnovel.com/x'
                self.rehash(group, member)
                self.assertFalse(self.fx.validate()['valid'])

    def test_tp_cannot_hide_positive_as_negative(self):
        group, _ = self.tp()
        group['mode'] = 'no-additional-external'
        self.assert_inherited_invalid('only valid for adopted external claims')

    def test_inherited_identity_still_needs_full_project_review(self):
        group, _ = self.prepare_inherited()
        group['identity_change'] = True
        self.fx.sync()
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        self.assertFalse(self.project_with_reviews(report, [])['complete'])

    def test_projection_drift_claim_limits_guidance_anchor_and_source(self):
        for mutation in ('claim','limits','guidance','source','anchor','scope'):
            with self.subTest(mutation=mutation):
                group, member = self.tp()
                if mutation == 'claim': member['external_claims'][0]['claim_text'] += 'new'
                if mutation == 'limits': group['limits'] += 'new'
                if mutation == 'guidance': group['later_translation_guidance'] += 'new'
                if mutation == 'source': self.fx.source_rows[0]['title'] += 'new'
                if mutation == 'anchor': member['local_anchors'][0]['sha256'] = '0'*64
                if mutation == 'scope': member['reviewed_scope']['sha256'] = '0'*64
                self.assert_inherited_invalid('projection has drifted')

    def test_recomputed_projection_still_stales_project_signature(self):
        group, member = self.tp()
        self.fx.project(self.fx.validate())
        group['limits'] += ' changed'
        self.rehash(group, member)
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        result = p.validate_m2_nomenclature_snapshot(report, self.fx.critical,
            snapshot_path=self.fx.snapshot, receipt_path=self.fx.registry)
        self.assertFalse(result['complete'])

    def test_summary_adjudication_need_not_repeat_member_claim_or_anchor(self):
        group, member = self.prepare_inherited()
        chain = group['inherited_chain']
        text = (f"A {inherited.TASKS[2]} adopts full C by {inherited.TASKS[1]} of P {inherited.TASKS[0]}. "
                f"{chain['counter_review']['artifact']['sha256']} Disposition adopted-with-limits.")
        member['adjudication_excerpt'] = 'Disposition adopted-with-limits.'
        self.replace_chain_texts(group, member, adjudication=text)
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])

    def test_scope_exact_member_token_not_prefix_or_unrelated_section(self):
        for replacement in ('NOM-0000019','NOM-000099'):
            group, member = self.prepare_inherited()
            path = self.fx.root/group['inherited_chain']['counter_review']['artifact']['path']
            self.replace_chain_texts(group, member,
                review=path.read_text(encoding='utf-8').replace('NOM-000001', replacement))
            self.assert_inherited_invalid('absent from the exact reviewed scope')

    def test_locked_attachment_scope_is_usable_but_unlocked_table_is_not(self):
        group, member = self.prepare_inherited()
        chain = group['inherited_chain']
        path = self.fx.root/'data/nomenclature/discovery/member-table.md'
        text = '| NOM-000001 | complete reviewed member |\n'
        path.write_text(text, encoding='utf-8')
        ref = self.fx.ref(path)
        review_path = self.fx.root/chain['counter_review']['artifact']['path']
        self.replace_chain_texts(group, member,
            review=review_path.read_text(encoding='utf-8') + '\nLocked table ' + ref['sha256'])
        chain['attachments'] = [dict(artifact=ref, locked_by=chain['counter_review']['artifact'])]
        group['evidence'].append(ref)
        member['reviewed_scope'] = dict(artifact=ref,start_line=1,end_line=1,sha256=p.sha256_text(text))
        self.rehash(group, member)
        report = self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        chain['attachments'][0]['locked_by'] = chain['producer']['artifact']
        self.assert_inherited_invalid('attachment hash is absent')

    def test_tp_cannot_absorb_inventory_or_unreviewed_tp(self):
        group, member = self.tp()
        member['input_ids'] = ['item:NOM-000001']
        self.assert_inherited_invalid('input membership differs')

    def test_invalid_scope_structure_fails_closed(self):
        for scope in (None, {}, {'artifact': []}):
            group, member = self.prepare_inherited()
            member['reviewed_scope'] = scope
            self.rehash(group, member)
            self.assert_inherited_invalid('reviewed scope keys mismatch')

    def test_registered_failed_inherited_chain_cannot_be_revived_by_omitting_receipt_ids(self):
        group, _ = self.prepare_inherited()
        chain = group['inherited_chain']
        row = dict(chain['adjudication']['artifact'],task_id=chain['adjudication']['task_id'],
                   role='adjudicator',stage='M2',status='unresolved',
                   output_path=chain['adjudication']['artifact']['path'],
                   output_sha256=chain['adjudication']['artifact']['sha256'],
                   input_sha256=chain['counter_review']['artifact']['sha256'])
        _, errors = p._validate_m2_external_inherited_chain(group,item_owners={self.fx.item['item_id']:self.fx.item},
            tables=self.fx.tables,source_metadata={r['source_id']:r for r in self.fx.source_rows},
            evidence_refs={(r['path'],r['sha256']) for r in group['evidence']},
            group_anchors={r['anchor']:r['sha256'] for r in group['local_anchors']},receipts={'by_id':{'old':row}})
        self.assertIn('receipt is failed', '\n'.join(errors))

    def test_negative_referencing_invalid_old_n1_is_not_exempt(self):
        self.fx.add_external()
        self.fx.group.update(mode='no-additional-external',required_claim_ids=[])
        row = self.fx.tables['dossiers'][0]
        self.fx.group['evidence'].append(self.fx.ref(self.fx.root/row['dossier_path']))
        row['status']='unresolved'
        self.fx.receipts[-1]['status']='unresolved'
        self.fx.sync()
        report=self.fx.validate()
        self.assertFalse(report['valid'],report['errors'])

    def test_unselected_legacy_claim_keeps_old_receipt_without_new_project_signature(self):
        self.fx.add_external()
        self.fx.group.update(mode='no-additional-external',required_claim_ids=[])
        self.fx.tables['dossiers'][0]['dossier_path']='data/missing-legacy.json'
        old = copy.deepcopy(self.fx.tables['chinese-origins'][0])
        self.fx.sync()
        report=self.fx.validate()
        self.assertTrue(report['valid'],report['errors'])
        self.assertEqual(self.fx.tables['chinese-origins'][0],old)
        self.assertIn(old['claim_id'],report['external_screening']['historical_claim_receipts_not_revalidated'])
        self.assertEqual(len(report['external_screening']['historical_m2_dossiers_not_adopted']),1)

    def test_superseded_name_history_does_not_join_inherited_membership(self):
        group, member = self.prepare_inherited(include_name=True)
        historical = dict(self.fx.tables['name-analysis'][0],name_analysis_id='NAME-000099',status='superseded',review_receipt_id='old-history')
        self.fx.tables['name-analysis'].append(historical)
        self.rehash(group,member)
        report=self.fx.validate()
        self.assertTrue(report['valid'],report['errors'])

    def test_tp_member_must_own_its_actual_anchor_even_in_shared_group(self):
        group, member = self.tp()
        other = dict(anchor='SU-000999-P0001',sha256='A'*64)
        member['local_anchors']=[other]
        group['local_anchors'].append(other)
        self.rehash(group,member)
        _,errors=p._validate_m2_external_inherited_chain(group,item_owners={self.fx.item['item_id']:self.fx.item},
            tables=self.fx.tables,source_metadata={r['source_id']:r for r in self.fx.source_rows},
            evidence_refs={(r['path'],r['sha256']) for r in group['evidence']},
            group_anchors={r['anchor']:r['sha256'] for r in group['local_anchors']},input_anchors={'TP-001':self.fx.anchor})
        self.assertIn("omits the TP input's current anchor",'\n'.join(errors))


class RealLockedChainTests(unittest.TestCase):
    """Read exact archived chains, never edit them or approve a formal projection."""
    LOCKS = {
        'five-local-gaps': (
            'FCC9E63C0794BDA09682F4EC2E8214714CE37C885178317B518BC25696413B53',
            '23E742B588E97755223A78E6AFA860FAAC738984A7E288490983B3024CCDF73B'),
        'tp-social-cosmos-attachment': (
            'CF822276211CED080671B6D216451417974DD18EF36BE519F49946CAB092C34C',
            '1064D0692B65FBCA3373D76D25CE1724DF4E403870BFEBA09B781C3F640403EF'),
    }

    def real_chain(self, name):
        refs, texts = [], []
        for suffix in ('producer', 'counter-review', 'adjudication'):
            path = REPOSITORY/f'data/nomenclature/discovery/r1-20261004-{name}.{suffix}.md'
            refs.append(dict(path=path.relative_to(REPOSITORY).as_posix(),sha256=p.sha256_bytes(path.read_bytes())))
            texts.append(path.read_text(encoding='utf-8'))
        self.assertEqual(tuple(r['sha256'] for r in refs[:2]), self.LOCKS[name])
        tasks = (['01a10323-a062-7ff0-8738-6b262906a341','01a1033a-17f6-7e72-88e6-12cf5813cd46']
                 if name == 'five-local-gaps' else ['01a10380-aff4-7761-b1e1-8b72c796a1d6','01a103a6-9aba-7d92-8b2e-e86fdb8d3927'])
        excerpt = ('已全文读两锁稿，采用 C 五项全部意见、准确替代表述和来源资格'
                   if name == 'five-local-gaps' else '主任务全文读P和C，采C第2节确切旧链、第3节来源资格、第4节完整30行意见及第5节实际读界。')
        chain = dict(schema_version=2,
            producer=dict(task_id=tasks[0],artifact=refs[0]),
            counter_review=dict(task_id=tasks[1],artifact=refs[1],locks_producer_sha256=refs[0]['sha256']),
            adjudication=dict(task_id='01a0b8cd-4168-7bb2-a7fd-afa33b150d85',artifact=refs[2],
                locks_counter_review_sha256=refs[1]['sha256'],disposition='adopted-with-limits',disposition_excerpt=excerpt),members=[])
        return chain, refs, texts

    def check_real(self, name, token, anchor, source_url, claim_text):
        chain, refs, texts = self.real_chain(name)
        tp = token.startswith('TP-')
        # Use actual current anchor text, not invented novel prose.
        if '#heading' in anchor:
            file, key, value = 'source-units.jsonl', 'source_unit_id', 'heading_critical'
        else:
            file, key, value = 'paragraphs.jsonl', 'paragraph_id', 'zh_critical'
        with (REPOSITORY/'build/manifests'/file).open(encoding='utf-8') as stream:
            record = next(json.loads(line) for line in stream if json.loads(line).get(key) == anchor.split('#')[0])
        # Manifest paragraph text uses text_critical; headings use heading_critical.
        text = record.get(value, record.get('text_critical'))
        self.assertIsInstance(text, str)
        lock = dict(anchor=anchor,sha256=p.sha256_text(text))
        rows = texts[1].splitlines(keepends=True)
        start = next(i for i, line in enumerate(rows) if
                     (line.startswith('| '+token+' |') if tp else line.startswith('### ') and token in line))
        end = start + 1 if tp else next((i for i in range(start+1,len(rows)) if rows[i].startswith('### ')),len(rows))
        scope = dict(artifact=refs[1],start_line=start+1,end_line=end,sha256=p.sha256_text(''.join(rows[start:end])))
        source = {key:'' for key in p.RESEARCH_SOURCE_HEADER}
        source.update(source_id='SRC-TEST-CULTURE',title='锁链来源测试投影',locator=source_url,
            tier='authoritative-reference',authority_level='institutional',language='zh',source_kind='dictionary',accessed_at='2026-10-04')
        if token == 'NOM-000698':
            with (REPOSITORY/'data/research/sources.tsv').open(encoding='utf-8-sig',newline='') as stream:
                source = next(row for row in csv.DictReader(stream,delimiter='\t') if row['source_id']=='SRC-MOE-REVISED')
        claim = dict(claim_type='established-sense',lineage='classical',claim_text=claim_text,
            source_id=source['source_id'],locator=source_url,evidence_excerpt_or_fact='见锁C完整成员行及来源表',accessed_at='2026-10-04',notes='仅技术消费夹具，不签正式表')
        tables = {'chinese-origins':[],'name-analysis':[]}
        owners = {}
        if not tp:
            with (REPOSITORY/'data/nomenclature/items.tsv').open(encoding='utf-8-sig',newline='') as stream:
                owners[token] = next(row for row in csv.DictReader(stream,delimiter='\t') if row['item_id']==token)
            row = {key:'' for key in p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins']}
            row.update(claim,claim_id='ZHOR-000001',item_id=token,status='supported')
            tables['chinese-origins'] = [row]
        group = dict(group_id='M2-SCREEN-REAL-TEST',mode='reuse',input_ids=[token if tp else 'item:'+token],
            item_ids=[] if tp else [token],required_claim_ids=[] if tp else ['ZHOR-000001'],evidence=refs,
            local_anchors=[lock],inherited_chain=chain,in_book_interpretation=claim_text,
            limits='本测试机械承接完整P/C/A；A差分优先，未独立批准新投影。',later_translation_guidance='原链限制全部继承。')
        member = dict(item_id='' if tp else token,input_ids=group['input_ids'],claim_ids=group['required_claim_ids'],
            source_ids=[source['source_id']],name_analysis_ids=[],external_claims=[claim] if tp else [],local_anchors=[lock],
            reviewed_scope=scope,adjudication_excerpt=chain['adjudication']['disposition_excerpt'],projection_sha256='')
        member['projection_sha256']=p.canonical_payload_sha256(p._m2_external_inherited_member_projection(group,member,tables=tables,source_metadata={source['source_id']:source}))
        chain['members']=[member]
        with mock.patch.object(p,'ROOT',REPOSITORY):
            result, errors=p._validate_m2_external_inherited_chain(group,item_owners=owners,tables=tables,
                source_metadata={source['source_id']:source},evidence_refs={(r['path'],r['sha256']) for r in refs},group_anchors={anchor:lock['sha256']})
        self.assertEqual(errors,[])
        self.assertEqual(len(result),1)

    def test_real_five_local_gaps_698_and_1109(self):
        for token,anchor,url,text in [
            ('NOM-000698','SU-000698-P0001','https://dict.revised.moe.edu.tw/dictView.jsp?ID=164562&la=1&powerMode=0','普通辞义仅为名称背景，不解释毒性、形态、来源或解毒机制。'),
            ('NOM-001109','SU-001340#heading','https://library.toread.bocach.gov.tw/webpac_rwd/content.cfm?mid=198287','只能记为现代武侠题名的可能回声，不能记直接借用、确定互文或相似情节。')]:
            with self.subTest(token=token): self.check_real('five-local-gaps',token,anchor,url,text)

    def test_real_tp_social_cosmos_tp104_without_nom(self):
        self.check_real('tp-social-cosmos-attachment','TP-104','SU-000566-P0034',
            'https://zh.wikisource.org/zh-hans/周禮正義/23',
            '六鼓是器类，不是六次击打。')


if __name__ == '__main__': unittest.main()
