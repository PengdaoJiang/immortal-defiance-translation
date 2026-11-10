"""Pure in-memory protocol tests. No real A, pipeline QA, Git writes or install."""
import argparse
import ast
import copy
import pathlib
import re
import sys
import unittest
from unittest import mock

D = pathlib.Path(__file__).resolve().parent
R = D.parent.parent
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(D)]
import mainline_bridge as b
import combined_adjudication as c
import scoped_source as source
from test_combined_adjudication import Fixture, ROOT, TARGET, UNIT, UNIT_HASH

_receiver_parser = argparse.ArgumentParser(add_help=False)
_receiver_parser.add_argument('--receiver', required=True)
_receiver_args, _unittest_args = _receiver_parser.parse_known_args()
sys.argv = [sys.argv[0], *_unittest_args]
RECEIVER = pathlib.Path(_receiver_args.receiver).resolve()
receiver_ast = ast.parse(RECEIVER.read_text())
names = {'strict_count', 'scope_for', 'check_scope_input', 'census', 'validate_qa'}
nodes = [node for node in receiver_ast.body if isinstance(node, ast.FunctionDef) and node.name in names or isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SLICES' for t in node.targets)]
r = {'b': b, 'copy': copy, 're': re, 'pathlib': pathlib}
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(RECEIVER), 'exec'), r)


def in_memory_prepare(fixture):
    selected = copy.deepcopy(fixture.source)
    selected.update(read_bytes=sum(fixture.index['files'][kind]['bytes'] for kind in ('units', 'paragraphs')), index_bytes=len(b.canonical(fixture.index)))
    with mock.patch.object(c, '_index', return_value=fixture.index), mock.patch.object(c.source, 'read', return_value=selected) as read:
        result = c.prepare_combined_adjudication(fixture, ROOT, '/not-opened', '0'*64)
        read.assert_called_once_with(fixture, '/not-opened', '0'*64, [path.rsplit('/',1)[1][:-5] for path in fixture.ai['target_bases'] for path in [path['path']]])
    return result


