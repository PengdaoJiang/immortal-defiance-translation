"""Job-local representation preparation. Never writes formal tables or allocates IDs."""
from pathlib import Path
import csv, json, hashlib, sys, ast

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
BASE = ROOT / 'build/cli-construction/m3-effective-consumer-successor-20261011-ex/job-01/build'
CAND = BASE / 'candidate-combination'
READ = {}

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(p):
    p = Path(p); b = p.read_bytes()
    READ[str(p.relative_to(ROOT)).replace('\\','/')] = sha(b)
    return b.decode('utf-8-sig')
def table(p): return list(csv.DictReader(read(p).splitlines(), delimiter='\t'))
def jl(p): return [json.loads(s) for s in read(p).splitlines() if s.strip()]
def dump(p, x): p.write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def write_tsv(p, rows):
    with p.open('w', encoding='utf-8', newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)

def extract():
    assert not (OUT/'output-locks.json').exists(), 'Frozen output: use finalize.py verify; do not overwrite'
    for p, h in [(CAND/'output-locks.json','201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182'),(BASE/'output-locks.json','DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773')]:
        read(p); assert sha(p.read_bytes())==h
    for p in [ROOT/'AGENTS.md',ROOT/'data/nomenclature/schema.md',ROOT/'scripts/novel_pipeline.py',BASE/'handoff.md',BASE/'reconciliation-report.md'] : read(p)
    locked={str((CAND/r['path']).relative_to(ROOT)).replace('\\','/'):r['sha256'] for r in json.loads(read(CAND/'output-locks.json'))['files']}
    pending=table(CAND/'materialization/pending-term-fields.tsv')
    holds=table(CAND/'materialization/owner-category-holds.tsv')
    proj=table(CAND/'materialization/item-owner-projection-after.tsv')
    idmap=table(CAND/'materialization/local-to-standard-id-map.tsv')
    other=[r for r in proj if r['package']=='other' and not r['candidate_standard_owner_id']]
    assert len(pending)==521 and len(holds)==132 and len(other)==85
    ids={r['item_id'] for r in pending+other}; assert len(ids)==606
    indexes={}
    for name,f,key in [('items','nomenclature/items.tsv','item_id'),('terms','termbase/terms.tsv','term_id'),('selected','nomenclature/english-main-selections.tsv','item_id'),('local_terms','evidence/streams/EN03/local-term-owner-candidates.tsv','item_id')]:
        indexes[name]={r[key]:r for r in table(CAND/f)}
    for name,f in [('anchors','evidence/streams/EN03/current-source-anchor-bindings.jsonl'),('uses','evidence/streams/EN03/selected-rendering-uses.jsonl'),('full_selection','materialization/english-main-selections-with-source-payloads.jsonl')]:
        indexes[name]={r['item_id']:r for r in jl(CAND/f) if r['item_id'] in ids}
    for f in ['evidence/streams/EN03/other-local-afters.jsonl','evidence/streams/EN03/other-route-after.json','evidence/streams/EN03/culture-local-afters.json','evidence/streams/EN03/techniques-root-afters.json','evidence/streams/EN03/handoff.md','evidence/streams/EN03/input-output-locks.json']:read(CAND/f)
    records=[]
    for row in pending+other:
        i=row['item_id']; sel=indexes['selected'][i]; use=indexes['uses'][i]
        src=use['selection_source']; p=ROOT/src['path']; actual=read(p); assert sha(p.read_bytes())==src['sha256']
        assert actual.splitlines()[int(src['line'])-1]==src['line_text']
        a=ROOT/sel['effective_A_path']; read(a);assert sha(a.read_bytes())==sel['effective_A_sha256']
        record={'item_id':i,'scope':'existing-term' if 'term_id' in row else 'other-owner','pending_or_owner_input':row,'chinese_item':indexes['items'][i],'current_english_selection':sel,'source_anchor':indexes['anchors'][i],'existing_term':indexes['terms'][row['term_id']] if 'term_id' in row else None,'local_term_input':indexes['local_terms'].get(i),'effective_use_payload':use,'current_selection_full_payload':indexes['full_selection'][i]}
        records.append(record)
    for p,h in READ.items():
        if p in locked: assert h==locked[p],p
    with (OUT/'scoped-evidence.jsonl').open('w',encoding='utf-8') as f:
        for r in records:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
    dump(OUT/'input-locks.json',{'status':'read-only basis; not acceptance','files':[{'path':p,'sha256':h} for p,h in sorted(READ.items())]})
    print(json.dumps({'records':len(records),'source_files_verified':len(READ)},ensure_ascii=False))

