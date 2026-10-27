"""The unique mechanical M3 combination outlet; exact locked P deltas only.

Produces an independently versioned candidate, never formal files or receipts.
Later scope additions use the frozen predecessor, not a replay of old writers.
"""
from __future__ import annotations
import argparse
import copy
import csv
import hashlib
import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from prepare_use_association import sha, sha_bytes, js, jl, tsv, save, savejl, rel, verify, pointer

ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).resolve().parent
V2=ROOT/'build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output-final'
FS=ROOT/'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
USE=WORK/'use-association-v1'
CP=ROOT/'build/native-construction/m3-p-culture-techniques-20261013'
SP=ROOT/'build/native-construction/m3-p-species-artifacts-20261013'
CHECKS=[(CP/'final-candidate-check-20261013/output-locks.json','C66457B858766C699A7A9F31366FA0B8D931226B557B2165BE97F855195EE0C8'),(SP/'final-candidate-check-20261013/output-locks.json','696DF73C15CCDE6D8B1327525AFD0B875B9BD2005F393EB5B1EE7CC5AD38B120'),(SP/'lifecycle-successor-clarification-20261013/output-locks.json','DA912A6F5A61356491AC17C80D14A0C57EA93E12AA7BE0F7C2F32E59E1638096')]
TABLE_KEYS={'nomenclature/items.tsv':'item_id','nomenclature/rendering-candidates.tsv':'rendering_id','nomenclature/english-main-selections.tsv':'item_id','nomenclature/name-analysis.tsv':'name_analysis_id','nomenclature/forms.tsv':'form_id','nomenclature/english-precedents.tsv':'precedent_id','termbase/terms.tsv':'term_id','termbase/entities.tsv':'entity_id','termbase/aliases.tsv':'alias_id','termbase/term-variants.tsv':'term_variant_id','research/sources.tsv':'source_id'}
TASK='/root/m3_final_combination_astra'