class TitleFixture(Fixture):
    def __init__(self):
        super().__init__()
        self.title_path = 'fixture/old/P/title-change.json'
        unit = self.source['units'][0]
        unit.update(title_zh='合成题名', heading_critical='第1章 合成题名', source_line_start=98)
        unit['source_anchor_sha256'] = b.sha(unit['heading_critical'].encode()).upper()
        path = self.index['files']['units']['path']
        raw = b.canonical(unit) + b'\n'
        self.data[path] = raw
        self.admitted.pop(path)
        self.index['files']['units'] = {**self.evidence(path), 'ranges': {UNIT: {'offset': 0, 'bytes': len(raw), 'sha256': b.sha(raw), 'rows': 1}}}
        self.admitted = {row['path']: row for row in self.index['files'].values()}
        target = self.doc(TARGET); target['chapter_title_en'] = 'Old Synthetic Title'; self.put(TARGET, target)
        for index in range(2):
            prefix = 'fixture/' + self.components[index]['component_id']
            inputs = self.doc(prefix + '/P/input-locks.json')
            inputs['current'] = [self.evidence(TARGET), self.evidence(path)]
            self.put(prefix + '/P/input-locks.json', inputs)
            self.selected_edges[index]['producer_inputs'] = [self.evidence(TARGET), self.evidence(path)]
            self.seal_component(index)
        self.ai['target_bases'] = [self.evidence(TARGET)]
        self.ai['source_inputs'] = [self.evidence(row['path']) for row in self.index['files'].values()]
        base = self.evidence(TARGET)
        change = {'path': TARGET, 'pointer': '/chapter_title_en', 'source_unit_id': UNIT,
                  'source_heading_anchor': UNIT + '#heading', 'source_line': 98,
                  'source_title_zh': unit['title_zh'], 'heading_critical': unit['heading_critical'],
                  'source_anchor_sha256': unit['source_anchor_sha256'],
                  'source_unit_critical_sha256': UNIT_HASH,
                  'base_git_revision': 'e'*40, 'base_file_bytes': base['bytes'],
                  'base_file_sha256': base['sha256'], 'base_git_blob': base['git_blob'],
                  'before': 'Old Synthetic Title', 'after': 'New Synthetic Title',
                  'before_utf8_sha256': b.sha('Old Synthetic Title'.encode()),
                  'after_utf8_sha256': b.sha('New Synthetic Title'.encode()), 'reason': 'synthetic only'}
        self.put(self.title_path, {'schema_version': 1, 'role': 'producer', 'task_id': '/root/old_p', 'producer_task_id': '/root/old_p', 'base_git_revision': 'e'*40, 'status': 'synthetic, no real authority', 'changes': [change]})
        self.seal_title()

    def seal_title(self):
        self.seal_component(0)
        title = self.evidence(self.title_path)
        plock = self.doc('fixture/old/P/output-locks.json')
        plock['files'].append(title)
        plock['candidate'] = {'title_change_file': title}
        self.components[0]['producer_output_lock'] = self.put('fixture/old/P/output-locks.json', plock)
        inputs = self.doc('fixture/old/C/input-locks.json')
        inputs['exact_producer'][0] = self.components[0]['producer_output_lock']
        inputs['producer_original_root_and_four_children'] = [title]
        self.put('fixture/old/C/input-locks.json', inputs)
        clock = self.doc('fixture/old/C/output-locks.json')
        clock['files'] = [self.evidence('fixture/old/C/' + name) for name in ('input-locks.json', 'report.md', 'reading.md')]
        self.components[0]['counter_output_lock'] = self.put('fixture/old/C/output-locks.json', clock)
        self.components[0].update(title_change_file=title, accepted_title_change_pointers=['/changes/0'])
        self.selected_edges[0]['counter_inputs'].append(title)
        self.seal_a()

    def mutate_title(self, **changes):
        delta = self.doc(self.title_path)
        delta['changes'][0].update(changes)
        self.put(self.title_path, delta)
        self.seal_title()

    def prepare(self):
        return in_memory_prepare(self)


def large_synthetic_fixture():
    """16 purely invented units/989 invented paragraphs, never real M6 prose."""
    f=TitleFixture();counts=[66,61,64,59,60,61,60,61,59,66,59,57,60,72,60,64]
    target_rows=[];units=[];paragraphs=[]
    for n,count in enumerate(counts,1):
        unit='SU-%06d'%n;path='translation/en/units/'+unit+'.json'
        source_unit={'source_unit_id':unit,'critical_sha256':UNIT_HASH,'title_zh':'合成题名','heading_critical':'第%d章 合成题名'%n,'source_line_start':10000*n}
        source_unit['source_anchor_sha256']=b.sha(source_unit['heading_critical'].encode()).upper()
        if n==1:source_unit=copy.deepcopy(f.source['units'][0])
        units.append(source_unit)
        segments=[]
        for j in range(count):
            text='纯测试源文%d/%d'%(n,j);hash=b.sha(text.encode()).upper()
            paragraphs.append({'paragraph_id':unit+'-P%04d'%(j+1),'source_unit_id':unit,'zh_critical':text,'zh_diplomatic':text,'critical_sha256':hash,'diplomatic_sha256':hash,'source_line':10000*n+j+1,'patch_ids':[]})
            segments.append({'target_segment_id':unit+'-T%04d'%(j+1),'source_paragraph_ids':[unit+'-P%04d'%(j+1)],'en':'Synthetic old %d/%d.'%(n,j)})
        target={'schema_version':1,'source_unit_id':unit,'source_critical_sha256':UNIT_HASH,'status':'draft','chapter_title_en':'Old Synthetic Title' if n==1 else 'Unchanged Synthetic Title %d'%n,'notes':'full synthetic unit note','segments':segments}
        target_rows.append(f.put(path,target))
    f.source={'units':units,'paragraphs':paragraphs}
    for kind in ('units','paragraphs'):
        path=f.index['files'][kind]['path'];raw=b'\n'.join(b.canonical(row) for row in f.source[kind])+b'\n'
        f.admitted.pop(path);f.data[path]=raw
        f.index['files'][kind]={**f.evidence(path),'ranges':{}}
    f.admitted={row['path']:row for row in f.index['files'].values()}
    f.ai['target_bases']=target_rows
    f.ai['source_inputs']=[f.evidence(row['path']) for row in f.index['files'].values()]
    for index,(start,count) in enumerate(((0,28),(28,3))):
        prefix='fixture/'+f.components[index]['component_id']+'/P'
        inputs=f.doc(prefix+'/input-locks.json');inputs['current']=target_rows+[f.evidence(f.index['files']['units']['path'])];f.put(prefix+'/input-locks.json',inputs)
        f.selected_edges[index]['producer_inputs']=inputs['current']
        changes=[]
        for j in range(start,start+count):
            changes.append({'path':TARGET,'pointer':'/segments/%d/en'%j,'source_unit_id':UNIT,'target_segment_id':UNIT+'-T%04d'%(j+1),'source_paragraph_ids':[UNIT+'-P%04d'%(j+1)],'before':'Synthetic old 1/%d.'%j,'after':'Synthetic accepted 1/%d.'%j})
        f.components[index]['accepted_change_pointers']=['/changes/%d'%i for i in range(count)]
        delta=f.doc(prefix+'/changes.json');delta['changes']=changes;delta['change_count']=count;f.put(prefix+'/changes.json',delta);f.seal_component(index)
    title=f.doc(f.title_path);base=f.evidence(TARGET)
    title['changes'][0].update(base_file_bytes=base['bytes'],base_file_sha256=base['sha256'],base_git_blob=base['git_blob'])
    f.put(f.title_path,title);f.seal_title()
    return f


