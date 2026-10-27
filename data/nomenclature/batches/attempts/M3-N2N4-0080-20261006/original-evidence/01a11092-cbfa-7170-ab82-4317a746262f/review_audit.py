"""Read-only C audit/projection of frozen M3-0080 inputs. No formal assembly."""
import json, hashlib, csv, collections, pathlib, sys
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-02'
G=ROOT/'build/cli-construction/m3-han-uses-continue-20261006-g'
def readj(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def rows(p): return [json.loads(x) for x in pathlib.Path(p).read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest().upper()
def emit(x): print(json.dumps(x,ensure_ascii=False))
D=rows(P/'item-decisions.jsonl')
BY={r['item_id']:r for r in D}
def corpus():
    return {r['paragraph_id']:r for r in rows(ROOT/'build/manifests/paragraphs.jsonl')}
def packet(anchors,label):
    ps=corpus()
    entries=[]
    for anchor in dict.fromkeys(anchors):
        if anchor in ps:
            r=ps[anchor];entries.append({'anchor':anchor,'critical_sha256':r['critical_sha256'],'text':r['zh_critical']})
        else:entries.append({'anchor':anchor,'not_paragraph':True})
    p=JOB/'read-packets';p.mkdir(exist_ok=True)
    (p/(label+'.jsonl')).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in entries),encoding='utf-8')
    return entries
def firstanchors(start,end):
    n=rows(ROOT/'build/cli-construction/m3-han-names-naming-20261006-c/job-01/naming.jsonl')
    n=[r for r in n if r['item_id'] in BY]
    rs=n[start:end];data={r['anchor']:r for r in packet([r['actual_body_anchor']['paragraph_id'] for r in rs],f'first-{start+1}-{end}')}
    for r in rs:
        z=data[r['actual_body_anchor']['paragraph_id']]
        print(r['item_id'],BY[r['item_id']]['producer_selected_english'],z['anchor'],z.get('text'))
def verify():
    lock=readj(P/'producer-locks.json')
    checks=[]
    for r in lock['input_artifacts']+lock['outputs']:
        actual=sha(ROOT/r['path']); checks.append(dict(r,actual_sha256=actual,match=actual==r['sha256']))
    expected='EFD8345221FE1C4A754FCD2D9D4A8A2883D33BF4B68D5BF04ECB4A96FDF95ADA'
    checks.append(dict(path=str((P/'producer-locks.json').relative_to(ROOT)),sha256=expected,actual_sha256=sha(P/'producer-locks.json'),match=expected==sha(P/'producer-locks.json')))
    identity=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
    report={'identity_event':identity,'item_count':len(D),'unique_items':len({r['item_id'] for r in D}),'checks':checks}
    (JOB/'input-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    emit({'identity':identity,'input_locks':len(checks),'mismatches':[r for r in checks if not r['match']],'items':len(D)})
def items(a,b):
    for n,r in enumerate(D[a:b],a+1):
        emit({'row':n, **{k:v for k,v in r.items() if k not in {'producer_task_id','producer_model','artifact_status','producer_reason','decision','n2_type','n2_sources','six_tests','whole_book_use_binding','meaningful_alternatives','disclosure_boundary','local_relationship_scope'}},'local_relationship_scope':r.get('local_relationship_scope'),'disclosure_boundary':r.get('disclosure_boundary'),'alternatives':r.get('meaningful_alternatives'),'map_count':r.get('whole_book_use_binding')})
def profile():
    for key in ['producer_reason','decision','n2_type','n2_sources']:
        emit({key:dict(collections.Counter(json.dumps(r.get(key),ensure_ascii=False) for r in D))})
    for j in [1,2]:
        m=rows(G/f'job-0{j}/use-map.jsonl'); emit({'map':j,'count':len(m),'keys':list(m[0]),'dispositions':dict(collections.Counter(r['disposition'] for r in m))})
        field='english_use_effect' if j==1 else 'local_english_adaptation'
        c=collections.Counter(r.get(field,'') for r in m)
        emit({'field':field,'values':dict(c)})
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='verify':verify()
    elif mode=='items':items(int(sys.argv[2]),int(sys.argv[3]))
    elif mode=='profile':profile()
    elif mode=='first':firstanchors(int(sys.argv[2]),int(sys.argv[3]))