def show(start,end,scope='existing-term'):
    rr=[r for r in jl(OUT/'scoped-evidence.jsonl') if r['scope']==scope][start:end]
    for r in rr:
        i=r['chinese_item'];u=r['effective_use_payload']; t=r['existing_term']
        print('\n'+(t['term_id'] if t else r['pending_or_owner_input']['local_or_existing_owner_ref'])+' '+i['item_id']+' '+i['zh_form']+' kind='+i['kind']+' category='+(t['category'] if t else '')+' EN='+r['current_english_selection']['english_main'])
        print('ZH: '+i['notes'])
        print('ANCHOR: '+r['source_anchor']['context_anchor']+' '+r['source_anchor']['zh_critical'])
        payload=u['package_specific_actual_use_payload']
        if 'P_selection_row' in payload:
            line=payload['P_selection_row']
            for d in payload.get('adopted_local_A_deltas',[]):
                if d['old'] in line: line=line.replace(d['old'],d['new'],1)
            print('P/A effective row: '+line)
            for d in payload.get('adopted_local_A_deltas',[]): print(d['operation_id']+': '+d['reason'])
        else: print('P/A: '+json.dumps(payload,ensure_ascii=False))

def compact(start,end,mode):
    rr=[r for r in jl(OUT/'scoped-evidence.jsonl') if r['scope']=='existing-term' and (mode!='holds' or not r['existing_term']['category'])][start:end]
    for r in rr:
        i=r['chinese_item'];u=r['effective_use_payload']; t=r['existing_term']; p=u['package_specific_actual_use_payload']
        print('\n'+t['term_id']+' '+i['item_id']+' '+i['zh_form']+' '+t['category'])
        print('ZH: '+i['notes'])
        if 'P_item_index_and_use_payload' in p:
            x=p['P_item_index_and_use_payload'];print('P: '+x['choice_text'])
            for k in ['current_override','current_usage']: print(k+': '+x[k])
        elif 'P_selection_row' in p: print('P: '+p['P_selection_row'])
        else: print('P/A: '+json.dumps(p,ensure_ascii=False))

def fixed(start,end):
    rr=[r for r in jl(OUT/'scoped-evidence.jsonl') if r['existing_term'] and r['existing_term']['category']][start:end]
    for r in rr:
        t=r['existing_term'];p=r['effective_use_payload']['package_specific_actual_use_payload']
        print('\n'+t['term_id']+' '+t['zh'])
        if 'effective_P_selection_row' in p:
            print(p['effective_P_selection_row']['source_row'])
            a=p['effective_A_disposition_row']
            print('A: '+a['disposition']+' '+a['effective_local_limit']+' '+a['inherited_parts']+' '+a['pending_or_installation_limit'])
        elif 'A_scope_and_use_dispositions' in p:
            for a in p['A_scope_and_use_dispositions']:
                for k in ['exact_effective_n3','exact_effective_clause','adjudication','reason','counter_opinion']:
                    if k in a:print(k+': '+(json.dumps(a[k],ensure_ascii=False) if isinstance(a[k],dict) else a[k]))
        else:print(json.dumps(p,ensure_ascii=False))

if __name__=='__main__':
    if len(sys.argv)==1:extract()
    elif sys.argv[1]=='show':show(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else 'existing-term')
    elif sys.argv[1]=='compact':compact(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
    elif sys.argv[1]=='fixed':fixed(int(sys.argv[2]),int(sys.argv[3]))
