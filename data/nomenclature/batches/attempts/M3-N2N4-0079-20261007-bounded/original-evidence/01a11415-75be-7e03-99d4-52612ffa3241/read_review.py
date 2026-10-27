"""Read-only display and hash audit for this bounded C; no assembly or source edits."""
from pathlib import Path
import json, hashlib, sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
D = ROOT/'build/cli-construction/m3-0079-literary-resume-20261007-d/job-01'
W = ROOT/'build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01'
R = ROOT/'build/cli-construction/m3-0079-literary-counter-20261006-r/job-01'
S = ROOT/'build/cli-construction/root-m3-read-source-20261007-a/build/manifests'
def js(path): return json.loads(path.read_text(encoding='utf-8-sig'))
def jl(path): return [json.loads(l) for l in path.read_text(encoding='utf-8-sig').splitlines() if l.strip()]
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def anchor(short):
    if short.startswith('SU-'): return short
    a,b=short.split('P'); return f'SU-{int(a):06}-P{int(b):04}'

def main():
    mode=sys.argv[1]
    if mode=='verify':
        decl=[{'path':str(D.relative_to(ROOT)/'handoff-locks.json'),'sha256':'61A0A367AD7BDB3C99BF7649AC9591AD00C4B64A0C9A7404510AEEF7F9345051'}]+js(D/'handoff-locks.json')['input_locks']+js(D/'handoff-locks.json')['outputs']
        result=[dict(path=x['path'],expected=x['sha256'],actual=sha(ROOT/x['path']),matches=sha(ROOT/x['path'])==x['sha256']) for x in decl]
        out={'reviewer_task_id':js_first_identity(),'scope':'hash checks only, not reading or acceptance','checks':result}
        (JOB/'input-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('hashes',len(result),'all_match',all(x['matches'] for x in result));return
    if mode=='choices':
        wanted={x['item_id'] for x in js(R/'counter-review.json')['items'] if x['recommendation']!='accepted'}
        rows=[x for x in jl(W/'item-choices.jsonl') if x['item_id'] in wanted]
        for x in rows[int(sys.argv[2]):int(sys.argv[3])]:
            print(json.dumps({k:v for k,v in x.items() if k not in ['exact_use_binding','status','producer_rework_task_id','p_rework_disposition','p_rework_reason']},ensure_ascii=False))
        return
    paras={x['paragraph_id']:x for x in jl(S/'paragraphs.jsonl')}
    units={x['source_unit_id']:x for x in jl(S/'source-units.jsonl')}
    seen=set()
    def show(a):
        if a in seen:return
        seen.add(a)
        print(a, paras[a]['zh_critical'] if a in paras else units[a.split('#')[0]]['heading_critical'])
    if mode=='anchors':
        for s in sys.argv[2:]:
            if '-' in s and not s.startswith('SU-'):
                aa,bb=s.split('-'); u,p=aa.split('P')
                for n in range(int(p),int(bb)+1):show(anchor(u+'P'+str(n)))
            else:show(anchor(s))
    elif mode=='routes':
        group,lo,hi=sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
        rows=[x for x in jl(W/'derived-use-routing.jsonl') if (x.get('src')=='d1' and x.get('r')=='CL') ] if group=='CL' else [x for x in jl(W/'derived-use-routing.jsonl') if x.get('overlay_id','').startswith(group)]
        for x in rows[lo-1:hi]:
            a=x.get('source_anchor',x.get('a')); show(a)
            print(json.dumps({k:v for k,v in x.items() if k in ['overlay_id','src','n','r','s','source_span','x','expanded_source_unit','english_unit','target_item_ids','to','preserve','decision','precision_rule']},ensure_ascii=False))
        print('DISPLAY',group,lo,min(hi,len(rows)),'unique',len(seen))

def js_first_identity():
    with (JOB/'stdout.jsonl').open(encoding='utf-8-sig') as f:
        for l in f:
            x=json.loads(l)
            if x.get('type')=='thread.started':return x['thread_id']
    raise RuntimeError('No own thread.started')
if __name__=='__main__':main()
