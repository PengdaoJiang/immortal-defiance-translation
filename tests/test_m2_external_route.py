"""Synthetic contracts only: no fixture is a literary acceptance or real identity."""
import copy
import csv
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest import mock

from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as successor


TEST_AREA = Path(__file__).resolve().parents[1] / 'build/test-m2-external-route'
TEST_AREA.mkdir(parents=True, exist_ok=True)
TASKS = ['11111111-1111-1111-1111-111111111111', '22222222-2222-2222-2222-222222222222', '33333333-3333-3333-3333-333333333333']


class ExternalFixture:
    def __init__(self, root):
        self.root = root
        self.nom = root / 'data/nomenclature'
        self.nom.mkdir(parents=True)
        self.sources = root / 'data/research/sources.tsv'
        self.sources.parent.mkdir(parents=True)
        self.registry = root / 'data/governance/task-receipts.tsv'
        self.registry.parent.mkdir(parents=True)
        self.snapshot = root / 'data/editorial/m2-chinese-nomenclature-snapshot.json'
        self.snapshot.parent.mkdir(parents=True)
        self.terms = root / 'data/termbase'
        self.terms.mkdir()
        for name, header in p.TERMBASE_TABLE_SCHEMAS.items():
            self.tsv(self.terms / (name + '.tsv'), header, [])
        self.tsv(root / 'data/editorial/issues.tsv', ['issue_id'], [])
        self.tsv(root / 'data/editorial/issue-scopes.tsv', p.ISSUE_SCOPE_HEADER, [])
        text = '王林修真，记得大道无情，却未能斩断凡尘。'
        digest = p.sha256_text(text)
        self.anchor = 'SU-000001-P0001'
        paragraph = p.Paragraph(self.anchor, 'SU-000001', 1, 2, text, text, digest, digest, [])
        volume = p.Volume('V01', 1, 1, '初始', '第一卷 初始', '第一卷 初始', 1, 0, 1)
        unit = p.SourceUnit('SU-000001', 1, 'V01', 1, '初始', 1, 1, 1, 'single', '修真', '第一章 修真', '第一章 修真', 2, 3, 1, len(text), digest, digest, [])
        self.corpus = p.Corpus([volume], [unit], [paragraph], [], {})
        self.critical = p.sha256_text('synthetic critical text')
        self.anchors = {self.anchor: text, 'V01#heading': volume.heading_critical, 'SU-000001#heading': unit.heading_critical}
        self.item = {field: '' for field in p.NOMENCLATURE_TABLE_SCHEMAS['items']}
        self.item.update(item_id='NOM-000001', zh_form='修真', kind='cultural-concept', first_source_unit='SU-000001', context_anchor=self.anchor,
            depth='A', cultural_density='high', recurrence_scope='whole-book', mistranslation_risk='high', source_status='clean', research_status='inventoried', notes='仅为合成夹具，不主张实际文学验收。')
        self.tables = {name: [] for name in p.NOMENCLATURE_TABLE_SCHEMAS}
        self.tables['items'] = [self.item]
        self.receipts = []
        self.tsv(self.registry, p.TASK_RECEIPT_HEADER, [])
        self.locks = []
        for name in ('formal', 'repair'):
            path = root / ('frozen-' + name + '.tsv')
            self.tsv(path, p.NOMENCLATURE_TABLE_SCHEMAS['items'], [self.item])
            self.locks.append(self.ref(path))
        tp = root / 'tp.json'
        self.write(tp, {'entries': [{'id': 'TP-001', 'body': '角色口述，不升为全书教义。', 'first_anchor': self.anchor}]})
        self.locks.append(self.ref(tp))
        for name in ('tp-materials.md', 'tp-outcome.md'):
            path = root / name
            path.write_text('合成TP完成依据与限制。', encoding='utf-8')
            self.locks.append(self.ref(path))
        self.group = dict(group_id='M2-SCREEN-001', input_ids=['item:NOM-000001', 'TP-001'],
            mode='no-additional-external', item_ids=['NOM-000001'], required_claim_ids=[],
            rationale='本夹具仅验证有据、有限的不另查结论，不宣称穷尽书外研究。', in_book_interpretation='仅证明当地人物口述及语义张力。',
            limits='不外推全书教义，也不主张作者直接借用。', evidence=[self.locks[2]],
            local_anchors=[{'anchor': self.anchor, 'sha256': digest}], destination=None, later_translation_guidance='保存人物声音与当地披露顺序。')
        self.screening = dict(schema_version=2, source_critical_sha256=self.critical, input_locks=self.locks,
            tp_source_migration=None, prior_snapshot=None, dispositions=[self.group], notes='仅阶段证据，无队列、调度或逐TP批准链。')
        self.manifest = dict(schema_version=2, acceptance_profile=p.M2_EXTERNAL_PROFILE, screening_evidence={},
            source_layer='zh-critical', source_critical_sha256=self.critical, inventory_frozen=True,
            chinese_research_complete=True, english_naming_complete=False, external_novel_translations='excluded', notes='合成夹具')
        self.sync()

    def tsv(self, path, header, rows):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(p._tsv_rows_text(header, rows), encoding='utf-8', newline='')

    def write(self, path, doc):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    def ref(self, path):
        return {'path': path.relative_to(self.root).as_posix(), 'sha256': p.sha256_bytes(path.read_bytes())}

    def sync(self):
        path = self.nom / 'input-dispositions.json'
        self.write(path, self.screening)
        self.manifest['screening_evidence'] = self.ref(path)
        self.write(self.nom / 'manifest.json', self.manifest)
        for name, header in p.NOMENCLATURE_TABLE_SCHEMAS.items():
            self.tsv(self.nom / (name + '.tsv'), header, self.tables[name])
        self.tsv(self.sources, p.RESEARCH_SOURCE_HEADER, getattr(self, 'source_rows', []))
        self.tsv(self.registry, p.TASK_RECEIPT_HEADER, self.receipts)
        # Deliberately incomplete old N0, never claimed accepted by the v2 fixture.
        self.tsv(self.nom / 'n0-inventory-coverage.tsv', p.N0_INVENTORY_HEADER, [])

    def chain(self, scope, documents, subject, serial=1, tasks=None, stage='M2', input_sha=None):
        tasks = tasks or TASKS
        rows = []
        for index, (role, doc) in enumerate(zip(['producer','counter-reviewer','adjudicator'], documents, strict=True)):
            rid = f'RCP-20261003-{serial + index:04d}'
            if 'task_id' in doc:
                doc['task_id'] = tasks[index]
            if role == 'producer':
                doc['subject_sha256'] = subject
            else:
                key = 'producer_output_sha256' if index == 1 else 'review_output_sha256'
                doc[key] = rows[-1]['output_sha256']
            path = self.root / f'data/governance/dossiers/{scope}-{serial}-{role}.json'
            self.write(path, doc)
            rows.append(dict(receipt_id=rid, task_id=tasks[index], role=role, stage=stage, scope_id=scope,
                input_sha256=(input_sha or subject) if index==0 else rows[-1]['output_sha256'],
                output_path=path.relative_to(self.root).as_posix(), output_sha256=p.sha256_bytes(path.read_bytes()),
                review_of_receipt_id='' if index==0 else rows[-1]['receipt_id'],
                context_policy='full-context' if index!=1 else 'isolated-context',
                status='accepted' if index==2 else 'completed', created_at=f'2026-10-03T10:00:0{index}Z', notes='SYNTHETIC FIXTURE ONLY; not real task attribution.'))
        self.receipts.extend(rows)
        self.tsv(self.registry, p.TASK_RECEIPT_HEADER, self.receipts)
        return rows

    def validate(self):
        return p.validate_nomenclature(self.corpus, self.critical, nomenclature_dir=self.nom,
            research_sources_path=self.sources, receipt_path=self.registry, termbase_dir=self.terms,
            required_seed_forms=set(), m2_snapshot_path=self.snapshot)

    def project(self, report=None, tasks=None):
        report = report or self.validate()
        doc = p.m2_nomenclature_snapshot_document(report, self.critical)
        subject = p.governed_subject_sha256(doc)
        common = dict(schema_version=2, stage='M2', scope_id='PROJECT', task_id='')
        records = [{'group_id': g['group_id'], 'record_sha256': p.canonical_payload_sha256(g), 'disposition': 'pass', 'reasoning': '逐组核对了锁定处置、输入全集、书外依据需要与当地限制；合成夹具。'} for g in report['external_screening']['groups']]
        docs = [dict(common, subject_sha256=subject, screening_sha256=report['external_screening']['screening_sha256'], conclusion='完整处置但不重新接受TP；合成夹具。'),
            dict(common, producer_output_sha256='', group_reviews=records),
            dict(common, review_output_sha256='', group_adjudications=[dict(row, disposition='accepted') for row in records])]
        rows = self.chain('PROJECT', docs, subject, serial=10, tasks=tasks)
        doc.update(producer_receipt_id=rows[0]['receipt_id'], review_receipt_id=rows[1]['receipt_id'], adjudication_receipt_id=rows[2]['receipt_id'],
            dossier_path=rows[0]['output_path'], captured_at='2026-10-03T11:00:00Z')
        self.write(self.snapshot, doc)
        return doc

    def add_external(self, mode='reuse', bounded=False):
        self.group.update(mode=mode, required_claim_ids=['ZHOR-000001'])
        self.item['research_status']='zh-reviewed'
        source = {field: '' for field in p.RESEARCH_SOURCE_HEADER}
        source.update(source_id='SRC-TEST-CULTURE', tier='authoritative-reference', language='zh', source_kind='dictionary', authority_level='institutional',
            title='合成中文词典', publisher_or_owner='合成机构', locator='https://example.test/chinese', accessed_at='2026-10-03', allowed_use='中文文化背景核查', notes='SYNTHETIC')
        self.source_rows = [source]
        claim = {field: '' for field in p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins']}
        claim.update(claim_id='ZHOR-000001', item_id=self.item['item_id'], claim_type='established-sense', lineage='daoist-religious', claim_text='合成文化义与本书改写有别。',
            source_id=source['source_id'], locator='条目页', evidence_excerpt_or_fact='合成背景依据。', accessed_at='2026-10-03', evidence_receipt_id='RCP-20261003-0001', status='supported')
        self.tables['chinese-origins']=[] if bounded else [claim]
        if bounded:
            self.group['required_claim_ids']=[]
        dossier={field:'' for field in p.NOMENCLATURE_TABLE_SCHEMAS['dossiers']}
        dossier.update(dossier_id='DOS-000001', item_id=self.item['item_id'], stage='M2', research_batch_id='M2-N1-TEST', dossier_path='data/governance/dossiers/M2-N1-TEST-1-producer.json',
            producer_receipt_id='RCP-20261003-0001', review_receipt_id='RCP-20261003-0002', adjudication_receipt_id='RCP-20261003-0003', status='accepted')
        self.tables['dossiers']=[dossier]
        owners={self.item['item_id']:self.item}
        item_hash=p.nomenclature_item_subject_sha256(self.item['item_id'],'M2',item_owners=owners,tables=self.tables)
        subject=p.m2_n1_batch_subject_sha256([self.item['item_id']],item_owners=owners,tables=self.tables)
        input_sha=p.m2_n1_batch_input_manifest_sha256('M2-N1-TEST',[self.item['item_id']],item_owners=owners,tables=self.tables)
        producer=dict(schema_version=1,dossier_type='m2-n1-research-batch',stage='M2',batch_id='M2-N1-TEST',input_manifest_sha256=input_sha,subject_sha256=subject,
            item_records=[dict(item_id=self.item['item_id'],item_subject_sha256=item_hash,morphology='合成形态论证',novel_sense='合成书内义及限制',search_scope='合成外源检索范围',
                upstream_or_no_source=dict(disposition='no-upstream-after-search' if bounded else 'supported-upstream',rationale='合成有界检索及有限结案，不声称穷尽外证'),counterexamples='合成排除同形误义',uncertainty_confidence='合成有限结论',alignment_issue_ids=[])])
        review=dict(schema_version=1,dossier_type='m2-n1-research-counter-review',stage='M2',batch_id='M2-N1-TEST',producer_receipt_id='RCP-20261003-0001',producer_output_sha256='',subject_sha256=subject,
            item_reviews=[dict(item_id=self.item['item_id'],item_subject_sha256=item_hash,recommendation='accepted',rationale='独立核读全部合成对象与必要外证。')])
        adjudication=dict(schema_version=1,dossier_type='m2-n1-research-adjudication',stage='M2',batch_id='M2-N1-TEST',producer_receipt_id='RCP-20261003-0001',review_receipt_id='RCP-20261003-0002',review_output_sha256='',subject_sha256=subject,disposition='accepted',
            item_adjudications=[dict(item_id=self.item['item_id'],item_subject_sha256=item_hash,disposition='accepted',rationale='核读生产反审链后接受合成有限结论。',remaining_uncertainty='仍不主张直接借用。')])
        self.chain('M2-N1-TEST',[producer,review,adjudication],subject,input_sha=input_sha)
        self.sync()


class ExternalRouteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=TEST_AREA)
        self.addCleanup(self.temp.cleanup)
        self.fx = ExternalFixture(Path(self.temp.name))
        self.stack=ExitStack()
        self.addCleanup(self.stack.close)
        values=dict(ROOT=self.fx.root,NOMENCLATURE_DIR=self.fx.nom,NOMENCLATURE_MANIFEST_PATH=self.fx.nom/'manifest.json',
            M2_EXTERNAL_INPUT_LOCKS=tuple(self.fx.locks),M2_EXTERNAL_TP_COUNT=1,M2_EXTERNAL_TP_CRITICAL=self.fx.critical,
            TASK_RECEIPTS_PATH=self.fx.registry,M2_NOMENCLATURE_SNAPSHOT_PATH=self.fx.snapshot,RESEARCH_SOURCES_PATH=self.fx.sources,TERMBASE_DIR=self.fx.terms,
            ISSUE_SCOPES_PATH=self.fx.root/'data/editorial/issue-scopes.tsv')
        for key,value in values.items():
            self.stack.enter_context(mock.patch.object(p,key,value))
        self.stack.enter_context(mock.patch.object(p._pipeline_governance,'ROOT',self.fx.root))

    def assertBlocked(self, fragment=None):
        report=self.fx.validate()
        self.assertFalse(report['chinese_research_complete'])
        self.assertFalse(report['valid'])
        if fragment:
            self.assertIn(fragment,'\n'.join(report['errors']))
        return report

    def test_positive_no_additional_external_uses_project_chain_with_old_n0_incomplete(self):
        report=self.fx.validate()
        self.assertTrue(report['valid'], report['errors'])
        self.assertTrue(report['chinese_research_complete'])
        self.assertFalse(report['inventory_coverage']['complete'])
        self.assertEqual(report['accepted_m2_dossiers'],0)
        p.write_json(self.fx.root/'report.json',report)
        self.assertEqual(json.loads((self.fx.root/'report.json').read_text())['external_screening']['input_total'],2)
        self.assertIn('历史 N0',p.nomenclature_markdown(report))
        self.fx.project(report)
        snapshot=p.validate_m2_nomenclature_snapshot(report,self.fx.critical,snapshot_path=self.fx.snapshot,receipt_path=self.fx.registry)
        self.assertTrue(snapshot['complete'],snapshot['errors'])

    def test_positive_reuse_and_new_research_require_real_package_links(self):
        for mode in ('reuse','new-research'):
            with self.subTest(mode=mode):
                if self.fx.receipts:
                    self.fx.receipts=[]
                self.fx.add_external(mode)
                report=self.fx.validate()
                self.assertTrue(report['valid'],report['errors'])
                self.assertTrue(report['chinese_research_complete'])
                self.assertEqual(report['accepted_m2_dossiers'],1)
                self.fx.project(report)
                snapshot=p.validate_m2_nomenclature_snapshot(report,self.fx.critical,snapshot_path=self.fx.snapshot,receipt_path=self.fx.registry)
                self.assertTrue(snapshot['complete'],snapshot['errors'])

    def test_missing_duplicate_and_unknown_inputs_are_rejected(self):
        original=copy.deepcopy(self.fx.group['input_ids'])
        for ids in (original[:-1], original+original[:1], original+['TP-999']):
            with self.subTest(ids=ids):
                self.fx.group['input_ids']=ids
                self.fx.sync()
                self.assertBlocked()

    def test_locked_universe_cannot_be_redefined(self):
        self.fx.screening['input_locks']=self.fx.locks[:-1]
        self.fx.sync()
        self.assertBlocked('cannot redefine')

    def test_actual_addition_cannot_be_omitted(self):
        item=copy.deepcopy(self.fx.item)
        item['item_id']='NOM-000002'
        self.fx.tables['items'].append(item)
        self.fx.sync()
        self.assertBlocked('missing inputs')

    def test_known_required_cultural_source_missing_cannot_complete(self):
        self.fx.group.update(mode='new-research',required_claim_ids=['ZHOR-999999'])
        self.fx.sync()
        self.assertBlocked('required external claim')

    def test_required_package_without_acceptance_is_rejected(self):
        self.fx.add_external()
        self.fx.receipts[-1]['status']='unresolved'
        self.fx.sync()
        self.assertBlocked()

    def test_no_extra_needs_locked_evidence_not_fixed_prose_slots(self):
        self.fx.group['evidence']=[]
        self.fx.sync()
        self.assertBlocked('unsupported rejection')
        self.fx.group['evidence']=[self.fx.locks[2]]
        self.fx.group['rationale']=''
        self.fx.sync()
        for key in ('in_book_interpretation','limits','later_translation_guidance'):
            self.fx.group.pop(key)
        self.fx.sync()
        report=self.fx.validate()
        self.assertTrue(report['valid'],report['errors'])

    def test_bounded_research_requires_accepted_negative_conclusion(self):
        self.fx.add_external('new-research',bounded=True)
        report=self.fx.validate()
        self.assertTrue(report['chinese_research_complete'],report['errors'])
        self.assertEqual(report['external_screening']['external_satisfied_inputs'],2)
        self.fx.receipts[-1]['status']='unresolved'
        self.fx.sync()
        self.assertBlocked()

    def test_empty_external_claims_without_researched_chain_are_rejected(self):
        self.fx.group['mode']='new-research'
        self.fx.sync()
        self.assertBlocked('independent N1')

    def test_actual_tp_source_hash_migration_and_serializable_failures(self):
        actual='AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46'
        with mock.patch.object(p,'M2_EXTERNAL_TP_CRITICAL',actual):
            self.fx.screening['tp_source_migration']={'from_critical_sha256':actual,'to_critical_sha256':self.fx.critical,'evidence':[self.fx.locks[2]]}
            self.fx.sync()
            report=self.fx.validate()
            self.assertTrue(report['valid'],report['errors'])
            p.write_json(self.fx.root/'valid-report.json',report)
            self.fx.screening['tp_source_migration']['from_critical_sha256']='852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835'
            self.fx.sync()
            failed=self.assertBlocked('migration identity')
            p.write_json(self.fx.root/'failed-report.json',failed)

    def test_same_person_project_or_n1_chain_is_rejected(self):
        report=self.fx.validate()
        self.fx.project(report,tasks=[TASKS[0]]*3)
        snapshot=p.validate_m2_nomenclature_snapshot(report,self.fx.critical,snapshot_path=self.fx.snapshot,receipt_path=self.fx.registry)
        self.assertFalse(snapshot['complete'])
        self.assertIn('distinct','\n'.join(snapshot['errors']))
        self.fx.receipts=[]
        self.fx.add_external()
        self.fx.receipts[1]['task_id']=self.fx.receipts[0]['task_id']
        self.fx.sync()
        self.assertBlocked()

    def test_tp_and_current_source_text_drift_are_rejected(self):
        (self.fx.root/'tp.json').write_text('{"entries": []}',encoding='utf-8')
        self.assertBlocked('drifted')
        self.fx.write(self.fx.root/'tp.json',{'entries':[{'id':'TP-001','body':'角色口述，不升为全书教义。','first_anchor':self.fx.anchor}]})
        self.fx.corpus.paragraphs[0].zh_critical += '修订'
        self.assertBlocked('anchor')

    def test_external_source_metadata_drift_invalidates_projection(self):
        self.fx.add_external()
        report=self.fx.validate()
        self.fx.project(report)
        self.fx.source_rows[0]['locator']='https://example.test/changed'
        self.fx.sync()
        changed=self.fx.validate()
        snapshot=p.validate_m2_nomenclature_snapshot(changed,self.fx.critical,snapshot_path=self.fx.snapshot,receipt_path=self.fx.registry)
        self.assertFalse(snapshot['complete'])
        self.assertIn('drifted','\n'.join(snapshot['errors']))

    def test_english_and_platform_sources_and_candidate_structure_are_rejected(self):
        self.fx.add_external()
        self.fx.source_rows[0]['language']='en'
        self.fx.sync()
        self.assertBlocked('English-language')
        self.fx.source_rows[0]['language']='zh'
        self.fx.source_rows[0]['locator']='https://www.qidian.com/book/1'
        self.fx.sync()
        self.assertBlocked('excluded novel')
        self.fx.group['english_candidate']='forbidden'
        self.fx.sync()
        self.assertBlocked('keys mismatch')

    def test_project_coverage_structure_cannot_be_forged(self):
        report=self.fx.validate()
        doc=self.fx.project(report)
        review_row=self.fx.receipts[-2]
        path=self.fx.root/review_row['output_path']
        review=json.loads(path.read_text(encoding='utf-8'))
        review['group_reviews']=[]
        self.fx.write(path,review)
        review_row['output_sha256']=p.sha256_bytes(path.read_bytes())
        self.fx.receipts[-1]['input_sha256']=review_row['output_sha256']
        adjud_path=self.fx.root/self.fx.receipts[-1]['output_path']
        adjud=json.loads(adjud_path.read_text(encoding='utf-8'))
        adjud['review_output_sha256']=review_row['output_sha256']
        self.fx.write(adjud_path,adjud)
        self.fx.receipts[-1]['output_sha256']=p.sha256_bytes(adjud_path.read_bytes())
        self.fx.tsv(self.fx.registry,p.TASK_RECEIPT_HEADER,self.fx.receipts)
        snapshot=p.validate_m2_nomenclature_snapshot(report,self.fx.critical,snapshot_path=self.fx.snapshot,receipt_path=self.fx.registry)
        self.assertFalse(snapshot['complete'])
        self.assertIn('coverage','\n'.join(snapshot['errors']))

    def test_old_n0_and_old_snapshot_cannot_impersonate_v2_completion(self):
        report=self.fx.validate()
        doc=self.fx.project(report)
        doc['schema_version']=1
        self.fx.write(self.fx.snapshot,doc)
        snap=p.validate_m2_nomenclature_snapshot(report,self.fx.critical,snapshot_path=self.fx.snapshot,receipt_path=self.fx.registry)
        self.assertFalse(snap['complete'])
        self.fx.manifest['screening_evidence']['sha256']='0'*64
        self.fx.write(self.fx.nom/'manifest.json',self.fx.manifest)
        self.assertBlocked()

    def test_old_v1_remains_fail_closed_even_with_v2_dispositions_present(self):
        self.fx.manifest.pop('acceptance_profile')
        self.fx.manifest.pop('screening_evidence')
        self.fx.manifest['schema_version']=1
        self.fx.sync()
        self.fx.manifest.pop('screening_evidence')
        self.fx.write(self.fx.nom/'manifest.json',self.fx.manifest)
        report=self.assertBlocked()
        self.assertIn('N0','\n'.join(report['errors']))

    def test_v1_report_matches_locked_pipeline_except_reviewed_legacy_retirement(self):
        path=Path('./build/cli-construction/root-m2-route-adoption-20261004-a/before/scripts/novel_pipeline.py')
        self.assertEqual(p.sha256_bytes(path.read_bytes()),'E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3')
        spec=importlib.util.spec_from_file_location('locked_pipeline_v1_fixture',path)
        old=importlib.util.module_from_spec(spec)
        sys.modules[spec.name]=old
        spec.loader.exec_module(old)
        self.addCleanup(lambda:sys.modules.pop(spec.name,None))
        self.fx.manifest.pop('acceptance_profile')
        self.fx.manifest['schema_version']=1
        self.fx.manifest.pop('screening_evidence')
        self.fx.write(self.fx.nom/'manifest.json',self.fx.manifest)
        # G retired exactly these two recall tables on both routes. Keep the
        # old v1 logic and every other report field under exact comparison.
        five_tables = {key: value for key, value in old.TERMBASE_TABLE_SCHEMAS.items()
                       if key not in {'candidates', 'candidate-links'}}
        self.assertEqual(set(five_tables), {'entities', 'terms', 'aliases', 'relations', 'term-variants'})
        old_promotion = old.m3_item_promotion_projection
        def five_table_projection(*args, **kwargs):
            result = old_promotion(*args, **kwargs)
            for key in ('candidate_rows', 'candidate_link_rows'):
                self.assertEqual(result.pop(key), [])
            return result
        with mock.patch.object(old,'ROOT',self.fx.root),mock.patch.object(old,'ISSUE_SCOPES_PATH',self.fx.root/'data/editorial/issue-scopes.tsv'),mock.patch.object(old,'TERMBASE_TABLE_SCHEMAS',five_tables),mock.patch.object(old,'m3_item_promotion_projection',side_effect=five_table_projection):
            expected=old.validate_nomenclature(self.fx.corpus,self.fx.critical,nomenclature_dir=self.fx.nom,
                research_sources_path=self.fx.sources,receipt_path=self.fx.registry,termbase_dir=self.fx.terms,
                required_seed_forms=set(),m2_snapshot_path=self.fx.snapshot)
        actual=self.fx.validate()
        self.assertEqual(actual,expected)

    def test_historical_exit_has_real_destination_and_cannot_exit_active_input(self):
        self.fx.item['research_status']='deprecated'
        self.fx.tables['items']=[self.fx.item]
        self.fx.group.update(mode='historical-exit',item_ids=[],destination='retained-history')
        self.fx.sync()
        screening=p.validate_m2_external_screening(self.fx.manifest,self.fx.critical,
            item_owners={'NOM-000001':self.fx.item},tables=self.fx.tables,context_anchors=self.fx.anchors)
        self.assertTrue(screening['complete'],screening['errors'])
        self.fx.group['destination']='unknown-history'
        self.fx.sync()
        self.assertBlocked('real destination')
        self.fx.group['destination']='retained-history'
        self.fx.item['research_status']='inventoried'
        self.fx.sync()
        self.assertBlocked('cannot silently exit')

    def test_new_english_candidate_table_before_acceptance_is_rejected(self):
        row={field:'' for field in p.NOMENCLATURE_TABLE_SCHEMAS['rendering-candidates']}
        row.update(rendering_id='REND-000001',item_id='NOM-000001',english_form='invented English',strategy='semantic',status='proposed')
        self.fx.tables['rendering-candidates']=[row]
        self.fx.sync()
        self.assertBlocked('forbids new English')

    def test_assembler_and_receipt_preflight_use_new_version(self):
        self.fx.manifest.update(inventory_frozen=False,chinese_research_complete=False)
        self.fx.sync()
        assembled=p.assemble_m2_n1_ledgers(self.fx.corpus,self.fx.critical,nomenclature_dir=self.fx.nom,
            research_sources_path=self.fx.sources,receipt_path=self.fx.registry)
        self.assertTrue(assembled['chinese_research_complete'],assembled['errors'])
        self.fx.project(assembled)
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=(None,None,None,None,self.fx.corpus,self.fx.critical)):
            p._preflight_m2_accepted_batch_bundle(self.fx.registry)
            p._preflight_m2_project_receipts(self.fx.registry)
        self.fx.group['evidence']=[]
        self.fx.sync()
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=(None,None,None,None,self.fx.corpus,self.fx.critical)):
            with self.assertRaises(p.PipelineError):
                p._preflight_m2_project_receipts(self.fx.registry)
        with self.assertRaises(p.PipelineError):
            p.assemble_m2_n1_ledgers(self.fx.corpus,self.fx.critical,nomenclature_dir=self.fx.nom,research_sources_path=self.fx.sources,receipt_path=self.fx.registry)

    def test_m3_rejects_captured_but_unaccepted_projection(self):
        self.fx.project()
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=(None,None,None,None,self.fx.corpus,self.fx.critical)):
            with self.assertRaises(p.PipelineError):
                p.m3_n2n4_batch_input_manifest_sha256('M3-N2N4-TEST',['NOM-000001'],item_owners={'NOM-000001':self.fx.item},tables=self.fx.tables,m2_snapshot_path=self.fx.snapshot)

    def test_chinese_projection_survives_later_english_completion_flag(self):
        before=self.fx.validate()
        self.fx.manifest['english_naming_complete']=True
        self.fx.sync()
        after=p.validate_nomenclature(self.fx.corpus,self.fx.critical,nomenclature_dir=self.fx.nom,
            research_sources_path=self.fx.sources,receipt_path=self.fx.registry,termbase_dir=self.fx.terms,
            required_seed_forms=set(),m2_snapshot_path=self.fx.snapshot,_chinese_only=True)
        self.assertTrue(after['valid'],after['errors'])
        self.assertEqual(before['chinese_projection_sha256'],after['chinese_projection_sha256'])

    def test_stale_snapshot_replacement_requires_exact_archive_and_reopened_decision(self):
        old=dict(schema_version=1,status='stale',source_critical_sha256=self.fx.critical,
            chinese_projection_sha256='A'*64,scope_count=2093,item_count=1,
            producer_receipt_id=None,review_receipt_id=None,adjudication_receipt_id=None,
            dossier_path=None,captured_at=None,notes='合成旧M2历史，不声称旧链通过。')
        self.fx.write(self.fx.snapshot,old)
        old_raw=self.fx.snapshot.read_bytes()
        digest=p.sha256_bytes(old_raw)
        archive=self.fx.root/f'data/editorial/history/m2-chinese-nomenclature-snapshot-{digest}.json'
        archive.parent.mkdir(parents=True)
        archive.write_bytes(old_raw)
        self.fx.screening['prior_snapshot']=self.fx.ref(archive)
        self.fx.sync()
        report=self.fx.validate()
        self.fx.project(report)
        self.fx.snapshot.write_bytes(old_raw)
        self.fx.write(self.fx.root/'gate.json',{})
        with mock.patch.object(p,'GATE_PATH',self.fx.root/'gate.json'),mock.patch.object(p,'validate_editorial_decisions',return_value={'chinese_nomenclature_research_completed':True}):
            with self.assertRaisesRegex(p.PipelineError,'reopened'):
                p.capture_m2_nomenclature_snapshot(report,self.fx.critical,output_path=self.fx.snapshot,receipt_path=self.fx.registry,captured_at='2026-10-03T11:00:00Z')
        with mock.patch.object(p,'GATE_PATH',self.fx.root/'gate.json'),mock.patch.object(p,'validate_editorial_decisions',return_value={'chinese_nomenclature_research_completed':False}):
            complete=p.capture_m2_nomenclature_snapshot(report,self.fx.critical,output_path=self.fx.snapshot,receipt_path=self.fx.registry,captured_at='2026-10-03T11:00:00Z')
            self.assertTrue(complete['complete'],complete['errors'])
            self.assertEqual(archive.read_bytes(),old_raw)
            self.assertEqual(json.loads(self.fx.snapshot.read_text())['schema_version'],2)

    def test_tp_migration_requires_argued_changed_source_evidence(self):
        with mock.patch.object(p,'M2_EXTERNAL_TP_CRITICAL','B'*64):
            self.assertBlocked('migration')
            self.fx.screening['tp_source_migration']={'from_critical_sha256':'B'*64,'to_critical_sha256':self.fx.critical,
                'rationale':'合成具体迁移：旧研究快照与当前定本对应，变化只影响列明锚点，不代替文学审理。','evidence':[self.fx.locks[4]]}
            self.fx.sync()
            report=self.fx.validate()
            self.assertTrue(report['valid'],report['errors'])

    def test_used_evidence_file_drift_is_rejected(self):
        evidence=self.fx.root/'external-evidence.md'
        evidence.write_text('合成锁定证据。',encoding='utf-8')
        self.fx.group['evidence'].append(self.fx.ref(evidence))
        self.fx.sync()
        self.assertTrue(self.fx.validate()['valid'])
        evidence.write_text('证据内容实变。',encoding='utf-8')
        self.assertBlocked('drifted')

    def test_versioned_repair_transaction_preserves_m1_and_atomic_acceptance(self):
        source={field:'' for field in p.RESEARCH_SOURCE_HEADER}
        source.update(source_id='SRC-LOCAL-TEST',tier='project-authority',language='zh',source_kind='local-corpus',authority_level='project-only',title='合成底本',publisher_or_owner='合成夹具',locator='local.txt',accessed_at='2026-10-03',allowed_use='合成内部用途')
        self.fx.source_rows=[source]
        self.fx.sync()
        old=dict(schema_version=1,status='stale',source_critical_sha256=self.fx.critical,chinese_projection_sha256='A'*64,
            scope_count=2093,item_count=1,producer_receipt_id=None,review_receipt_id=None,adjudication_receipt_id=None,dossier_path=None,captured_at=None,notes='仅合成旧状态。')
        self.fx.write(self.fx.snapshot,old)
        old_raw=self.fx.snapshot.read_bytes()
        prior_path=self.fx.root/f'data/editorial/history/m2-chinese-nomenclature-snapshot-{p.sha256_bytes(old_raw)}.json'
        prior_path.parent.mkdir(parents=True)
        prior_path.write_bytes(old_raw)
        self.fx.screening['prior_snapshot']=self.fx.ref(prior_path)
        self.fx.sync()
        report=self.fx.validate()
        self.assertTrue(report['valid'],report['errors'])
        self.fx.project(report)
        self.fx.snapshot.write_bytes(old_raw)
        m1=self.fx.chain('M1-TEST',[{'subject_sha256':'F'*64,'reasoning':'合成M1已接受输入。'}, {'producer_output_sha256':'','reasoning':'合成M1反审。'}, {'review_output_sha256':'','disposition':'accepted','reasoning':'合成M1裁定。'}],'F'*64,serial=50,stage='M1')
        proposed=self.fx.root/'candidate-transaction'
        shutil.copytree(self.fx.nom,proposed/'nomenclature')
        (proposed/'research').mkdir()
        shutil.copyfile(self.fx.sources,proposed/'research/sources.tsv')
        shutil.copyfile(self.fx.registry,proposed/'task-receipts.tsv')
        # The new PROJECT rows are only in the candidate registry until commit.
        self.fx.tsv(self.fx.registry,p.TASK_RECEIPT_HEADER,m1)
        gate_path=self.fx.root/'gate.json'
        decisions=dict(local_source_structure_policy_accepted=True,target_language_confirmed=True,intended_use_confirmed=True,
            full_text_alignment_completed=True,chinese_nomenclature_research_completed=False,english_naming_system_approved=False)
        self.fx.write(gate_path,{'editorial_decisions':decisions,'artifact_locks':{'chinese_nomenclature_research_completed':[]}})
        before_registry=self.fx.registry.read_bytes()
        def decision_view(gate):
            return gate['editorial_decisions']
        def lock_view(gate,decisions):
            return {'verified':{key:True for key in decisions}}
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=(None,None,None,None,self.fx.corpus,self.fx.critical)), \
             mock.patch.object(p,'GATE_PATH',gate_path), \
             mock.patch.object(p,'N0_INVENTORY_COVERAGE_PATH',self.fx.nom/'n0-inventory-coverage.tsv'), \
             mock.patch.object(p,'validate_chinese_alignment',return_value={'valid':True,'complete_for_translation':True}), \
             mock.patch.object(successor,'m0_external_route_compatibility',return_value={'valid':True}), \
             mock.patch.object(p,'validate_editorial_decisions',side_effect=decision_view), \
             mock.patch.object(p,'validate_gate_artifact_locks',side_effect=lock_view):
            dry=p.assemble_m2_repair(proposed,dry_run=True,captured_at='2026-10-03T11:00:00Z')
            self.assertTrue(dry['snapshot_complete'])
            self.assertFalse(dry['formal_acceptance'])
            self.assertEqual(self.fx.snapshot.read_bytes(),old_raw)
            self.assertEqual(self.fx.registry.read_bytes(),before_registry)
            rows=p._read_exact_tsv_rows(proposed/'task-receipts.tsv',p.TASK_RECEIPT_HEADER,label='fixture')
            target=next(row for row in rows if row['stage']=='M1')
            target['status']='stale'
            self.fx.tsv(proposed/'task-receipts.tsv',p.TASK_RECEIPT_HEADER,rows)
            with self.assertRaisesRegex(p.PipelineError,'M0/M1'):
                p.assemble_m2_repair(proposed,dry_run=True)
            target['status']='completed'
            self.fx.tsv(proposed/'task-receipts.tsv',p.TASK_RECEIPT_HEADER,rows)
            complete=p.assemble_m2_repair(proposed,captured_at='2026-10-03T11:00:00Z')
            self.assertTrue(complete['formal_acceptance'])
            final=p._read_exact_tsv_rows(self.fx.registry,p.TASK_RECEIPT_HEADER,label='fixture')
            self.assertEqual([row for row in final if row['stage']=='M1'],m1)
            self.assertTrue(json.loads(gate_path.read_text())['editorial_decisions']['chinese_nomenclature_research_completed'])
            self.assertEqual(prior_path.read_bytes(),old_raw)

    def test_m3_only_consumes_formally_accepted_current_projection(self):
        self.fx.project()
        decision=dict(local_source_structure_policy_accepted=True,target_language_confirmed=True,intended_use_confirmed=True,
            full_text_alignment_completed=True,chinese_nomenclature_research_completed=True)
        with mock.patch.object(p,'_current_corpus_for_assembly',return_value=(None,None,None,None,self.fx.corpus,self.fx.critical)), \
             mock.patch.object(p,'validate_editorial_decisions',return_value=decision), \
             mock.patch.object(p,'validate_gate_artifact_locks',return_value={'verified':decision}), \
             mock.patch.object(successor,'m0_external_route_compatibility',return_value={'valid':True}), \
             mock.patch.object(p,'validate_chinese_alignment',return_value={'valid':True,'complete_for_translation':True}), \
             mock.patch.object(p,'load_config',return_value={}):
            self.fx.write(p.GATE_PATH if p.GATE_PATH.is_relative_to(self.fx.root) else self.fx.root/'gate.json',{})
            with mock.patch.object(p,'GATE_PATH',self.fx.root/'gate.json'):
                self.fx.write(self.fx.root/'gate.json',{})
                p.m3_n2n4_batch_input_manifest_sha256('M3-N2N4-TEST',['NOM-000001'],item_owners={'NOM-000001':self.fx.item},tables=self.fx.tables,m2_snapshot_path=self.fx.snapshot)
                self.fx.corpus.paragraphs[0].zh_critical+='改变'
                with self.assertRaises(p.PipelineError):
                    p.require_m2_external_acceptance_for_m3(self.fx.snapshot)


if __name__=='__main__':
    unittest.main()
