"""Read-only evidence navigation; output files, when requested, stay in this job.
Does not certify literary reading or replace novel_pipeline validation.
"""
from pathlib import Path
import csv, json, re, sys, hashlib
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
CU=ROOT/'build/cli-construction/m3-cultural-second-resume-20261007-cu/job-01'
BL=ROOT/'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-02'
BZ=ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-04'
def js(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def corpus():
    rows=[]
    for f in ['paragraphs','paratext']:
        for l in (ROOT/f'build/manifests/{f}.jsonl').open(encoding='utf-8-sig'):
            x=json.loads(l);rows.append((x['source_line'],x['paragraph_id'],x['zh_critical']))
    for l in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8-sig'):
        x=json.loads(l);rows.append((x['source_line_start'],x['source_unit_id']+'#heading',x['heading_critical']))
    return sorted(rows)
def index():return list(csv.DictReader((CU/'item-index.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
def display(rows):
    for _,a,t in rows:print(a,t)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='span':
        wanted=[]
        for spec in sys.argv[2:]:
            u,rg=spec.split(':');a,b=map(int,rg.split('-'));wanted.append((f'SU-{int(u):06d}-P',a,b))
        display([x for x in corpus() if any(x[1].startswith(u) and a<=int(x[1].split('-P')[1])<=b for u,a,b in wanted)])
    elif mode=='query':
        q=sys.argv[2]; a,b=map(int,sys.argv[3:5]);rows=[x for x in corpus() if re.search(q,x[2])];display(rows[a:b]);print('TOTAL',len(rows),'SLICE',a,min(b,len(rows)))
    elif mode=='item-anchors':
        a,b=map(int,sys.argv[2:4]); ix={x[1]:x for x in corpus()}
        for row in index()[a:b]:
            print('\nITEM',row['item_id'],row['zh_form']);print(row['choice_text']);print('OVERRIDE',row['current_override']);print('USE',row['use_locator'])
            display([ix[row['source_anchor']]])
    elif mode=='inputs':
        a,b=map(int,sys.argv[2:4]);s=js(BL/'scope-inputs.json')
        for x in s['items'][a:b]:
            print(x['item_id'],x['zh_form'],x['notes'])
            selected=set()
            for g in s['screening_groups']:
                if x['item_id'] in g.get('item_ids',[]) or 'item:'+x['item_id'] in g['input_ids']:
                    selected.update(g['required_claim_ids']);print('SCREEN',g['group_id'],g['mode'],g.get('rationale',''),g.get('limits',''))
            for g in s['origins']:
                if g['item_id']==x['item_id'] and g['claim_id'] in selected:print('CLAIM',g['claim_id'],g['source_id'],g['claim_text'],g['locator'])
    elif mode=='hashes':
        h=js(CU/'handoff-locks.json');checks=[]
        for base,seq in [(CU,h['outputs']),(ROOT,js(CU/'input-locks.json')['inputs'])]:
            for x in seq:
                p=base/x['path'];got=sha(p);checks.append({'path':p.relative_to(ROOT).as_posix(),'expected_sha256':x['sha256'],'observed_sha256':got,'matches':got==x['sha256']})
        print(json.dumps(checks,ensure_ascii=False,indent=2))