class TitleReaderTests(unittest.TestCase):
    def reject(self, f, message='.'):
        with self.assertRaisesRegex(b.Rejected, message): f.prepare()

    def test_exact_body_plus_title_same_output_and_all_other_fields_unchanged(self):
        f=TitleFixture(); old=copy.deepcopy(f.data); plan,patches=f.prepare()
        out=b.strict_json(patches[TARGET]); expected=f.doc(TARGET)
        expected['segments'][0]['en']='First accepted.'; expected['segments'][1]['en']='Second accepted.'
        expected['chapter_title_en']='New Synthetic Title'
        self.assertEqual(expected,out); self.assertEqual(old,f.data)
        self.assertEqual(len(plan['components']),2);self.assertEqual(len(plan['changes']),3)
        title=plan['changes'][-1];self.assertEqual(title['field_kind'],'chapter_title_en');self.assertFalse(title['native_mutation_supported'])
        self.assertEqual(title['source_ids'],[UNIT+'#heading']);self.assertEqual(title['delta_path'],f.title_path)
        self.assertEqual(plan['components'][0]['accepted_title_change_pointers'],['/changes/0'])
        self.assertIn(f.title_path,{row['path'] for row in plan['direct_inputs']})
        self.assertFalse(f.git_calls);self.assertFalse(any(path.startswith('MUST-NOT-READ') for path in f.read_paths))
        anchors=source.candidate_source_anchors([plan],f.source)
        self.assertEqual(anchors,{'candidate_source_anchors_checked':3,'candidate_paragraph_anchors_checked':2,'candidate_title_anchors_checked':1})

    def test_complete_31_body_plus_one_title_in_16_units_989_paragraphs_purely_synthetic(self):
        f=large_synthetic_fixture();before={row['path']:f.doc(row['path']) for row in f.ai['target_bases']};plan,patches=f.prepare()
        after={path:b.strict_json(patches[path]) if path in patches else copy.deepcopy(doc) for path,doc in before.items()}
        contract={'scope_units':list(before),'scope_paragraphs':989,'en_changes':31,'title_changes':1,'changed_unit_files':1,'preserved_missing_segment_notes':989,'preserved_present_segment_notes':0,'notes_additions':0}
        proof=r['census'](before,after,plan['changes'],contract)
        self.assertEqual(len(plan['scope_units']),16);self.assertEqual(len(plan['changes']),32);self.assertEqual(proof['unchanged_en_paragraphs'],958)
        self.assertEqual(source.candidate_source_anchors([plan],f.source),{'candidate_source_anchors_checked':32,'candidate_paragraph_anchors_checked':31,'candidate_title_anchors_checked':1})
        self.assertFalse(f.git_calls)

    def test_A_omission_empty_duplicate_or_wrong_title_pointer_refuses(self):
        for value in (None,[],['/changes/1'],['/changes/0','/changes/0']):
            with self.subTest(value=value):
                f=TitleFixture()
                if value is None:del f.components[0]['title_change_file']
                else:f.components[0]['accepted_title_change_pointers']=value
                f.seal_a();self.reject(f,'A must')

    def test_A_row_tamper_refuses(self):
        f=TitleFixture();f.components[0]['title_change_file']['sha256']='f'*64;f.seal_a();self.reject(f)

    def test_C_title_edge_omission_refuses(self):
        f=TitleFixture();f.selected_edges[0]['counter_inputs']=[row for row in f.selected_edges[0]['counter_inputs'] if row['path']!=f.title_path];f.seal_a();self.reject(f,'C must directly')

    def test_C_unstated_title_edge_refuses(self):
        f=TitleFixture();inputs=f.doc('fixture/old/C/input-locks.json');del inputs['producer_original_root_and_four_children'];f.put('fixture/old/C/input-locks.json',inputs)
        clock=f.doc('fixture/old/C/output-locks.json');clock['files']=[f.evidence('fixture/old/C/'+name) for name in ('input-locks.json','report.md','reading.md')];f.components[0]['counter_output_lock']=f.put('fixture/old/C/output-locks.json',clock);f.seal_a();self.reject(f,'unstated role direct input')

    def test_current_P_target_or_source_direct_edge_required(self):
        for path in (TARGET,'fixture/source-units.jsonl'):
            f=TitleFixture();f.selected_edges[0]['producer_inputs']=[row for row in f.selected_edges[0]['producer_inputs'] if row['path']!=path];f.seal_a();self.reject(f,'P must directly')

    def test_title_anchor_and_identity_tampering_refuses(self):
        cases={'source_unit_id':'SU-000002','source_heading_anchor':UNIT+'-P0001','source_line':99,
               'source_title_zh':'错','heading_critical':'错','source_anchor_sha256':'f'*64,
               'source_unit_critical_sha256':'f'*64,'base_git_revision':'f'*40,
               'base_file_bytes':False,'base_file_sha256':'f'*64,'base_git_blob':'f'*40,
               'before_utf8_sha256':'f'*64,'after_utf8_sha256':'f'*64,'pointer':'/notes'}
        for key,value in cases.items():
            with self.subTest(field=key):f=TitleFixture();f.mutate_title(**{key:value});self.reject(f)

    def test_before_is_exact_even_with_recomputed_hash(self):
        f=TitleFixture();f.mutate_title(before='wrong',before_utf8_sha256=b.sha(b'wrong'));self.reject(f,'exact typed before')

    def test_after_is_full_payload_not_substring(self):
        f=TitleFixture();f.mutate_title(after='New Synthetic Title extra',after_utf8_sha256=b.sha(b'New Synthetic Title extra'));plan,patches=f.prepare()
        self.assertEqual(b.strict_json(patches[TARGET])['chapter_title_en'],'New Synthetic Title extra')
        self.assertEqual(plan['changes'][-1]['after_sha256'],b.sha(b'New Synthetic Title extra'))

    def test_empty_after_unknown_field_wrong_role_and_wrong_producer_refuse(self):
        for fields in ({'after':'','after_utf8_sha256':b.sha(b'')},{'source_paragraph_ids':[UNIT+'-P0001']}):
            f=TitleFixture();f.mutate_title(**fields);self.reject(f)
        for key,value in (('role','adjudicator'),('producer_task_id','/root/impostor')):
            f=TitleFixture();delta=f.doc(f.title_path);delta[key]=value;f.put(f.title_path,delta);f.seal_title();self.reject(f)

    def test_undeclared_title_output_refuses(self):
        f=TitleFixture();plock=f.doc('fixture/old/P/output-locks.json');del plock['candidate'];f.components[0]['producer_output_lock']=f.put('fixture/old/P/output-locks.json',plock)
        inputs=f.doc('fixture/old/C/input-locks.json');inputs['exact_producer'][0]=f.components[0]['producer_output_lock'];f.put('fixture/old/C/input-locks.json',inputs)
        clock=f.doc('fixture/old/C/output-locks.json');clock['files']=[f.evidence('fixture/old/C/'+name) for name in ('input-locks.json','report.md','reading.md')];f.components[0]['counter_output_lock']=f.put('fixture/old/C/output-locks.json',clock);f.seal_a();self.reject(f,'undeclared')

    def test_existing_en_only_protocol_unchanged(self):
        f=Fixture();plan,patches=in_memory_prepare(f);self.assertEqual(len(plan['changes']),2);self.assertNotIn('title_change_file',plan['components'][0]);self.assertNotIn('chapter_title_en',b.strict_json(patches[TARGET]))

    def test_QA_heading_check_is_not_a_fabricated_paragraph(self):
        f=TitleFixture();plan,_=f.prepare();plan['changes'][-1]['source_ids']=[UNIT+'-P0001']
        with self.assertRaisesRegex(b.Rejected,'heading identity'):source.candidate_source_anchors([plan],f.source)

    def test_QA_heading_hash_unit_hash_line_and_text_tamper_refuse(self):
        for field,value in (('source_critical_sha256','f'*64),('source_unit_critical_sha256','f'*64),('source_line',0),('heading_critical','wrong')):
            f=TitleFixture();plan,_=f.prepare();plan['changes'][-1][field]=value
            with self.subTest(field=field),self.assertRaises(b.Rejected):source.candidate_source_anchors([plan],f.source)


