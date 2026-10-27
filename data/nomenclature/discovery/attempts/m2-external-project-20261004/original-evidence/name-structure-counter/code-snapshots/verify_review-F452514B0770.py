"""Read-only source verification; writes only review artifacts in this job.

This checks exact evidence links, not literary acceptance. Run with Python 3.
"""
import collections
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/resume-m2-name-structure-carryover-20261004-e/job-01'
LOCKS = {
    'handoff.md': 'E442145E415D8FFDF61D7BCAE7CCEB8CCDB552E02CC5F4B1C9A5CB867753F07F',
    'carryover.json': 'A56F410F5B8793C30072F05C2A32D90933CE7B6F0AB4C4097A60B158B3A2D6CF',
    'payload/name-analysis.append.tsv': '3E1BB9D287E5274C0628F8DEF749B4E6A30ACF5EBF56EEE07708665724023500',
}
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def canonical(v): return sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def read_json(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def table(p): return list(csv.DictReader(io.StringIO(p.read_text(encoding='utf-8-sig')),delimiter='\t'))
CHECK_ONLY='--check' in sys.argv
def emit_bytes(p,b):
    if CHECK_ONLY:
        assert p.read_bytes()==b, f'reproduction differs: {p.name}'
    else:
        p.write_bytes(b)
def write_json(p, v): emit_bytes(p,(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))

def main():
    checks=collections.Counter(); errors=[]; references=[]; cache={}; lines={}
    def check(ok, kind, detail):
        checks[kind]+=1
        if not ok: errors.append({'check':kind,'detail':detail})
    def source(path):
        if path not in cache: cache[path]=(ROOT/path).read_bytes()
        return cache[path]
    def filecheck(path, expected, origin):
        observed=sha(source(path));check(observed==expected,'file_hash',origin)
        references.append({'path':path,'sha256':observed,'claimed_sha256':expected})
    def linecheck(path, number, expected, origin):
        if path not in lines: lines[path]=source(path).splitlines()
        raw=lines[path][number-1]
        check(sha(raw)==expected,'exact_line_hash',origin)
        return raw
    for path, expected in LOCKS.items():
        filecheck((PJOB/path).relative_to(ROOT).as_posix(),expected,path)
    data=read_json(PJOB/'carryover.json'); proposed=table(PJOB/'payload/name-analysis.append.tsv')
    inputs=data['inputs']
    for key, entry in inputs.items():
        if 'path' in entry: filecheck(entry['path'],entry['sha256'],key)
    current=table(ROOT/inputs['items']['path']); names=table(ROOT/inputs['candidate_name_analysis']['path'])
    formal=table(ROOT/inputs['formal_name_analysis']['path'])
    receipts={x['receipt_id']:x for x in table(ROOT/inputs['receipts']['path'])}
    items={x['item_id']:x for x in current}; proposals={x['item_id']:x for x in proposed}
    kinds=set(data['scope']['active_name_kinds'])
    active={x['item_id'] for x in current if x['kind'] in kinds and x['research_status']!='deprecated'}
    active_names=collections.defaultdict(list)
    for row in names:
        if row['status']!='superseded': active_names[row['item_id']].append(row)
    gaps=active-active_names.keys()
    check(len(current)==3338 and len(names)==973,'inventory','current items/name rows')
    check(len(active)==772 and len(active-gaps)==449,'inventory','active/retained counts')
    check(len(gaps)==323 and gaps==proposals.keys(),'inventory','all missing structures and only them')
    check(all(len(active_names[x])==1 for x in active-gaps),'inventory','449 have exactly one active structure')
    check([x['name_analysis_id'] for x in proposed]==[f'NAME-{n:06}' for n in range(974,1297)],'inventory','new ID sequence')
    for held in data['scope']['retained_active_name_rows']:
        raw=linecheck(inputs['candidate_name_analysis']['path'],held['candidate_row_number'],held['candidate_raw_row_sha256'],held['name_analysis_id'])
        check(names[held['candidate_row_number']-2]['name_analysis_id']==held['name_analysis_id'],'retained_pointer',held['name_analysis_id'])
    batch_docs={}
    refreshed_docs={}
    for batch_id, chain in data['accepted_m2_n1_chains'].items():
        refreshed_path=f'data/nomenclature/batches/{batch_id}.m2-repair-20260828.producer.json'
        # This is the actual target of the final C ledger's record hash.
        # It is supplementary evidence, NOT an accepted receipt chain.
        filecheck(refreshed_path,sha(source(refreshed_path)),batch_id+'/refreshed-target-observed-lock')
        refreshed_docs[batch_id]=json.loads(source(refreshed_path).decode('utf-8-sig'))
        for role, info in chain['artifacts'].items():
            filecheck(info['path'],info['sha256'],batch_id+'/'+role)
            batch_docs[batch_id,role]=json.loads(source(info['path']).decode('utf-8-sig'))
        for role, rec in chain['receipts'].items():
            actual=receipts[rec['receipt_id']]
            check(all(actual[k]==v for k,v in rec.items()),'receipt_fields',batch_id+'/'+role)
        for role, prior in [('counter-reviewer','producer'),('adjudicator','counter-reviewer')]:
            rr=chain['receipts'][role];pp=chain['receipts'][prior]
            check(rr['review_of_receipt_id']==pp['receipt_id'] and rr['input_sha256']==pp['output_sha256'],'receipt_link',batch_id+'/'+role)
    extracted=[]; final_c_variations=[]
    for q in data['items']:
        ident=q['item_id']; new=q['projection']; item=items[ident]; pmeta=q['current_item']
        check(proposals[ident]==new,'payload_equals_mapping',ident)
        check(all(new[k]=='' for k in ['pinyin_form','recommended_strategy','review_receipt_id']) and new['status']=='proposed','proposal_controls',ident)
        linecheck(inputs['items']['path'],pmeta['row_number'],pmeta['raw_row_sha256'],ident)
        check(current[pmeta['row_number']-2]['item_id']==ident,'item_pointer',ident)
        check(all(item[k]==pmeta[k] for k in ['zh_form','kind','context_anchor','research_status']),'item_fields',ident)
        for old in q['predecessors']:
            for prefix,pathkey,numkey,hashkey,rows in [
                ('candidate','source_path','source_row_number','source_raw_row_sha256',names),
                ('formal','formal_version_path','formal_row_number','formal_raw_row_sha256',formal)]:
                linecheck(old[pathkey],old[numkey],old[hashkey],ident+'/'+prefix)
                actual=rows[old[numkey]-2]
                check(actual['name_analysis_id']==old['name_analysis_id'] and actual['item_id']==ident,'old_pointer',ident+'/'+prefix)
                check(all(actual[k]==v for k,v in old['chinese_source_fields'].items()),'old_chinese_fields',ident+'/'+prefix)
                check(actual['status']==old['historical_status'] and actual['review_receipt_id']==old['historical_review_receipt_id'],'old_status_pointer',ident+'/'+prefix)
            historic=receipts[old['historical_review_receipt_id']]
            check(all(historic[k]==v for k,v in old['historical_review_receipt'].items()),'old_receipt',ident)
        if len(q['predecessors'])==2:
            fields=['structure_type','surname_zh','given_name_zh','literal_elements','allusion_or_resonance','relationship_scope','disclosure_constraint']
            check(all(q['predecessors'][0]['chinese_source_fields'][k]==q['predecessors'][1]['chinese_source_fields'][k] for k in fields),'duplicate_chinese_pair',ident)
        for role, info in q['m2_n1_literary_ledgers'].items():
            raw=linecheck(info['path'],info['line_number'],info['raw_sha256'],ident+'/'+role)
            actual=json.loads(raw)
            check(actual['item_id']==ident and actual['batch_id']==info['batch_id'],'ledger_pointer',ident+'/'+role)
            check(all(actual[k]==v for k,v in info['fields'].items()),'ledger_fields',ident+'/'+role)
        refreshed_candidates=[v for v in refreshed_docs[q['accepted_m2_n1_batch_chain']['batch_id']]['item_records'] if v['item_id']==ident]
        check(len(refreshed_candidates)==1,'refreshed_record_unique',ident)
        refreshed=refreshed_candidates[0]
        check(canonical(refreshed)==q['m2_n1_literary_ledgers']['counter_review']['fields']['producer_record_sha256'],'final_C_target_record_hash',ident)
        pf=q['m2_n1_literary_ledgers']['producer']['fields']
        check(all(refreshed[k]==pf[k] for k in ['morphology','morphology_rationale','novel_sense','counterexamples','uncertainty_confidence']),'final_P_target_chinese_fields',ident)
        cf=q['m2_n1_literary_ledgers']['counter_review']['fields']
        expected_limit='保留 producer 已明示的不确定边缘：'+pf['uncertainty_confidence']+'；并继续排除“'+pf['counterexamples']+'”。若后续锚改变所指、词界或身份披露顺序，应重开而非由代码条件替代文学判断。'
        for field, differs in [('remaining_uncertainty',cf['remaining_uncertainty']!=expected_limit),
                ('counter_reading',pf['morphology'] not in cf['counter_reading'] or pf['novel_sense'] not in cf['counter_reading'])]:
            if differs: final_c_variations.append({'item_id':ident,'field':field,'C_text':cf[field],
                'source':q['m2_n1_literary_ledgers']['counter_review']['path'],
                'line_number':q['m2_n1_literary_ledgers']['counter_review']['line_number'],
                'raw_sha256':q['m2_n1_literary_ledgers']['counter_review']['raw_sha256']})
        batch=q['accepted_m2_n1_batch_chain']; batch_id=batch['batch_id']
        check(batch['receipts']==data['accepted_m2_n1_chains'][batch_id]['receipts'],'item_chain_receipts',ident)
        for role, info in batch['item_records'].items():
            actual=batch_docs[batch_id,role]
            for part in info['json_pointer'].lstrip('/').split('/'):
                actual=actual[int(part)] if isinstance(actual,list) else actual[part.replace('~1','/').replace('~0','~')]
            check(actual['item_id']==ident,'batch_json_pointer',ident+'/'+role)
            check(canonical(actual)==info['canonical_record_sha256'],'batch_record_hash',ident+'/'+role)
            check(all(actual[k]==v for k,v in info['key_judgment'].items()),'batch_key_judgment',ident+'/'+role)
        for fields in q.get('case_specific_adjudication',{}).get('source_files',[]):
            for role, info in fields.items(): filecheck(info['path'],info['sha256'],ident+'/'+role)
        extracted.append({'item_id':ident,'name_analysis_id':new['name_analysis_id'],'current_item':pmeta,
            'predecessors':[{k:v for k,v in old.items() if k not in ('historical_review_receipt','chinese_source_fields')} for old in q['predecessors']],
            'old_chinese_fields':[old['chinese_source_fields'] for old in q['predecessors']],
            'proposal':new,'declared_differences':q['projection_field_differences'],
            'ledger_pointers':{role:{k:v for k,v in info.items() if k!='fields'} for role,info in q['m2_n1_literary_ledgers'].items()},
            'batch_id':batch_id,'batch_pointers':{role:{k:v for k,v in info.items() if k!='key_judgment'} for role,info in batch['item_records'].items()}})
    for ident, roles in inputs['special_A_adjudications'].items():
        for key, info in roles.items():
            check(info==inputs[key],'special_source_dictionary',ident+'/'+key)
    first=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
    check(first['type']=='thread.started','runtime','first event type')
    check(first['thread_id']!='01a1048a-5e65-7763-a84f-b23d65093bdb','runtime','independent from P')
    write_json(JOB/'identity-witness.json',{'task_id':first['thread_id'],'source':'stdout.jsonl line 1','event':first,'event_sha256':sha((JOB/'stdout.jsonl').read_bytes().splitlines()[0])})
    unique={x['path']:x for x in references}
    write_json(JOB/'input-hashes.json',list(unique.values()))
    write_json(JOB/'verified-extract.json',extracted)
    write_json(JOB/'final-C-variations.json',final_c_variations)
    result={'task_id':first['thread_id'],'scope':{'items':3338,'old_name_rows':973,'active_name_items':772,'unchanged_not_literarily_reviewed':449,'proposals':323,'predecessors':sum(len(x['predecessors']) for x in data['items']),'batches':len(batch_docs)//3},'checks':dict(checks),'errors':errors,'note':'Exact matching does not decide literary meaning, inherit acceptance, or authorize assembly.'}
    write_json(JOB/'verification.json',result)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
