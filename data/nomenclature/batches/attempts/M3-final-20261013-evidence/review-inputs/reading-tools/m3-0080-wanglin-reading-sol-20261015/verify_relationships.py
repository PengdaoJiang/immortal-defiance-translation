"""Additional exact-copy/interface checks; no literary judgments."""
import sys
sys.dont_write_bytecode=True
import hashlib,json,copy
from pathlib import Path
from task_scopes import CONFIG,ROOT,JOB,walk

def sha(b):return hashlib.sha256(b).hexdigest().upper()
def at(v,p):
    if not p:return v
    for k in p.lstrip('/').split('/'):
        k=k.replace('~1','/').replace('~0','~');v=v[int(k)] if isinstance(v,list) else v[k]
    return v

def run():
    report={}
    for scope,c in CONFIG.items():
        p=json.loads((ROOT/c['directory']/'producer.json').read_bytes())
        attachments=p['attachments'];latest={Path(x['candidate_local_path']).name:x for x in attachments}
        def obj(name):
            q=ROOT/latest[name]['candidate_local_path'];b=q.read_bytes()
            assert sha(b)==latest[name]['sha256'] and len(b)==latest[name]['bytes']
            return [json.loads(x) for x in b.decode('utf-8-sig').splitlines() if x] if q.suffix=='.jsonl' else json.loads(b)
        for a in attachments:
            b=(ROOT/a['candidate_local_path']).read_bytes();assert sha(b)==a['sha256'] and len(b)==a['bytes']
        current=obj('actual-use-current.jsonl');handoffs=obj('exact-P-scope-handoffs.jsonl')
        if scope=='0080':
            src=p['actual_prior_adjudication_inheritance']['prior_P'];old=json.loads((ROOT/src['path']).read_bytes())
            assert sha((ROOT/src['path']).read_bytes())==src['sha256']
            changed={'NOM-000951','NOM-001847','NOM-002266','NOM-003061','NOM-003272'}
            olditems={x['item_id']:x for x in old['item_records']}
            assert sum(x==olditems[x['item_id']] for x in p['item_records'])==275
            assert {x['item_id'] for x in p['item_records'] if x!=olditems[x['item_id']]}==changed
            inherited=obj('actual-A-inheritance.json')
            arows=json.loads((ROOT/inherited['actual_A']['path']).read_bytes())['item_adjudications']
            assert inherited['full_item_dispositions']==arows
            uses=obj('0080-rework-nine-current-uses.jsonl')
            for use,carrier in zip(uses,current[-9:]):
                payload=carrier['current_projection']['payload']
                assert payload['current_use_record']==use['after']
                assert payload['historical_G_record']==use['before']
                assert payload['exact_original_P_speaker_action_condition']==use['exact_original_P_speaker_action_condition']
                assert use['after']['local_english_adaptation']=='Xu Yun'
                assert carrier['current_projection']['selected_english_main']=='Sun Yun'
            before=next(x for x in attachments if x['candidate_local_path'].endswith('/actual-use-current.jsonl'))
            assert (ROOT/latest['actual-use-current.jsonl']['candidate_local_path']).read_bytes().startswith((ROOT/before['candidate_local_path']).read_bytes())
            report[scope]={'275_records_literal':True,'five_exact_changed_items':sorted(changed),
                'actual_A_full_280_dispositions_literal':True,'nine_full_before_after_voice_condition_carriers_literal':True,
                'Sun_Yun_main_and_Xu_Yun_local_fields_both_retained':True,'old_current_file_byte_prefix_retained':True}
        else:
            aliases=obj('wanglin-five-alias-return.jsonl');copies=obj('wanglin-exact-alias-handoff-copy-operations.jsonl')
            byhandoff={x['item_id']:x for x in handoffs}
            for op in aliases:assert at(p,op['pointer'])==op['after']
            for op in copies:
                h=byhandoff[op['handoff_item_id']];assert at(h,op['json_pointer'])==op['after']
                history=h['historical_alias_array_before_five_exact_P_returns']
                assert next(x for x in history if x['alias_id']==op['alias_id'])['en_alias']==op['before']
            representations=obj('current-effective-representations.jsonl');assert len(representations)==1
            e=representations[0];conditions=obj('complete-package-condition-carriers.jsonl')
            assert conditions[3]==e['proper_representation_full_unchanged_condition_record']
            assert conditions[4]['current_effective_representation']==e
            assert e['proper_representation_condition_record_1_based']==4 and e['misplaced_condition_record_1_based']==1
            bg=e['full_BG_delta'];original=e['sources'][0]['full_locked_payload'];amended=e['sources'][0]['complete_BG_amended_payload']
            expected=copy.deepcopy(original);parts=bg['edits'][0]['selector']['pointer'].strip('/').split('/')
            parent=expected
            for k in parts[:-1]:parent=parent[int(k)] if isinstance(parent,list) else parent[k]
            assert parent[parts[-1]]==bg['edits'][0]['old'];parent[parts[-1]]=bg['edits'][0]['new']
            assert expected==amended
            oldprose=e['sources'][1]['full_locked_prose_utf8'];newprose=e['sources'][1]['complete_BG_amended_prose_utf8']
            assert oldprose.count(bg['edits'][1]['old'])==1
            assert oldprose.replace(bg['edits'][1]['old'],bg['edits'][1]['new'])==newprose
            assert current[25]['current_projection']['payload']['effective_use_after']['referent']==bg['edits'][0]['new']
            curmap=json.loads(conditions[0]['current_content_utf8'])
            null_limits=[(ptr,v) for ptr,v in walk(curmap) if v is None or v is False]
            assert null_limits
            assert conditions[0]['current_interface_identity']['do_not_delete_carrier'] is True
            report[scope]={'five_alias_current_values_literal':True,'70_current_same_ID_copies_and_history_literal':True,
                'condition4_original_and_condition5_full_current_representation_literal':True,
                'BG_two_exact_edits_are_the_only_AX_amendments':True,'current_benefactor_referent_equals_BG':True,
                'extra_MEAS_current_map_null_false_values_retained':len(null_limits),
                'condition1_explicit_interface_identity_retained':True}
    return report

if __name__=='__main__':
    report=run()
    if '--report' in sys.argv:
        assert not (JOB/'output-locks.json').exists()
        (JOB/'relationship-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
