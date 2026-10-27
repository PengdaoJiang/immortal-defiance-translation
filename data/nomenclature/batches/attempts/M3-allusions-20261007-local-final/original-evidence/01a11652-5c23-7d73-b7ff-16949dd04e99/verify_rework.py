"""Read-only bounded verification. Does not generate text, mutate inputs, or certify literature."""
from pathlib import Path
import json,re,hashlib,sys
from collections import Counter

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(name): return json.loads((JOB/name).read_text('utf-8-sig'))
failures=[]
def check(ok, label):
    if not ok: failures.append(label)
audit=read('input-audit.json')
for f in audit['files']:
    p=ROOT/f['path']
    check(p.exists() and sha(p.read_bytes())==f['sha256'],'input '+f['path'])
for f in read('root-readonly-guard.json')['files']:
    check(sha((ROOT/f['path']).read_bytes())==f['sha256'],'root guard '+f['path'])
snapshot=json.loads((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_text('utf-8-sig'))
check(snapshot['chinese_projection_sha256']==audit['source_locks']['chinese_projection_sha256'],'projection source binding')
event=json.loads((JOB/'stdout.jsonl').open('r',encoding='utf-8').readline())
check(event=={'type':'thread.started','thread_id':'01a11652-5c23-7d73-b7ff-16949dd04e99'},'first runtime identity')
payload=read('replacement-payload.json'); changes=payload['changes']
check(payload['producer_task_id']==event['thread_id'] and payload['accepted'] is False,'producer only')
groups={}
for e in changes:
    raw=(ROOT/e['source_path']).read_bytes();a=e['locator']['byte_start_0based'];b=e['locator']['byte_end_exclusive']
    check(sha(raw)==e['source_sha256'],e['change_id']+' source hash')
    check(raw[a:b].decode('utf-8')==e['old'],e['change_id']+' exact old range')
    check(raw.decode('utf-8').count(e['old'])==1,e['change_id']+' unique old')
    check(raw[:a].count(b'\n')+1==e['locator']['line_1based'],e['change_id']+' line')
    check(e['old']!=e['new'],e['change_id']+' substantive difference')
    groups.setdefault(e['source_path'],[]).append(e)
for path,es in groups.items():
    last=-1
    for e in sorted(es,key=lambda e:e['locator']['byte_start_0based']):
        check(e['locator']['byte_start_0based']>=last,path+' nonoverlap')
        last=e['locator']['byte_end_exclusive']
for view in read('effective-views.json')['views']:
    path=view['source']['path'];raw=(ROOT/path).read_bytes()
    for e in sorted(groups[path],key=lambda e:e['locator']['byte_start_0based'],reverse=True):
        a,b=e['locator']['byte_start_0based'],e['locator']['byte_end_exclusive']
        raw=raw[:a]+e['new'].encode('utf-8')+raw[b:]
    check(raw==(JOB/view['path']).read_bytes(),'exact reproduction '+view['path'])
    check(sha(raw)==view['sha256'],'view hash '+view['path'])
    original=(ROOT/path).read_text('utf-8')
    if path.endswith('literary-production.md'):
        pattern=r'^\| (NOM-\d{6}) \|'
        old_ids=re.findall(pattern,original,re.M);new_ids=re.findall(pattern,raw.decode('utf-8'),re.M)
        check(old_ids==new_ids and len(new_ids)==174,'174 original item rows unchanged in identity/order')

manifest={r['paragraph_id']:r for r in map(json.loads,(ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8-sig').splitlines())}
units={r['source_unit_id']+'#heading':r for r in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').read_text('utf-8-sig').splitlines())}
ev=read('source-evidence.json')['records']
for r in ev:
    text=units[r['anchor']]['heading_critical'] if '#heading' in r['anchor'] else manifest[r['anchor']]['zh_critical']
    check(text==r['text'] and sha(text.encode())==r['text_sha256'],'evidence '+r['anchor'])
    check(r['source_sha256']==audit['source_locks']['critical_sha256'],'evidence source lock')
actual_hits=[r['paragraph_id'] for r in manifest.values() if '海日' in r['zh_critical']]
hits=read('sea-sun-hits.json')['hits']
check(actual_hits==[r['anchor'] for r in hits],'sea-sun search exact')
check(sum('海日生残夜' in r['text'] for r in hits)==9 and sum('海日升残夜' in r['text'] for r in hits)==1,'nine 生 one 升')
suffix=read('title-suffixes.json')['rows']
check([r['selected_suffix'] for r in suffix]==['('+n+')' for n in ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI']],'eleven suffixes')
for r in suffix:
    check(r['source_heading']==units[r['anchor']]['heading_critical'],'suffix source '+r['anchor'])
    check(r['source_heading'].endswith(r['source_suffix']),'suffix actual text '+r['anchor'])
for e in changes:
    for anchor in e['anchors']:
        check(anchor in manifest or anchor in units,e['change_id']+' anchor exists '+anchor)

# Narrow consistency checks, not a meaning or bilingual-acceptance test.
all_text='\n'.join((JOB/'effective'/f).read_text('utf-8') for f in ['literary-production.md','usage-decisions.md','n2-evidence.md'])
for bad in ['Never Cultivate the Way, All Your Life','The Lake Holds the Moon','对儿子命令式','位：王林逐项讲解','保五项顺序及王林逐项解释','feather/scale','PDF44—47/印刷123—126','小说作“升”而非“生”','(1)—(Conclusion)']:
    check(bad not in all_text,'retired active wording '+bad)
check('A Change in Waning Night' in all_text,'Waning Night title')
check('A Change in Night\'s End' not in all_text,'old title no longer active')
for key in ['E18','E21','E22','E23','E24']:
    row=next(r for r in (JOB/'effective/n2-evidence.md').read_text('utf-8').splitlines() if r.startswith('| '+key+' |'))
    check('未采用' in row or '不采用' in row,key+' no longer adopted')

freeze_path=JOB/'handoff-locks.json'
if freeze_path.exists():
    for f in read('handoff-locks.json')['outputs']:
        check(sha((JOB/f['path']).read_bytes())==f['sha256'],'frozen output '+f['path'])
report={'status':'passed' if not failures else 'failed','producer_task_id':event.get('thread_id'),'scope':'read-only bounded integrity and declared replacement consistency; not formal novel_pipeline QA, literary acceptance, or exhaustive rereading','input_file_records_verified':len(audit['files']),'replacement_count':len(changes),'replacement_kind_counts':dict(Counter(e['kind'] for e in changes)),'source_evidence_records':len(ev),'title_suffixes':len(suffix),'sea_sun_paragraphs':len(hits),'unchanged_package_item_rows':174,'registered_forms':'six inherited forms; no formal registration made','failures':failures}
print(json.dumps(report,ensure_ascii=False,indent=2))
sys.exit(bool(failures))
