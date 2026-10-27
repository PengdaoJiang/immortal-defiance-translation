"""Read-only C witness reader and mechanical lock check; no literary inference."""
import argparse, hashlib, json, pathlib, re
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).parent
P=ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06'
OLD=ROOT/'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-01'
D=json.loads((OLD/'input-selection.json').read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
p=argparse.ArgumentParser();p.add_argument('mode');p.add_argument('start',type=int,nargs='?',default=0);p.add_argument('stop',type=int,nargs='?',default=199);p.add_argument('--windows',default='');p.add_argument('--text',default='');a=p.parse_args()
if a.mode=='locks':
    h=json.loads((P/'handoff-locks.json').read_text(encoding='utf-8-sig'))
    out=[{'path':x['path'],'expected':x['sha256'],'actual':sha(ROOT/x['path']),'match':x['sha256']==sha(ROOT/x['path'])} for x in h['inputs']+h['outputs']]
    print(json.dumps({'handoff_sha256':sha(P/'handoff-locks.json'),'checked':len(out),'mismatches':[x for x in out if not x['match']]},ensure_ascii=False))
elif a.mode=='evidence':
    for n,i in enumerate(D['items'][a.start:a.stop],a.start):
        k=i['item_id']; print(n,k,i['zh_form'])
        for v in D['name_analysis']:
            if v['item_id']==k: print('NAME',json.dumps({s:v[s] for s in ('structure_type','surname_zh','given_name_zh','literal_elements','relationship_scope','disclosure_constraint')},ensure_ascii=False))
        for v in D['supported_chinese_claims']:
            if v['item_id']==k:
                keys=('claim_id','claim_text','locator') if v['source_id']=='SRC-LOCAL-CRITICAL' else ('claim_id','claim_text','source_id','locator','accessed_at')
                print('CLAIM',json.dumps({s:v[s] for s in keys},ensure_ascii=False))
                if v['source_id']!='SRC-LOCAL-CRITICAL':
                    print('LIMITS','；'.join(t for t in v['notes'].split('；') if re.search(r'(成员行|C限制|来源资格/限制|当地应用|来源限界)',t)))
elif a.mode in ('context','search'):
    qs=[]
    for f in ('paragraphs','paratext'):
        qs.extend(json.loads(l) for l in (ROOT/f'build/manifests/{f}.jsonl').open(encoding='utf-8'))
    qs.extend({'paragraph_id':q['source_unit_id']+'#heading','zh_critical':q['heading_critical']} for q in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8')))
    if a.mode=='context':
        want=set()
        for s in a.windows.split(','):
            u,b,e=map(int,re.fullmatch(r'(\d+):(\d+)-(\d+)',s).groups())
            want.update(f'SU-{u:06d}-P{v:04d}' for v in range(b,e+1))
        chosen=[q for q in qs if q['paragraph_id'] in want]
    else: chosen=[q for q in qs if re.search(a.text,q['zh_critical'])][a.start:a.stop]
    print('RETURNED',len(chosen))
    for q in chosen: print(q['paragraph_id'],q['zh_critical'])