class ReceiverTests(unittest.TestCase):
    def data(self):
        f=TitleFixture();plan,patches=f.prepare();before={TARGET:f.doc(TARGET)};after={TARGET:b.strict_json(patches[TARGET])}
        contract={'scope_units':[TARGET],'scope_paragraphs':2,'en_changes':2,'title_changes':1,'changed_unit_files':1,'preserved_missing_segment_notes':1,'preserved_present_segment_notes':1,'notes_additions':0}
        return before,after,plan['changes'],contract

    def test_census_accepts_exact_selected_title_and_preserves_notes(self):
        args=self.data();proof=r['census'](*args);self.assertEqual(proof['title_changes'],1);self.assertEqual(proof['en_changes'],2);self.assertEqual(proof['unchanged_en_paragraphs'],0)
        self.assertTrue(proof['unselected_unit_titles_full_notes_source_bindings_presentation_draft_status_preserved'])

    def test_census_rejects_missing_title_operation_or_wrong_hash(self):
        for wronghash in (False,True):
            before,after,changes,contract=self.data()
            if wronghash:changes[-1]['after_sha256']='f'*64
            else:changes=changes[:-1]
            with self.assertRaises(b.Rejected):r['census'](before,after,changes,contract)

    def test_census_rejects_unselected_field_note_source_status_or_title_presence_change(self):
        for mutation in ('notes','source','status','segmentnotes','nullsegmentnotes','titlepresence'):
            before,after,changes,contract=self.data()
            if mutation=='notes':after[TARGET]['notes']='wrong'
            elif mutation=='source':after[TARGET]['source_critical_sha256']='f'*64
            elif mutation=='status':after[TARGET]['status']='approved'
            elif mutation=='segmentnotes':after[TARGET]['segments'][1]['notes']='changed'
            elif mutation=='nullsegmentnotes':after[TARGET]['segments'][0]['notes']=None
            else:del after[TARGET]['chapter_title_en']
            with self.subTest(mutation=mutation),self.assertRaises(b.Rejected):r['census'](before,after,changes,contract)

    def test_en_only_scope_rejects_title_candidate(self):
        before,after,changes,contract=self.data();del contract['title_changes']
        with self.assertRaises(b.Rejected):r['census'](before,after,changes,contract)

    def test_receiver_keeps_latest_mappings_and_adds_exact_v06(self):
        for name in ('v04-273-288','v07-676-691','v08-891-906','v06-522-537'):self.assertEqual(len(r['scope_for'](name)),16)
        self.assertEqual(r['scope_for']('v06-522-537')[0],'translation/en/units/SU-000522.json')
        self.assertEqual(r['scope_for']('v06-522-537')[-1],'translation/en/units/SU-000537.json')

    def test_receiver_QA_separates_total_paragraph_and_title_anchors(self):
        before,_,_,contract=self.data()
        qa={'valid':True,'new_approval':False,'validation_only':True,'production_authorized':False,'entry_authorized':False,'errors':[],'warnings':[],'calls':1,'translation_files':1,'candidate_source_anchors_checked':3,'candidate_paragraph_anchors_checked':2,'candidate_title_anchors_checked':1,'source_selected_bytes':100,'source_index_bytes':100,'status_counts':{'draft':1},'scope_units':[UNIT],'files':[{'source_unit_id':UNIT,'status':'draft','complete_source_coverage':True,'title_translated':True,'segments':2,'source_paragraphs_covered':2,'source_paragraphs_total':2,'nonempty_english_segments':2,'empty_english_segments':0}]}
        r['validate_qa'](qa,contract,before)
        for field,value in (('candidate_source_anchors_checked',2),('candidate_paragraph_anchors_checked',3),('candidate_title_anchors_checked',0),('calls',2)):
            bad=copy.deepcopy(qa);bad[field]=value
            with self.subTest(field=field),self.assertRaises(b.Rejected):r['validate_qa'](bad,contract,before)

    def test_static_single_validator_call_and_existing_atomic_installer_preserved(self):
        source_ast=ast.parse(pathlib.Path(source.__file__).read_text())
        qa=next(n for n in source_ast.body if isinstance(n,ast.FunctionDef) and n.name=='qa')
        calls=[n for n in ast.walk(qa) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='validate_translation_units']
        self.assertEqual(len(calls),1);self.assertTrue(any(k.arg=='validation_only' and isinstance(k.value,ast.Constant) and k.value.value is True for k in calls[0].keywords))
        install=next(n for n in receiver_ast.body if isinstance(n,ast.FunctionDef) and n.name=='install')
        atomic=[n for n in ast.walk(install) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='_install_with_evidence_handoff']
        self.assertEqual(len(atomic),1)
        self.assertFalse(any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='validate_translation_units' for n in ast.walk(install)))

    def test_scope_contract_requires_exactly_one_title_for_v06(self):
        class S:
            commit='1'*40
            def verify(self,row): pass
            def evidence(self,path): return evidence
        evidence={'commit':'1'*40,'path':'A/output-locks.json','bytes':1,'sha256':'f'*64,'git_blob':'2'*40}
        contract={'format':'m6-next-slice-reception-scope/v1','base_commit':'1'*40,'slice':'v06-522-537','scope_units':r['scope_for']('v06-522-537'),'scope_paragraphs':989,'en_changes':31,'title_changes':1,'changed_unit_files':10,'preserved_missing_segment_notes':989,'preserved_present_segment_notes':0,'notes_additions':0,'scope_previously_counted':False,'final_a_lock':evidence,'role_ids':['/root/a','/root/p','/root/c']}
        r['check_scope_input'](S(),'v06-522-537',contract,evidence['path'])
        for value in (None,0,False,2):
            bad=copy.deepcopy(contract)
            if value is None:del bad['title_changes']
            else:bad['title_changes']=value
            with self.subTest(value=value),self.assertRaises(b.Rejected):r['check_scope_input'](S(),'v06-522-537',bad,evidence['path'])

if __name__=='__main__':unittest.main(verbosity=2)
