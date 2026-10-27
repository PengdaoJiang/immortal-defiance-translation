"""Read-only display of exact candidate fields; no linguistic classification."""
import json,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
BASE=ROOT/'build/native-construction/m3-final-combination-astra-20261013'
H=json.loads((BASE/'handoff-names-places-v8-20261013.json').read_text('utf-8'))
pkg=sys.argv[2].upper(); b=next(x for x in H['stable_packages'] if x['batch_id'].endswith('-'+pkg))
pp=ROOT/b.get('latest_producer_path',b['producer_path']); obj=json.loads(pp.read_text('utf-8')); folder=pp.with_suffix('').with_suffix('')
folder=pp.parent/pp.name.removesuffix('.producer.json')
def rows(fn): return [json.loads(x) for x in (folder/fn).read_text('utf-8').splitlines()]
def emit(x):print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
meta={'source_critical_sha256','source_map_path','source_map_line','representation_lineage','source_record','candidate_status','predecessor_english_surface','source_unit_id','source_use_id','paragraph_id','source_kind','selected_rendering_id','source_record_key','source_sha256','path','sha256','line','task_id'}
if pkg=='FORMATIONS': meta.update({'ref','anchor','positions_zero_based'})
if pkg=='PLACES': meta.update({'source_anchor','source_file','line_1_based','span'})
def semantic(x):
    if isinstance(x,dict):
        return {k:semantic(v) for k,v in x.items() if k not in meta and k not in ('start','end')}
    if isinstance(x,list):return [semantic(v) for v in x]
    return x
mode=sys.argv[1]
if mode=='overview':
    emit({'package':pkg,'producer_path':str(pp),'sha256':hashlib.sha256(pp.read_bytes()).hexdigest().upper(),'subject':obj['subject_sha256'],'manifest':obj['input_manifest_sha256']})
    for a in obj['attachments']:
        p=ROOT/a['candidate_local_path'];assert hashlib.sha256(p.read_bytes()).hexdigest().upper()==a['sha256'];emit({'file':p.name,'bytes':a['bytes'],'lines':len(p.read_text('utf-8').splitlines())})
    for n,r in enumerate(rows('complete-package-condition-carriers.jsonl'),1):emit({'condition_record':n,'source':r.get('source'),'keys':list(r),'chars':len(r.get('content_utf8_exact',''))})
elif mode=='uses':
    groups={}
    for n,r in enumerate(rows('actual-use-current.jsonl'),1):
        c=r['current_projection']; p=c['payload']; p=p.get('after',p)
        z=semantic(p); key=json.dumps(z,sort_keys=True,ensure_ascii=False)
        groups.setdefault(key,{'lines':[],'anchors':[],'payload':z})['lines'].append(n)
        groups[key]['anchors'].append(p.get('paragraph_id',p.get('source_use_id','')) if isinstance(p,dict) else '')
    gs=list(groups.values());print('TOTAL GROUPS',len(gs))
    start=int(sys.argv[3]);count=int(sys.argv[4])
    def flat(x,p=''):
        if isinstance(x,dict) and x:
            for k,v in x.items():yield from flat(v,p+'/'+k)
        elif isinstance(x,list) and x:
            for k,v in enumerate(x):yield from flat(v,p+'/'+str(k))
        else:yield p,x
    previous={}
    for i,g in enumerate(gs,1):
        item=g['payload'].get('item_id','') if isinstance(g['payload'],dict) else '[complete-list]'; now=dict(flat(g['payload'])); old=previous.get(item,{})
        diff={k:v for k,v in now.items() if k not in old or old[k]!=v}; removed=[k for k in old if k not in now]
        if start<=i<start+count:emit({'group':i,'item':item,'count':len(g['lines']),'first_line':g['lines'][0],'first_anchor':g['anchors'][0],'delta_from_previous_group_for_same_item':diff,'removed_paths':removed})
        previous[item]=now
elif mode=='conditions':
    r=rows('complete-package-condition-carriers.jsonl')[int(sys.argv[3])-1];text=r.get('current_content_utf8',r.get('effective_content_utf8',r.get('content_utf8_exact','')))
    start=int(sys.argv[4]);count=int(sys.argv[5]);ls=text.splitlines();print('TOTAL LINES',len(ls))
    for i,l in enumerate(ls[start-1:start-1+count],start):print(f'{i}: {l}')
elif mode=='heads':
    start=int(sys.argv[3]);count=int(sys.argv[4])
    for i,x in enumerate(obj['item_records'][start-1:start-1+count],start):
        p=x['exact_current_projection'];sel=p['selection'];rend=[r for r in p['rendering_candidates'] if r['rendering_id']==x['selected_rendering_id']]
        emit({'index_1_based':i,'id':x['item_id'],'chinese':p['item']['zh_form'],'selected':sel,'REND':rend,'NAME':p['name_analysis'],'promotion':p['promotion'],'n2':x['n2_correspondence'],'effective_chain':x['effective_inherited_literary_chain']})
elif mode=='file':
    rs=rows(sys.argv[3]);start=int(sys.argv[4]);count=int(sys.argv[5]);print('TOTAL RECORDS',len(rs))
    for i,r in enumerate(rs[start-1:start-1+count],start):emit({'line':i,'record':r})
