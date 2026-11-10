"""One affected title-plus-existing-note combination; no real pipeline imports."""
import argparse
import ast
import copy
import hashlib
import json
import pathlib
import re
import time
from unittest import mock
p=argparse.ArgumentParser()
p.add_argument('--baseline',required=True)
p.add_argument('--candidate',required=True)
p.add_argument('--output',required=True)
a=p.parse_args()
start=time.perf_counter()
inputs=[]
def read(path):
    raw=pathlib.Path(path).read_bytes()
    inputs.append({'path':path,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    return raw
oldraw,newraw=read(a.baseline),read(a.candidate)
oldline=next(line for line in oldraw.decode().splitlines(True) if line.startswith('    preserved = '))
newline=oldline.replace("'unit_titles_unselected_full_notes_source_bindings_presentation_draft_status_preserved' if note_replacements", "('unselected_unit_titles_and_notes_source_bindings_presentation_draft_status_preserved' if title_changes else 'unit_titles_unselected_full_notes_source_bindings_presentation_draft_status_preserved') if note_replacements")
assert oldraw.decode().replace(oldline,newline).encode()==newraw
class Bridge:
    @staticmethod
    def need(value,reason):
        if not value: raise RuntimeError(reason)
    sha=staticmethod(lambda raw:hashlib.sha256(raw).hexdigest())
    canonical=staticmethod(lambda value:(json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode())
b=Bridge()
def functions(raw):
    tree=ast.parse(raw)
    names={'SLICES','strict_count','slice_config','scope_for','check_operation_scope','census'}
    selected=[n for n in tree.body if (isinstance(n,ast.FunctionDef) and n.name in names) or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SLICES' for t in n.targets))]
    env={'b':b,'copy':copy,'re':re}
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<synthetic-only>','exec'),env)
    return env
old,new=functions(oldraw),functions(newraw)
name='v06-586-601'
title={'path':'translation/en/units/SU-000586.json','pointer':'/chapter_title_en'}
for env in (old,new): env['SLICES'][name]['title_replacements']=[title]
scope=new['scope_for'](name)
notepath='translation/en/units/SU-000589.json'
before={path:{'chapter_title_en':'Original whole title','notes':['preserved unit note'],'status':'draft','source_unit_id':path,'presentation':{'mode':'unchanged'},
    'segments':[{'en':'Original English '+str(i),'source_ids':['source-'+str(i)],'target_id':'T'+str(i)} for i in range(43 if path==notepath else 1)]} for path in scope}
before[scope[0]]['segments'][0]['notes']='Retained unselected complete note'
before[notepath]['segments'][42]['notes']='Complete before note ending'
after=copy.deepcopy(before)
after[title['path']]['chapter_title_en']='Accepted whole title'
after[notepath]['segments'][42]['notes']='Complete after note ending'
after[notepath]['segments'][42]['en']='Accepted English paragraph'
def op(path,pointer,kind,left,right):
    return {'path':path,'pointer':pointer,'field_kind':kind,'operation':'replace','before_present':True,'after_present':True,'before_sha256':b.sha(left.encode()),'after_sha256':b.sha(right.encode())}
ops=[op(title['path'],title['pointer'],'chapter_title_en',before[title['path']]['chapter_title_en'],after[title['path']]['chapter_title_en']),
     op(notepath,'/segments/42/notes','notes',before[notepath]['segments'][42]['notes'],after[notepath]['segments'][42]['notes']),
     op(notepath,'/segments/42/en','en',before[notepath]['segments'][42]['en'],after[notepath]['segments'][42]['en'])]
contract={'slice':name,'scope_units':scope,'scope_paragraphs':58,'en_changes':1,'title_changes':1,'notes_additions':0,'note_replacements':1,'accepted_note_replacements':new['SLICES'][name]['note_replacements'],
          'changed_unit_files':2,'preserved_missing_segment_notes':56,'preserved_present_segment_notes':1}
with mock.patch('builtins.open',side_effect=AssertionError('unexpected file I/O')),mock.patch.object(pathlib.Path,'read_bytes',side_effect=AssertionError('unexpected read')),mock.patch.object(pathlib.Path,'write_bytes',side_effect=AssertionError('unexpected write')):
    prior=old['census'](before,after,ops,contract)
    proof=new['census'](before,after,ops,contract)
expected='unselected_unit_titles_and_notes_source_bindings_presentation_draft_status_preserved'
wrong='unit_titles_unselected_full_notes_source_bindings_presentation_draft_status_preserved'
assert proof.get(expected) is True and wrong not in proof and prior.pop(wrong) is True
assert {k:v for k,v in proof.items() if k!=expected}==prior
assert (proof['en_changes'],proof['title_changes'],proof['notes_additions'],proof['note_replacements'])==(1,1,0,1)
assert proof['original_present_segment_notes']==2
result={'status':'PASS_ONE_AFFECTED_SYNTHETIC_COMBINATION','source_diff':'only preserved-label expression changes; exact byte replacement asserted',
        'one_combination':{'en_replacements':1,'title_replacements':1,'note_replacements':1,'note_additions':0,'new_proof':proof,'all_other_proof_values_equal_v1':True},
        'input_files':inputs,'input_file_count':len(inputs),'input_bytes':sum(r['bytes'] for r in inputs),'elapsed_seconds':round(time.perf_counter()-start,6),
        'source_net_bytes':len(newraw)-len(oldraw),'real_unit_source_P_C_A_reads':0,'project_module_imports':0,'real_reader_prepare_QA_install_native_cold_Git_calls':0,
        'old_32_or_8_or_legacy_tests_rerun':False,'actual_scope_config_changed':False}
pathlib.Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
