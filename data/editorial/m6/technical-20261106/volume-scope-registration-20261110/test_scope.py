#!/usr/bin/env python3
"""Pure synthetic scope/helper checks; no project import, source, QA or reception.

All contracts, role IDs, documents and snapshots below are in-memory test data,
not literary outputs or formal reception inputs. Old suites are not rerun.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--baseline', type=Path, required=True)
p.add_argument('--candidate', type=Path, required=True)
a = p.parse_args()
old, new = a.baseline.read_bytes(), a.candidate.read_bytes()
assert hashlib.sha256(old).hexdigest() == 'ceda2fe0e1b4b22217072ab1151894718d686194448bcf0497d71b14be5c98da'
assert hashlib.sha256(new).hexdigest() == '12be9a167e6724c7b363adea0b6eae647efe687d5b8c61b98ff790f3b5b4788c'
prefix = sys._xoptions.get('pycache_prefix')
assert '-B' in sys.orig_argv and prefix and not Path(prefix).exists()
spec = importlib.util.spec_from_file_location('synthetic_scope_receiver', a.candidate)
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def contract(v='V04'):
    row = lambda path: dict(path=path, bytes=1, sha256='a'*64, git_blob='b'*40)
    return dict(format=r.CONTRACT_FORMAT, formal_writer_task_id='/root/advance_translation_m6',
                head='c'*40, pipeline_code=dict(scripts_tree='d'*40, source_files=1, source_bytes=1),
                scope=dict(scope_id='TR-'+v, kind='volume', volume_id=v, source_unit_ids=['SU-000186']),
                counts=dict(units=1, paragraphs=2, changed_en=1, changed_unit_files=1,
                            present_segment_notes=1, missing_segment_notes=1, retained_installed_afters=1),
                base_subject_sha256='A'*64, final_subject_sha256='B'*64,
                roles=[dict(task_id='/synthetic/'+role,
                            output_lock=row('synthetic/'+role+'/output-locks.json'),
                            input_lock=row('synthetic/'+role+'/input-locks.json')) for role in ('p','c','a')],
                receipt_ids=['RCP-20000101-0001','RCP-20000101-0002','RCP-20000101-0003'],
                created_at='2000-01-01T00:00:00Z', contexts=['isolated-context']*3,
                stage_notes='Synthetic only', receipt_notes=['Synthetic only']*3,
                retained_selection=dict(role_input_index=0, pointer='/retained'), superseded_afters=[])


def documents():
    return [dict(source_unit_id='SU-000186', chapter_title_en='complete title',
                 notes='complete unit note after replacement', status='draft',
                 segments=[dict(en='complete old after', target_segment_id='T1',
                                source_paragraph_ids=['P1'], notes='complete joint note after add/replace',
                                presentation=dict(runs=[dict(start=0,end=8,style='italic')])),
                           dict(en='second complete paragraph', target_segment_id='T2',
                                source_paragraph_ids=['P2'])])]


class ScopeChecks(unittest.TestCase):
    def test_only_two_literal_sites_and_all_other_bytes_AST_identical(self):
        reverted = new.replace(b"WRITER = '/root/advance_translation_m6'", b"WRITER = '/root/continue_m6_reading'")
        reverted = reverted.replace(b"scope['volume_id'] in ('V02', 'V03', 'V04', 'V05', 'V06')",
                                    b"scope['volume_id'] in ('V02', 'V03', 'V05')")
        self.assertEqual(reverted, old)
        self.assertEqual(ast.dump(ast.parse(reverted)), ast.dump(ast.parse(old)))
        before, after = ast.parse(old), ast.parse(new)
        for x, y in zip(before.body, after.body, strict=True):
            if isinstance(x, ast.Assign) and any(isinstance(t,ast.Name) and t.id=='WRITER' for t in x.targets):
                continue
            if isinstance(x,ast.FunctionDef) and x.name=='configure':
                y=ast.parse(ast.get_source_segment(new.decode(),y).replace(
                    "('V02', 'V03', 'V04', 'V05', 'V06')", "('V02', 'V03', 'V05')")).body[0]
            self.assertEqual(ast.dump(x), ast.dump(y))

    def test_supported_scopes_keep_exact_contract_driven_globals(self):
        for v in ('V02','V03','V04','V05','V06'):
            with self.subTest(v=v):
                c=contract(v); r.configure(c)
                self.assertEqual((r.VOLUME_ID,r.SCOPE_ID,r.ROLE_IDS),
                                 (v,'TR-'+v,[x['task_id'] for x in c['roles']]))
                self.assertEqual(r.COUNTS,c['counts'])
                self.assertEqual(r.ALLOW,set(r.UNIT_PATHS+[r.STATUS,r.CONTROL,r.REGISTRY]))

    def test_scope_writer_count_identity_rejections(self):
        bad=[]
        for v in ('V01','V07','V13'):
            bad.append(contract(v))
        for key,value in [('scope_id','TR-V06'),('kind','slice'),('source_unit_ids',['SU-000186','SU-000188'])]:
            c=contract(); c['scope'][key]=value; bad.append(c)
        c=contract(); c['formal_writer_task_id']='/root/continue_m6_reading'; bad.append(c)
        c=contract(); c['roles'][1]['task_id']=c['roles'][0]['task_id']; bad.append(c)
        c=contract(); c['counts']['paragraphs']=3; bad.append(c)
        c=contract(); c['counts']['units']=True; bad.append(c)
        for i,c in enumerate(bad):
            with self.subTest(case=i), self.assertRaises(RuntimeError): r.configure(c)

    def test_complete_baseline_metadata_and_joint_note_preservation(self):
        for v in ('V04','V06'):
            r.configure(contract(v)); base=documents(); candidate=copy.deepcopy(base)
            candidate[0]['segments'][0]['en']='new accepted complete after'
            change=dict(path=r.UNIT_PATHS[0], pointer='/segments/0/en', field_kind='en', operation='replace',
                        before_present=True, after_present=True, before_sha256=r.sha(base[0]['segments'][0]['en'].encode()),
                        after_sha256=r.sha(candidate[0]['segments'][0]['en'].encode()), target='T1', source_ids=['P1'])
            r.unit_invariants(base); r.unit_invariants(candidate)
            r.census(base,candidate,[change],{r.UNIT_PATHS[0]:b'synthetic'})
            for kind in ('title','unit_note','segment_note','missing_note','delete_note','presentation','source','tid','status','order'):
                damaged=copy.deepcopy(candidate); d=damaged[0]; s=d['segments'][0]
                if kind=='title': d['chapter_title_en']+='X'
                elif kind=='unit_note': d['notes']+='X'
                elif kind=='segment_note': s['notes']+='X'
                elif kind=='missing_note': d['segments'][1]['notes']=''
                elif kind=='delete_note': del s['notes']
                elif kind=='presentation': s['presentation']['runs'][0]['end']=7
                elif kind=='source': s['source_paragraph_ids']=['wrong']
                elif kind=='tid': s['target_segment_id']='wrong'
                elif kind=='status': d['status']='approved'
                elif kind=='order': d['segments'].reverse()
                with self.subTest(v=v,damage=kind),self.assertRaises(RuntimeError):
                    r.census(base,damaged,[change],{r.UNIT_PATHS[0]:b'synthetic'})
            non_en=copy.deepcopy(change); non_en['field_kind']='notes'
            with self.assertRaises(RuntimeError): r.census(base,candidate,[non_en],{r.UNIT_PATHS[0]:b'synthetic'})

    def test_new_scopes_use_existing_flat_retained_lists_and_full_afters(self):
        for v in ('V04','V06'):
            r.configure(contract(v)); base=documents()
            delta=dict(changes=[dict(path=r.UNIT_PATHS[0],pointer='/segments/0/en',
                       target_segment_id='T1',source_paragraph_ids=['P1'],after=base[0]['segments'][0]['en'])])
            for selector in (dict(array_locator='/changes',selected_array_indices=[0]),dict(verified_installed_after_count=1)):
                raw=json.dumps(delta).encode(); row=dict(path='synthetic/delta.json',bytes=len(raw),sha256=r.sha(raw),**selector)
                class Snapshot:
                    def doc(self,path): return {'retained':[row]} if path==r.ROLE_INPUT_PATHS[0] else delta
                    def verify(self,identity):
                        assert identity['bytes']==len(raw) and identity['sha256']==r.sha(raw)
                for side in (None,'baseline','candidate'):
                    left,right=copy.deepcopy(base),copy.deepcopy(base)
                    if side: (left if side=='baseline' else right)[0]['segments'][0]['en']+='X'
                    if side:
                        with self.subTest(v=v,damage=side),self.assertRaises(RuntimeError):
                            r.verify_retained_afters(Snapshot(),None,left,right,[],{'outputs':[]})
                    else:
                        self.assertEqual(r.verify_retained_afters(Snapshot(),None,left,right,[],{'outputs':[]}),['synthetic/delta.json'])


result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ScopeChecks))
assert not Path(prefix).exists()
assert not any(x.startswith('scripts.') or x in ('mainline_bridge','scoped_source','combined_adjudication','entry') for x in sys.modules)
print(json.dumps(dict(groups=result.testsRun, failures=len(result.failures),errors=len(result.errors),
                     project_imports=False, source_reads=False, real_prepare_QA_install=False,
                     pycache_prefix=prefix, prefix_never_created=True)))
sys.exit(not result.wasSuccessful())
