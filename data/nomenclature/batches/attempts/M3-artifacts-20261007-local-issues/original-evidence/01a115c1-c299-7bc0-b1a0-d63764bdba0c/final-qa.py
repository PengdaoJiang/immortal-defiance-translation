import csv,json,hashlib,re
from pathlib import Path
from collections import Counter,defaultdict
J=Path(__file__).resolve().parent
R=Path(r'.')
W=R/'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03'
AY=R/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def digest(s): return hashlib.sha256(s.encode('utf-8')).hexdigest().upper()
identity=json.loads((J/'stdout.jsonl').open(encoding='utf-8-sig').readline())
assert identity=={'type':'thread.started','thread_id':'01a115c1-c299-7bc0-b1a0-d63764bdba0c'}
inp=json.loads((W/'artifact-inputs.json').read_text(encoding='utf-8-sig'))
expected={r['item_id'] for r in inp['items']}
idx=list(csv.DictReader((J/'coverage.tsv').open(encoding='utf-8'),delimiter='\t'))
forms=re.findall(r'^\| (FORM-\d+) \|',(J/'forms-review.md').read_text(encoding='utf-8'),re.M)
pars={r['paragraph_id']:r for l in (R/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') if (r:=json.loads(l))}
units={r['source_unit_id']:r for l in (R/'build/manifests/source-units.jsonl').open(encoding='utf-8-sig') if (r:=json.loads(l))}
anchor_checks=[]
for kind in ['items','forms']:
    for r in inp[kind]:
        a=r['context_anchor']; iid=r.get('form_id',r['item_id'])
        if a.endswith('#heading'):
            t=units.get(a.split('#')[0],{}).get('heading_critical')
        else: t=pars.get(a,{}).get('zh_critical')
        sf=r['zh_form']
        anchor_checks.append({'input_kind':kind,'id':iid,'anchor':a,'exists':t is not None,'surface_found':sf in t if t else False,'anchor_text_sha256':digest(t) if t is not None else None})
raw=[json.loads(x) for x in (J/'source-rereads.jsonl').read_text(encoding='utf-8').splitlines()]
reread_errors=[]
for r in raw:
    a=r['paragraph_id']
    if r!=pars.get(a): reread_errors.append({'id':a,'issue':'record diff'})
    if digest(r['zh_critical'])!=r['critical_sha256']: reread_errors.append({'id':a,'issue':'embedded text hash diff'})
unique={r['paragraph_id']:r for r in raw}
su=defaultdict(list)
for a in sorted(unique):
    k,n=a.split('-P');su[k].append(int(n))
ranges=[]
for k,v in su.items():
    st=pr=v[0]
    for n in v[1:]+[None]:
        if n==pr+1: pr=n;continue
        ranges.append({'source_unit_id':k,'first_paragraph':st,'last_paragraph':pr,'paragraph_count':pr-st+1})
        if n is not None: st=pr=n
readscope={'reader_task_id':identity['thread_id'],'source_critical_sha256':sha(R/'build/zh-critical.txt'),'manifest_sha256':sha(R/'build/manifests/paragraphs.jsonl'),'records_in_local_log':len(raw),'unique_paragraphs':len(unique),'duplicate_rereads':len(raw)-len(unique),'continuous_ranges':ranges,'responsibility':'C实际显示读过的连续局部；不是P全部读域。1907尾部截断已单独重读22–28，7条重复保留作实际补读证据。','navigation_not_read_claims':['18751 navigation entries','608 pure-dan boundary exclusions','broad armor ring table','empty-regex stone-wood-supplement'],'paragraphs':[{'anchor':a,'critical_sha256':r['critical_sha256']} for a,r in sorted(unique.items())]}
(J/'source-read-scope.json').write_text(json.dumps(readscope,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lock=json.loads((AY/'handoff-locks.json').read_text(encoding='utf-8-sig'))
locked=[]
for group in ['effective_output_order','inputs','outputs']:
    for x in lock.get(group,[]):
        p=R/x['path'];locked.append({'group':group,'path':x['path'],'hash_match':sha(p)==x['sha256'],'bytes_match':p.stat().st_size==x['bytes']})
result={'qa_role':'identity/bytes/set/anchor/duplicate only; no literary acceptance','identity_event':identity,'producer_lock_sha256':sha(AY/'handoff-locks.json'),'expected_lock_match':sha(AY/'handoff-locks.json')=='27D8E4BC6373151667F887FEF7E374591346F46E5B741AD9905682FA975F9950','checked_locked_records':len(locked),'lock_failures':[x for x in locked if not x['hash_match'] or not x['bytes_match']],'items':{'rows':len(idx),'unique':len({x['item_id'] for x in idx}),'missing':sorted(expected-{x['item_id'] for x in idx}),'extra':sorted({x['item_id'] for x in idx}-expected),'by_batch':dict(Counter(int(x['batch']) for x in idx))},'forms':{'rows':len(forms),'unique':len(set(forms)),'missing':sorted({x['form_id'] for x in inp['forms']}-set(forms)),'extra':sorted(set(forms)-{x['form_id'] for x in inp['forms']})},'anchor_checks':anchor_checks,'anchor_missing':[x for x in anchor_checks if not x['exists']],'surface_not_exact_at_registered_anchor':[x for x in anchor_checks if not x['surface_found']],'c_rereads':{'records':len(raw),'unique':len(unique),'errors':reread_errors},'literary_disposition_location':'review.md真正返修与未决；not derived by this program'}
(J/'qa-report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:result[k] for k in ['expected_lock_match','checked_locked_records','lock_failures','items','forms','anchor_missing','surface_not_exact_at_registered_anchor','c_rereads']},ensure_ascii=False,indent=2))
assert result['expected_lock_match'] and not result['lock_failures'] and not result['anchor_missing'] and not reread_errors
assert len(idx)==len(expected)==316 and set(x['item_id'] for x in idx)==expected
assert len(forms)==len(set(forms))==85 and set(forms)=={x['form_id'] for x in inp['forms']}
