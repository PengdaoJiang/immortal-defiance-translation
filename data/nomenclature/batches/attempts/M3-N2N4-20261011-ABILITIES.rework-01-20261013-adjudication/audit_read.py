"""Read-only evidence display; only this job's display log is written."""
import json, sys, hashlib, re
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
BASE=ROOT/'data/nomenclature/batches/attempts'
PREFIX='M3-N2N4-20261011-ABILITIES'
OLD=BASE/(PREFIX+'.final-20261013.producer.json')
NEW=BASE/(PREFIX+'.rework-01-20261013.producer.json')
OA=BASE/(PREFIX+'.final-20261013-adjudication')
OC=BASE/(PREFIX+'.final-20261013-counter')
NC=BASE/(PREFIX+'.rework-01-20261013-counter')
PD=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/abilities-adjudication-rework-20261013'
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def rows(p):return [json.loads(s) for s in Path(p).read_text('utf-8-sig').splitlines() if s.strip()]
def leaves(x,p=''):
    if isinstance(x,dict):
        for k,v in x.items():yield from leaves(v,p+'/'+k)
    elif isinstance(x,list) and x:
        for i,v in enumerate(x):yield from leaves(v,p+'/'+str(i))
    else:yield p,x
def show(x):
    seen={}
    for p,v in leaves(x):
        s=json.dumps(v,ensure_ascii=False)
        if len(s)>80 and s in seen:print(p,'= EXACT SAME AS',seen[s])
        else: print(p,s);seen[s]=p
def log(p,scope):
    if (JOB/'output-locks.json').exists():raise RuntimeError('Frozen')
    with (JOB/'reading-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'path':Path(p).relative_to(ROOT).as_posix(),'sha256':sha(p),'displayed_scope':scope},ensure_ascii=False)+'\n')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='short':
        s,e=map(int,sys.argv[2:]);seen=set()
        for n,x in enumerate(read(OLD)['item_records']):
            out=[]
            for path,v in leaves(x):
                if not isinstance(v,str) or not v or len(v)>90 or v in seen:continue
                if re.search(r'path|sha|(^|_)id$|source_unit|anchor|task|receipt|status|state|type|strategy|category|date|script|language|scope|pinyin',path.split('/')[-1]):continue
                if re.match(r'^(?:[A-Fa-f0-9]{64}$|(?:NOM|TERM|REND|ENPR|ANL|SRC|RCP|SU)-|build/|data/|https?://|source-record)',v):continue
                seen.add(v);out.append((path,v))
            if out and s<=n<e:print(n,x['item_id'],json.dumps(out,ensure_ascii=False))
        log(OLD,{'short_semantic_values_zero_based':[s,e-1],'exact_global_deduplication':True})
    if mode=='a':
        s,e=map(int,sys.argv[2:]);p=OA/'adjudication.json'
        for i,r in enumerate(read(p)['item_adjudications'][s:e],s):
            print(i,json.dumps({k:v for k,v in r.items() if k not in ['item_subject_sha256','evidence_refs','scope','counter_opinion_disposition']},ensure_ascii=False))
        log(p,{'item_adjudications_zero_based':[s,e-1],'complete_substantive_reasons':True,'common_scope_and_opinion_and_refs_read_separately':True})
    elif mode=='p':
        s,e=map(int,sys.argv[2:]);p=OC/'producer-delta-reading.txt';chunks=p.read_text('utf-8').split('\n\n')
        print('\n\n'.join(chunks[s:e]));log(p,{'items_zero_based':[s,e-1],'lossless_templates':True})
    elif mode=='item':
        i=int(sys.argv[2]);show(read(NEW)['item_records'][i]);log(NEW,{'complete_item_record_zero_based':i})
    elif mode=='lines':
        p=ROOT/sys.argv[2];s=int(sys.argv[3]);ls=p.read_text('utf-8-sig').splitlines();e=int(sys.argv[4]) if len(sys.argv)>4 else len(ls)
        for i,l in enumerate(ls[s-1:e],s):print(str(i)+': '+l)
        log(p,{'lines':[s,min(e,len(ls))]})
    elif mode=='current':
        s,e=map(int,sys.argv[2:]);p=next(ROOT/a['candidate_local_path'] for a in read(NEW)['attachments'] if 'rework-01' in a['formal_target_path'] and a['formal_target_path'].endswith('/actual-use-current.jsonl'))
        for i,r in enumerate(rows(p)[s:e],s):print('RECORD',i);show(r)
        log(p,{'complete_records_zero_based':[s,e-1]})
    elif mode=='c':
        s,e=map(int,sys.argv[2:]);p=NC/'counter-review.json'
        for i,r in enumerate(read(p)['item_reviews'][s:e],s):print('ITEM',i);show(r)
        log(p,{'complete_item_reviews_zero_based':[s,e-1]})