def write_tsv(p,cols,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
def load_table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f,delimiter='\t');return list(r.fieldnames),list(r)
def exact(row,field,before,after,basis,ledger):
    before='' if before is None else str(before);after='' if after is None else str(after)
    assert row[field] in (before,after),(basis,field,row[field],before,after)
    state='already-equal' if row[field]==after else 'applied'
    if before!=after:ledger.append({'field':field,'before':row[field],'after':after,'outcome':state,**basis})
    row[field]=after

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='culture-species-v3');ap.add_argument('--allow-historical-shortlist',action='store_true');a=ap.parse_args()
    out=WORK/a.output
    if out.exists():raise SystemExit('Preserve prior output; select a new version')
    if not a.allow_historical_shortlist:raise SystemExit('Nine historical REND lifecycle representation must be confirmed by root before this materialization')
    locks=[verify(V2/'output-locks.json','E56B1D733DE9950AB2EE10BA929390CF499A7577C26AB60CCE30737CF9AD1125'),verify(USE/'output-locks.json','01A6208DD84735C46101449A80F73C9BA1AA711B13BC9398C87F7349EEB97312')]+[verify(p,h) for p,h in CHECKS]
    dest=out/'candidate-root';shutil.copytree(V2/'candidate-root',dest)
    for p in (SP/'lifecycle-successor-clarification-20261013').iterdir():
        if p.is_file():
            target=out/'installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/lifecycle-successor-clarification'/p.name
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
    # Retain the already allocated global outlet and 54 receipt reservations unchanged.
    shutil.copyfile(V2/'receipt-id-reservations.tsv',out/'receipt-id-reservations.tsv')
    shutil.copyfile(V2.parent.parent/'id-allocation-candidate.tsv',out/'inherited-id-allocation-candidate.tsv')
    data={k:load_table(dest/k) for k in TABLE_KEYS};idx={k:{r[TABLE_KEYS[k]]:r for r in v[1]} for k,v in data.items()}
    ledger=[];hist=[];succ=[]
    def delta(d,source,line):
        table=d['table'];keys=d.get('row_key') or d.get('key') or {d.get('key_field'):d.get('key_value')}
        assert table in idx,table
        rowid=keys.get(TABLE_KEYS[table]);assert rowid in idx[table],(table,keys)
        exact(idx[table][rowid],d['field'],d['before'],d['after'],{'table':table,'row_key':{TABLE_KEYS[table]:rowid},'item_id':d.get('item_id'),'source_path':rel(source),'source_sha256':sha(source),'source_record_number':line,'producer_task_id':d.get('producer_task_id')},ledger)
    cfile=CP/'final-candidate-check-20261013/exact-required-carrier-repairs.jsonl'
    for n,d in enumerate(jl(cfile),1):delta(d,cfile,n)
    sfile=SP/'final-candidate-check-20261013/owner-field-recommendations.jsonl'
    for n,d in enumerate(jl(sfile),1):delta(d,sfile,n)
    reqfile=SP/'final-candidate-check-20261013/selected-rendering-successor-requirements.json'
    requirements=js(reqfile)['records']
    assert len(requirements)==9
    old_res=tsv(out/'inherited-id-allocation-candidate.tsv')
    allocated={r['standard_id'] for r in old_res if r['id_type']=='REND'}|set(idx['nomenclature/rendering-candidates.tsv'])
    assert max(int(x.split('-')[1]) for x in allocated)==6976
    selections=idx['nomenclature/english-main-selections.tsv'];renders=idx['nomenclature/rendering-candidates.tsv']
    for seq,d in enumerate(requirements,6977):
        item=d['item_id'];old_id=d['current_selected_REND'];new_id=f'REND-{seq:06d}'
        assert selections[item]['rendering_id']==old_id and new_id not in allocated
        old=renders[old_id];hist.append(copy.deepcopy(old))
        # Only the lifecycle flag changes in the live historical candidate. Original row is archived exactly.
        exact(old,'status',old['status'],'shortlisted',{'table':'nomenclature/rendering-candidates.tsv','row_key':{'rendering_id':old_id},'item_id':item,'source_path':rel(reqfile),'source_sha256':sha(reqfile),'reason':'preserved historical non-current candidate; not literary rejection'},ledger)
        new={k:'' for k in data['nomenclature/rendering-candidates.tsv'][0]}
        new.update(rendering_id=new_id,item_id=item,english_form=d['english_form'],strategy=d['required_strategy'],status='approved',notes='Current successor of '+old_id+'; exact effective BA/BF/0079 chain and same-P final-candidate-check are attached. Candidate subject only; no current review receipt exists.')
        data['nomenclature/rendering-candidates.tsv'][1].append(new);renders[new_id]=new
        exact(selections[item],'rendering_id',old_id,new_id,{'table':'nomenclature/english-main-selections.tsv','row_key':{'item_id':item},'item_id':item,'source_path':rel(reqfile),'source_sha256':sha(reqfile)},ledger)
        succ.append({'item_id':item,'old_rendering_id':old_id,'successor_rendering_id':new_id,'english_form':d['english_form'],'strategy':d['required_strategy'],'allocation_status':'candidate-only reservation by unique outlet','mechanical_task_id':TASK,'producer_task_id':d['producer_task_id'],'requirement_source':rel(reqfile),'requirement_sha256':sha(reqfile)})
    sfile=SP/'final-candidate-check-20261013/strategy-recommendations.jsonl'
    for n,d in enumerate(jl(sfile),1):
        target=selections[d['item_id']]['rendering_id'];row=renders[target]
        exact(row,'strategy',d['before'],d['after'],{'table':'nomenclature/rendering-candidates.tsv','row_key':{'rendering_id':target},'item_id':d['item_id'],'source_path':rel(sfile),'source_sha256':sha(sfile),'source_record_number':n,'producer_task_id':d['producer_task_id']},ledger)
        # English-only NAME consistency. Chinese NAME literals/notes stay exact.
        for name in data['nomenclature/name-analysis.tsv'][1]:
            if name['item_id']==d['item_id']:
                exact(name,'recommended_strategy',name['recommended_strategy'],d['after'],{'table':'nomenclature/name-analysis.tsv','row_key':{'name_analysis_id':name['name_analysis_id']},'item_id':d['item_id'],'source_path':rel(sfile),'source_sha256':sha(sfile),'source_record_number':n,'producer_task_id':d['producer_task_id'],'reason':'same-P exact English typed strategy applied to existing NAME counterpart; no Chinese change'},ledger)
    condfile=dest/'materialization/conditional-forms-and-local-limits.jsonl';conds=jl(condfile);condmap={r['item_id']:r for r in conds}
    missing=SP/'final-candidate-check-20261013/missing-current-condition.jsonl'
    for d in jl(missing):
        assert d['key']['item_id'] not in condmap
        conds.append(d['after']);condmap[d['key']['item_id']]=d['after']
    savejl(condfile,conds)
    # Retain the canonical raw evidence and separately apply explicitly P-selected current heads.
    shutil.copytree(USE/'raw',dest/'materialization/raw-use')
    current=jl(USE/'current/actual-use-payloads.jsonl');assoc=jl(USE/'source-association-index.jsonl')
    raw_lines=(USE/'raw/actual-use-payloads.jsonl').read_bytes().splitlines()
    projections=jl(USE/'applied-current-projection-deltas.jsonl')
    changed_heads={d['item_id']:d for d in jl(cfile) if d['table']=='nomenclature/english-main-selections.tsv' and d['field']=='english_main'}
    for n,record in enumerate(current,1):
        targets=[]
        if record.get('item_id') in changed_heads:targets.append(('/selected_english_main',changed_heads[record['item_id']]))
        ids=record.get('associated_item_ids',[]);heads=record.get('associated_english_mains',[])
        for i,item in enumerate(ids):
            if item in changed_heads:
                assert len(ids)==len(heads),(n,'associated arrays differ; do not guess')
                targets.append((f'/associated_english_mains/{i}',changed_heads[item]))
        for ptr,d in targets:
            obj,k=pointer(record,ptr)
            assert obj[k] in (d['before'],d['after']),(n,ptr,obj[k],d['before'],d['after'])
            if obj[k]==d['after']:continue
            projections.append({'item_id':d['item_id'],'line_1_based':n,'json_pointer':ptr,'before':obj[k],'after':d['after'],'record_sha256':sha_bytes(raw_lines[n-1]),'source_tuple':assoc[n-1]['source_tuple'],'producer_task_id':d['producer_task_id'],'basis_source':rel(cfile),'basis_sha256':sha(cfile),'scope':'current projection only by existing structural item association; raw and historical payload untouched'})
            obj[k]=d['after']
        # ID forwarding belongs only to the current top-level rendering projection, not historical payload.
        smap={r['old_rendering_id']:r for r in succ}
        if record.get('standard_rendering_id') in smap:
            d=smap[record['standard_rendering_id']]
            assert d['item_id']==record.get('item_id')
            before=record['standard_rendering_id'];record['standard_rendering_id']=d['successor_rendering_id']
            projections.append({'item_id':d['item_id'],'line_1_based':n,'json_pointer':'/standard_rendering_id','before':before,'after':d['successor_rendering_id'],'record_sha256':sha_bytes(raw_lines[n-1]),'scope':'unique outlet current REND successor pointer only; old raw row preserved'})
        for i,rid in enumerate(record.get('associated_rendering_ids',[])):
            if rid in smap:
                d=smap[rid];assert len(record['associated_rendering_ids'])==len(ids) and ids[i]==d['item_id']
                record['associated_rendering_ids'][i]=d['successor_rendering_id']
                projections.append({'item_id':d['item_id'],'line_1_based':n,'json_pointer':f'/associated_rendering_ids/{i}','before':rid,'after':d['successor_rendering_id'],'record_sha256':sha_bytes(raw_lines[n-1]),'scope':'unique outlet current REND successor pointer only; old raw row preserved'})
    savejl(dest/'materialization/current-use-payloads.jsonl',current)
    savejl(dest/'materialization/current-use-projection-deltas.jsonl',projections)
    shutil.copyfile(USE/'source-association-index.jsonl',dest/'materialization/source-association-index.jsonl')
    # NAME.notes and all Chinese NAME fields must remain byte-for-byte string-equal.
    base_names={r['name_analysis_id']:r for r in tsv(V2/'candidate-root/nomenclature/name-analysis.tsv')}
    for r in data['nomenclature/name-analysis.tsv'][1]:
        b=base_names[r['name_analysis_id']]
        assert all(r[k]==b[k] for k in r if k not in {'pinyin_form','recommended_strategy','status'}),r['name_analysis_id']
    for table,(cols,rows) in data.items():write_tsv(dest/table,cols,rows)
    write_tsv(dest/'nomenclature/history/nine-old-renderings-before-successors-20261013.tsv',data['nomenclature/rendering-candidates.tsv'][0],hist)
    save(dest/'nomenclature/history/nine-old-renderings-source-version-20261013.json',{'source_path':rel(V2/'candidate-root/nomenclature/rendering-candidates.tsv'),'source_sha256':sha(V2/'candidate-root/nomenclature/rendering-candidates.tsv'),'source_output_lock_sha256':'E56B1D733DE9950AB2EE10BA929390CF499A7577C26AB60CCE30737CF9AD1125','preserved_rendering_ids':[r['rendering_id'] for r in hist],'archive_tsv_sha256':sha(dest/'nomenclature/history/nine-old-renderings-before-successors-20261013.tsv'),'all_source_fields_preserved':True,'current_old_rows_change_only_status':True})
    savejl(out/'successor-id-allocation.jsonl',succ)
    savejl(out/'field-change-ledger.jsonl',ledger)
    save(out/'input-locks.json',{'mechanical_task_id':TASK,'locks':locks,'script_sha256':sha(Path(__file__))})
    save(out/'qa.json',{'scope':'culture954/species687 post-P repair; names/places not yet combined','status':'candidate for exact same-P final confirmation, not accepted','culture_exact_field_delta_count':len(jl(cfile)),'species_owner_delta_count':len(jl(SP/'final-candidate-check-20261013/owner-field-recommendations.jsonl')),'successor_rows':succ,'current_projection_delta_count':len(projections),'current_projection_record_count':len(current),'field_changes':len(ledger),'name_chinese_notes_preserved':True,'receipt_rows_created':0,'english_naming_complete':js(dest/'nomenclature/manifest.json')['english_naming_complete']})
    save(out/'output-locks.json',{'mechanical_task_id':TASK,'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]})
    print(json.dumps({'output':rel(out),'output_lock_sha256':sha(out/'output-locks.json')},ensure_ascii=False))

if __name__=='__main__':main()
