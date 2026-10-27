"""Real validator regression checks; synthetic PROJECT data exists only in memory.

No receipt, source table, snapshot, corpus or pipeline file is written.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

import candidate_edits
from reproject_candidate import inputs, projected

ROOT = candidate_edits.BASE.parent.parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as original

CANDIDATE = types.ModuleType('linkage_candidate')
CANDIDATE.__file__ = str(candidate_edits.BASE)
sys.modules[CANDIDATE.__name__] = CANDIDATE
exec(compile(candidate_edits.load(), str(candidate_edits.BASE), 'exec'), CANDIDATE.__dict__)
DRAFT = ROOT / 'build/cli-construction/root-m2-combined-20261004-m'
AUDIT = json.loads((Path(__file__).parent/'dependency-audit.json').read_text(encoding='utf-8'))
TP_IDS = {r['claim']['claim_id'] for r in AUDIT['tp_claims']}
NAME_IDS = {r['name']['name_analysis_id'] for r in AUDIT['name_rows']}
SUMMARY = {}

class Linkage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        *_, cls.corpus, cls.critical = original._current_corpus_for_assembly()
        cls.args = dict(nomenclature_dir=DRAFT/'nomenclature',
                        research_sources_path=DRAFT/'research/sources.tsv',
                        receipt_path=DRAFT/'governance/task-receipts.tsv', _chinese_only=True)
        cls.tables = {}
        real_loader = original._load_nomenclature_table
        real_screening = original.validate_m2_external_screening
        def loader(name, errors, **kwargs):
            value = real_loader(name, errors, **kwargs)
            cls.tables[name] = copy.deepcopy(value)
            return value
        def screening(*args, **kwargs):
            cls.screening_args = args
            cls.screening_kwargs = copy.deepcopy(kwargs)
            cls.screen = real_screening(*args, **kwargs)
            return cls.screen
        with patch.object(original, '_load_nomenclature_table', side_effect=loader), patch.object(original, 'validate_m2_external_screening', side_effect=screening):
            cls.baseline = original.validate_nomenclature(cls.corpus, cls.critical, **cls.args)
        cls.receipts = original.validate_task_receipts(cls.args['receipt_path'])
        assert cls.receipts['valid']
        doc, projection_tables, source_rows = inputs()
        cls.projected_doc, cls.projection_changes = projected(doc, projection_tables, source_rows)
        virtual_bytes=(json.dumps(cls.projected_doc,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        virtual_path=Path(__file__).parent/'virtual-input-dispositions.json'
        virtual_ref=dict(path=virtual_path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(virtual_bytes).hexdigest().upper())
        manifest_path=DRAFT/'nomenclature/manifest.json'
        original_manifest=original.load_json(manifest_path)
        virtual_manifest={**original_manifest,'screening_evidence':virtual_ref}
        real_json=CANDIDATE.load_json; real_reference=CANDIDATE._m2_locked_reference
        def candidate_json(path):
            if path==manifest_path:return copy.deepcopy(virtual_manifest)
            if path==virtual_path:return json.loads(virtual_bytes)
            return real_json(path)
        def candidate_reference(ref):
            if ref==virtual_ref:
                # An explicit in-memory filesystem fixture, with actual byte
                # digest validation and unchanged real-input lock assertion.
                assert hashlib.sha256(virtual_bytes).hexdigest().upper()==ref['sha256']
                real_reference(original_manifest['screening_evidence'])
                return virtual_path
            return real_reference(ref)
        with patch.object(CANDIDATE,'load_json',side_effect=candidate_json),patch.object(CANDIDATE,'_m2_locked_reference',side_effect=candidate_reference):
            cls.current = CANDIDATE.validate_nomenclature(cls.corpus, cls.critical, **cls.args)
        cls.screen=copy.deepcopy(cls.current['external_screening'])
        SUMMARY.update(baseline_errors=len(cls.baseline['errors']),candidate_errors=len(cls.current['errors']),
                       baseline_matches_saved=cls.baseline['errors']==json.loads((DRAFT/'validation.json').read_text())['errors'],
                       removed_non_name_errors=[e for e in cls.baseline['errors'] if e not in cls.current['errors'] and 'name review receipt' not in e],
                       old_name_error_count=sum('name review receipt' in e for e in cls.baseline['errors']),
                       unresolved_name_error_count=sum('independent Chinese name review' in e for e in cls.current['errors']),
                       remaining_non_linkage_error_counts={
                           'research_source_errors':sum('data/research/sources.tsv:' in e for e in cls.current['errors']),
                           'qualified_cultural_source_errors':sum('required external evidence is not a qualified Chinese cultural source' in e for e in cls.current['errors']),
                           'required_external_complete_error':sum('required external research lacks' in e for e in cls.current['errors'])},
                       projected_member_count=len(cls.projection_changes),virtual_dispositions_sha256=virtual_ref['sha256'],
                       candidate_data_notice='Full real validator on -m inputs with exactly 106 governance-only member fingerprint deltas in a byte-hashed in-memory file. No formal/staging files written.',
                       screening_valid=cls.current['external_screening']['valid'],screening_complete=cls.current['external_screening']['complete'],
                       candidate_valid=cls.current['valid'],critical_sha256=cls.critical)

    def run_validator(self, *, tables=None, receipts=None, screen=None, artifacts=None, module=CANDIDATE):
        tables = copy.deepcopy(tables if tables is not None else self.tables)
        receipts = copy.deepcopy(receipts if receipts is not None else self.receipts)
        screen = copy.deepcopy(screen if screen is not None else self.screen)
        actual_load_json = module.load_json
        artifacts = artifacts or {}
        def load(path):
            return copy.deepcopy(artifacts[str(path)]) if str(path) in artifacts else actual_load_json(path)
        with patch.object(module,'_load_nomenclature_table', side_effect=lambda name, errors, **kw: copy.deepcopy(tables[name])), \
             patch.object(module,'validate_task_receipts', return_value=receipts), \
             patch.object(module,'validate_m2_external_screening',return_value=screen), \
             patch.object(module,'load_json',side_effect=load):
            return module.validate_nomenclature(self.corpus,self.critical,**self.args)

    def project_fixture(self):
        """Explicit test doubles: not actual editorial work or issued receipts."""
        tables=copy.deepcopy(self.tables); receipts=copy.deepcopy(self.receipts)
        for r in tables['chinese-origins']:
            if r['claim_id'] in TP_IDS: r['evidence_receipt_id']='TEST-P'
        for r in tables['name-analysis']:
            if r['name_analysis_id'] in NAME_IDS: r['review_receipt_id']='TEST-C'
        subject=CANDIDATE.m2_nomenclature_snapshot_subject_sha256(self.current,self.critical)
        groups=self.screen['groups']
        required=[g for g in groups if g['mode'] in {'reuse','new-research'} or g.get('identity_change') or g['group_id'] in self.screen['identity_review_group_ids']]
        judgments=[dict(group_id=g['group_id'], record_sha256=CANDIDATE.canonical_payload_sha256(g),disposition='pass',checked_input_ids=g['input_ids']) for g in required]
        arts=[dict(schema_version=2,stage='M2',scope_id='PROJECT',task_id='/root/test-only-producer',subject_sha256=subject,screening_sha256=self.screen['screening_sha256']),
              dict(schema_version=2,stage='M2',scope_id='PROJECT',task_id='/root/test-only-counter',producer_output_sha256='1'*64,group_reviews=judgments),
              dict(schema_version=2,stage='M2',scope_id='PROJECT',task_id='/root/test-only-adjudicator',review_output_sha256='2'*64,group_adjudications=[dict(j,disposition='accepted') for j in judgments])]
        outputs={}
        for i,(rid,role,art) in enumerate(zip(['TEST-P','TEST-C','TEST-A'],['producer','counter-reviewer','adjudicator'],arts)):
            path=f'docs/test-only-project-{i}.json'
            outputs[str(ROOT/path)]=art
            receipts['by_id'][rid]=dict(receipt_id=rid,task_id=art['task_id'],role=role,stage='M2',scope_id='PROJECT',status='accepted' if i==2 else 'completed',output_path=path,output_sha256=str(i+1)*64,input_sha256=str(i)*64,review_of_receipt_id=['','TEST-P','TEST-C'][i],_subject_sha256=subject if i==0 else None)
        return tables,receipts,outputs

    def fixture_report(self, mutate=None):
        t,r,a=self.project_fixture()
        if mutate: mutate(t,r,a)
        return self.run_validator(tables=t,receipts=r,artifacts=a)

    def inner(self, group):
        kw=self.screening_kwargs
        return CANDIDATE._validate_m2_external_inherited_chain(group,item_owners=kw['item_owners'],tables=kw['tables'],source_metadata=self.source_metadata(),evidence_refs={(ref['path'],ref['sha256']) for ref in group['evidence']},group_anchors={ref['anchor']:ref['sha256'] for ref in group['local_anchors']},receipts=self.receipts)

    def source_metadata(self):
        import csv
        with self.args['research_sources_path'].open(encoding='utf-8-sig') as f:
            return {r['source_id']:r for r in csv.DictReader(f,delimiter='\t')}

    def test_01_actual_baseline_and_candidate(self):
        self.assertEqual(388,len(self.baseline['errors']))
        self.assertTrue(SUMMARY['baseline_matches_saved'])
        self.assertFalse(self.current['valid'])
        self.assertTrue(self.current['external_screening']['valid'])
        self.assertEqual(106,sum('independent Chinese name review' in e for e in self.current['errors']))
        self.assertEqual(13,sum('supported claim requires evidence_receipt_id' in e for e in self.current['errors']))
        self.assertFalse(any('referenced historical M2 chain' in e or 'M2-N1-0046:' in e for e in self.current['errors']))

    def test_02_actual_inner_attachment_chain(self):
        g=copy.deepcopy(AUDIT['attachment_group'])
        _,errors=self.inner(g)
        self.assertEqual([],errors)

    def test_03_bad_attachment_hash(self):
        g=copy.deepcopy(AUDIT['attachment_group']);g['inherited_chain']['attachments'][0]['artifact']['sha256']='0'*64
        _,errors=self.inner(g)
        self.assertTrue(any('invalid inherited attachment' in e for e in errors))

    def test_04_attachment_missing_evidence(self):
        g=copy.deepcopy(AUDIT['attachment_group']);ref=g['inherited_chain']['attachments'][0]['artifact'];g['evidence'].remove(ref)
        _,errors=self.inner(g)
        self.assertTrue(any('invalid inherited attachment' in e for e in errors))

    def test_05_attachment_parent_not_locked(self):
        g=copy.deepcopy(AUDIT['attachment_group']);g['inherited_chain']['attachments'][0]['locked_by']['sha256']='0'*64
        _,errors=self.inner(g)
        self.assertTrue(any('invalid inherited attachment' in e for e in errors))

    def test_06_unvalidated_attachment_cannot_escape_outer(self):
        s=copy.deepcopy(self.screen);s['inherited_group_ids'].remove('M2-SCREEN-M391-0341')
        r=self.run_validator(screen=s)
        self.assertEqual(40,sum('referenced historical M2 chain' in e for e in r['errors']))

    def test_07_other_group_direct_reference_retained(self):
        s=copy.deepcopy(self.screen);g=next(g for g in s['groups'] if g['group_id']=='M2-SCREEN-M391-0341');ref=g['inherited_chain']['attachments'][-1]['artifact']
        s['groups'][0]['evidence'].append(ref)
        r=self.run_validator(screen=s)
        self.assertEqual(40,sum('referenced historical M2 chain' in e for e in r['errors']))

    def test_08_role_reference_never_subtracted(self):
        s=copy.deepcopy(self.screen);g=next(g for g in s['groups'] if g['group_id']=='M2-SCREEN-M391-0341')
        g['inherited_chain']['producer']['artifact']=g['inherited_chain']['attachments'][-1]['artifact']
        # Isolate outer defense; inner validation would separately reject this.
        r=self.run_validator(screen=s)
        self.assertEqual(40,sum('referenced historical M2 chain' in e for e in r['errors']))

    def test_09_project_fixture_links_all_119_rows(self):
        r=self.fixture_report()
        remaining=[e for e in self.current['errors'] if 'independent Chinese name review' not in e and 'supported claim requires evidence_receipt_id' not in e]
        self.assertEqual(remaining,r['errors'])
        self.assertFalse(r['valid']) # Other independent repair classes remain.
        SUMMARY['fixture_remaining_errors']=len(r['errors'])

    def test_10_receipt_assignment_does_not_change_subject(self):
        r=self.fixture_report()
        self.assertEqual(self.current['chinese_projection_sha256'],r['chinese_projection_sha256'])
        self.assertEqual(CANDIDATE.m2_nomenclature_snapshot_subject_sha256(self.current,self.critical),CANDIDATE.m2_nomenclature_snapshot_subject_sha256(r,self.critical))
        t,receipts,a=self.project_fixture()
        old_before=self.run_validator(module=original)
        old_after=self.run_validator(tables=t,receipts=receipts,artifacts=a,module=original)
        self.assertNotEqual(old_before['chinese_projection_sha256'],old_after['chinese_projection_sha256'])

    def test_11_claim_text_drift_changes_subject(self):
        def mutate(t,r,a): next(x for x in t['chinese-origins'] if x['claim_id']=='ZHOR-019266')['claim_text']+='测试变动'
        report=self.fixture_report(mutate)
        self.assertNotEqual(self.current['chinese_projection_sha256'],report['chinese_projection_sha256'])
        self.assertTrue(any('subject_sha256' in e for e in report['errors']))

    def test_12_name_field_drift_changes_subject(self):
        def mutate(t,r,a): next(x for x in t['name-analysis'] if x['name_analysis_id'] in NAME_IDS)['surname_zh']='测试'
        report=self.fixture_report(mutate)
        self.assertTrue(any('subject_sha256' in e for e in report['errors']))

    def test_13_stale_project_producer_rejected(self):
        report=self.fixture_report(lambda t,r,a:r['by_id']['TEST-P'].update(status='stale'))
        self.assertTrue(any('receipt status' in e or 'must be completed' in e for e in report['errors']))

    def test_14_superseded_project_counter_rejected(self):
        report=self.fixture_report(lambda t,r,a:r['by_id']['TEST-C'].update(status='superseded'))
        self.assertEqual(106,sum('independent Chinese name review' in e for e in report['errors']))

    def test_15_missing_project_A_rejected(self):
        report=self.fixture_report(lambda t,r,a:r['by_id'].pop('TEST-A'))
        self.assertTrue(any('expected exactly one accepted adjudication' in e for e in report['errors']))

    def test_16_project_group_omitted_rejected(self):
        def mutate(t,r,a):
            art=a[str(ROOT/'docs/test-only-project-1.json')]
            art['group_reviews']=[j for j in art['group_reviews'] if j['group_id']!='M2-SCREEN-TP96-0057']
        report=self.fixture_report(mutate)
        self.assertTrue(any('judgment coverage differs' in e for e in report['errors']))

    def test_17_project_checked_input_mismatch_rejected(self):
        def mutate(t,r,a):
            art=a[str(ROOT/'docs/test-only-project-1.json')]
            next(j for j in art['group_reviews'] if j['group_id']=='M2-SCREEN-TP96-0057')['checked_input_ids']=['TP-275']
        report=self.fixture_report(mutate)
        self.assertTrue(any('checked input coverage' in e for e in report['errors']))

    def test_18_project_claim_wrong_item_rejected(self):
        def mutate(t,r,a):next(x for x in t['chinese-origins'] if x['claim_id']=='ZHOR-019266')['item_id']='NOM-000001'
        report=self.fixture_report(mutate)
        self.assertTrue(any('PROJECT claim lacks exact selected item/input group' in e for e in report['errors']))

    def test_19_blank_name_receipt_rejected(self):
        t=copy.deepcopy(self.tables)
        next(x for x in t['name-analysis'] if x['name_analysis_id'] in NAME_IDS)['review_receipt_id']=''
        r=self.run_validator(tables=t)
        self.assertEqual(106,sum('independent Chinese name review' in e for e in r['errors']))

    def test_20_old_project_receipts_rejected(self):
        def mutate(t,r,a):
            for x in t['chinese-origins']:
                if x['claim_id'] in TP_IDS:x['evidence_receipt_id']='RCP-20260826-0301'
        report=self.fixture_report(mutate)
        self.assertTrue(any('row receipt is not the current accepted PROJECT' in e for e in report['errors']))

    def test_21_other_completed_project_not_current(self):
        def mutate(t,r,a):
            r['by_id']['TEST-OTHER-P']={**r['by_id']['TEST-P'],'receipt_id':'TEST-OTHER-P'}
            next(x for x in t['chinese-origins'] if x['claim_id']=='ZHOR-019266')['evidence_receipt_id']='TEST-OTHER-P'
        report=self.fixture_report(mutate)
        self.assertTrue(any('row receipt is not the current accepted PROJECT' in e for e in report['errors']))

    def test_22_chain_identity_not_independent(self):
        report=self.fixture_report(lambda t,r,a:r['by_id']['TEST-A'].update(task_id=r['by_id']['TEST-C']['task_id']))
        self.assertTrue(any('distinct Codex tasks' in e for e in report['errors']))

    def test_23_no_snapshot_required_to_resolve_current_chain(self):
        # The real stale formal snapshot remains in place for all fixture calls.
        self.assertEqual('stale',original.load_json(original.M2_NOMENCLATURE_SNAPSHOT_PATH)['status'])
        self.assertFalse(any('PROJECT' in e for e in self.fixture_report()['errors']))

    def test_24_claim_not_selected_cannot_inherit_current_subject(self):
        t,r,a=self.project_fixture();s=copy.deepcopy(self.screen)
        g=next(g for g in s['groups'] if g['group_id']=='M2-SCREEN-TP96-0057')
        g['required_claim_ids'].remove('ZHOR-019266')
        report=self.run_validator(tables=t,receipts=r,artifacts=a,screen=s)
        self.assertTrue(any('subject_sha256' in e for e in report['errors']))

    def test_25_claim_status_drift_not_subject_excluded(self):
        def mutate(t,r,a):next(x for x in t['chinese-origins'] if x['claim_id']=='ZHOR-019266')['status']='superseded'
        report=self.fixture_report(mutate)
        self.assertTrue(any('subject_sha256' in e for e in report['errors']))

    def test_26_duplicate_claim_group_rejected(self):
        t,r,a=self.project_fixture();s=copy.deepcopy(self.screen)
        s['groups'][0]['required_claim_ids'].append('ZHOR-019266')
        report=self.run_validator(tables=t,receipts=r,artifacts=a,screen=s)
        self.assertTrue(any('PROJECT claim lacks exact selected item/input group' in e for e in report['errors']))

    def test_27_wrong_receipt_role_rejected(self):
        def mutate(t,r,a):next(x for x in t['chinese-origins'] if x['claim_id']=='ZHOR-019266')['evidence_receipt_id']='TEST-C'
        report=self.fixture_report(mutate)
        self.assertTrue(any('must have role producer' in e for e in report['errors']))

    def test_28_all_106_member_hashes_stable_after_name_receipt_assignment(self):
        t,_,_=self.project_fixture();sources=self.source_metadata()
        for g in self.screen['groups']:
            for m in g.get('inherited_chain',{}).get('members',[]):
                if set(m['name_analysis_ids']) & NAME_IDS:
                    selected={k:[row for row in t[k] if row['claim_id' if k=='chinese-origins' else 'name_analysis_id'] in m['claim_ids' if k=='chinese-origins' else 'name_analysis_ids']] for k in ('chinese-origins','name-analysis')}
                    actual=CANDIDATE.canonical_payload_sha256(CANDIDATE._m2_external_inherited_member_projection(g,m,tables=selected,source_metadata=sources))
                    self.assertEqual(m['projection_sha256'],actual)
        self.assertEqual(106,len(self.projection_changes))

    def test_29_old_member_hash_depended_on_name_receipt(self):
        g=next(g for g in self.screen['groups'] if any(m['name_analysis_ids'] for m in g.get('inherited_chain',{}).get('members',[])))
        m=next(m for m in g['inherited_chain']['members'] if m['name_analysis_ids'])
        before=original._m2_external_inherited_member_projection(g,m,tables=self.tables,source_metadata=self.source_metadata())
        t,_,_=self.project_fixture()
        after=original._m2_external_inherited_member_projection(g,m,tables=t,source_metadata=self.source_metadata())
        self.assertNotEqual(original.canonical_payload_sha256(before),original.canonical_payload_sha256(after))

    def test_30_actual_name_inner_chain_after_projection_relock(self):
        g=next(g for g in self.screen['groups'] if any(m['name_analysis_ids'] for m in g.get('inherited_chain',{}).get('members',[])))
        _,errors=self.inner(g)
        self.assertEqual([],errors)

    def test_31_wrong_name_member_fingerprint_rejected(self):
        g=copy.deepcopy(next(g for g in self.screen['groups'] if any(m['name_analysis_ids'] for m in g.get('inherited_chain',{}).get('members',[]))))
        next(m for m in g['inherited_chain']['members'] if m['name_analysis_ids'])['projection_sha256']='0'*64
        _,errors=self.inner(g)
        self.assertTrue(any('projection has drifted' in e for e in errors))

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Linkage))
    SUMMARY.update(tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),fixture_notice='TEST-* and /root/test-only-* are in-memory test doubles, never issued receipts or editorial judgments.')
    print(json.dumps(SUMMARY,ensure_ascii=False,indent=2))
    sys.exit(not result.wasSuccessful())
