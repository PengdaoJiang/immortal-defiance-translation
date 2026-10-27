import csv
import hashlib
import json
import pathlib
import sys
from collections import Counter

ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-01'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest().upper()

routes = [json.loads(s) for s in (P/'actual-use-routes.jsonl').read_text(encoding='utf-8').splitlines()]
bind = read(P/'local-use-bindings.json')['bindings']
dec = read(P/'local-use-decisions.json')['decisions']
reg = read(P/'source-reading-register.json')['records']
payload = read(P/'precise-payload.json')
ids = {x['anchor'] for x in routes + bind + reg}
EXTRA_WINDOWS = {1122: (58, 64), 1498: (20, 32), 1506: (18, 25)}
for c, (lo, hi) in EXTRA_WINDOWS.items():
    ids.update(f'SU-{c:06d}-P{p:04d}' for p in range(lo, hi+1))
paragraphs = {}
for n, line in enumerate((ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'), 1):
    d = json.loads(line)
    if d['paragraph_id'] in ids:
        paragraphs[d['paragraph_id']] = {'line': n, 'text': d['zh_critical'], 'sha256': d['critical_sha256']}
units = {}
for n, line in enumerate((ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'), 1):
    d = json.loads(line)
    if d['source_unit_id'] in ids:
        units[d['source_unit_id']] = {'line': n, 'data': d}

mode = sys.argv[1]
if mode in ('qa', 'register') and (JOB/'handoff-locks.json').exists():
    raise SystemExit('Frozen review outputs must not be rewritten.')
if mode == 'read':
    start, stop = map(int, sys.argv[2:4])
    order = sorted(paragraphs)
    for i in range(start, min(stop, len(order))):
        a = order[i]
        rs = [f"R{j+1}:{x['item_id']}:{x['form_id']}:{x['span_zero_based']}:{x['disposition']}:{x['nominal_base']}" for j, x in enumerate(routes) if x['anchor'] == a]
        bs = [f"B{j+1}/D{x['decision_zero_based']+1}:{x['spans_zero_based']}" for j, x in enumerate(bind) if x['anchor'] == a]
        print(f"\n[{i}] {a} manifest={paragraphs[a]['line']} {'; '.join(rs+bs)}\n{paragraphs[a]['text']}")
    print('DISPLAYED', start, min(stop,len(order)), 'TOTAL', len(order))
elif mode == 'units':
    print(json.dumps(units, ensure_ascii=False, indent=2))
    for j,x in enumerate(bind,1):
        if x['anchor'] in units: print('B',j,json.dumps(x,ensure_ascii=False))
elif mode == 'qa':
    checks = []
    def check(label, ok, detail=None):
        checks.append({'check': label, 'pass': bool(ok), 'detail': detail})
    first = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    check('own first thread.started',first == {'type':'thread.started','thread_id':'01a129a2-1bef-7770-bc10-9dd7a14da93a'},first)
    pfirst = json.loads((P/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    check('P identity and P/C distinct', pfirst.get('thread_id') == '01a1298d-4d73-7a13-bc22-912f033e4a22' and first['thread_id'] != pfirst['thread_id'])
    for f,h in [('handoff-locks.json','D3FD61A4A9D9C2DDEC98F7BC68217165A599BB4D766ABDC05F593EBBD2C7187D'),('producer.md','E3A2AF5381763FF5F34D55473AC3E77F9969F4EC2033EA730E1D0B5544D78C16'),('precise-payload.json','3984CD902C360808D532F6B34F3AA9CB505654F3C6B0AB77F378677D3FE2EBF8')]:
        check('dispatch '+f,digest(P/f)==h)
    locked = read(P/'handoff-locks.json')['outputs'] + read(P/'input-locks.json')['locks']
    for x in locked: check('lock '+x['path'], digest(ROOT/x['path'])==x['sha256'])
    for x in read(P/'subject-manifest.json')['files']: check('subject '+x['path'],digest(P/x['path'])==x['sha256'])
    cache={}
    for i,o in enumerate(payload['operations'],1):
        f=ROOT/o['input_path']
        if f not in cache: cache[f]=f.read_text(encoding='utf-8').splitlines()
        line=cache[f][o['line']-1]
        if 'field' in o:
            row=dict(zip(cache[f][0].split('\t'),line.split('\t')))
            check(f'op {i} old field',row[o['field']]==o['old'])
        else:
            check(f'op {i} old fragment',o['old'] in line)
            check(f'op {i} line hash',sha(line)==o['old_line_sha256_utf8'])
            if 'permitted_replacements' in o:
                new=o['old']
                for q in o['permitted_replacements']:
                    check(f'op {i} original occurrence count '+q['old'],o['old'].count(q['old'])==q['old_occurrences_in_line'])
                    new=new.replace(q['old'],q['new'])
                check(f'op {i} sequential exact new',new==o['new'])
    for i,x in enumerate(routes,1):
        p=paragraphs[x['anchor']]; s,e=x['span_zero_based']
        check(f'route {i}',p['line']==x['manifest_line'] and p['sha256']==x['paragraph_sha256'] and sha(p['text'])==p['sha256'] and p['text'][s:e]==x['source_surface'])
    recall_path=ROOT/'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02/recall-paragraphs.jsonl'
    reconstructed=[]
    import re
    for n,line in enumerate(recall_path.open(encoding='utf-8'),1):
        p= json.loads(line)
        for surface, owners in p['matches'].items():
            for item in set(owners).intersection(payload['scope']):
                for m in re.finditer(re.escape(surface),p['text']):
                    reconstructed.append((item,p['anchor'],surface,m.start(),m.end(),n))
    given=[(x['item_id'],x['anchor'],x['source_surface'],*x['span_zero_based'],x['recall_line']) for x in routes]
    check('bounded original recall exact occurrence coverage',Counter(reconstructed)==Counter(given),{'expected':len(reconstructed),'given':len(given),'not_a_full_book_rediscovery':True})
    check('paragraph read packet exact source hashes',all(sha(p['text'])==p['sha256'] for p in paragraphs.values()))
    for i,x in enumerate(bind,1):
        p=paragraphs.get(x['anchor'])
        if p:
            ok=p['line']==x['line'] and p['sha256']==x['source_text_sha256']
            if x['source_surface']: ok=ok and all(p['text'][s:e]==x['source_surface'] for s,e in x['spans_zero_based'])
        else:
            u=units[x['anchor']]; source=u['data']['heading_critical']
            ok=u['line']==x['line'] and sha(source)==x['source_text_sha256'] and all(source[s:e]==x['source_surface'] for s,e in x['spans_zero_based'])
        check(f'binding {i}',ok and x['new_fragment']==dec[x['decision_zero_based']]['new'])
    for x in reg:
        p=paragraphs[x['anchor']]
        check('P read register '+x['anchor'],p['line']==x['manifest_line'] and p['sha256']==x['paragraph_sha256'])
    check('scope and counts',len(payload['operations'])==25 and len(payload['scope'])==14 and payload['forms']==['FORM-000006'] and len(dec)==39 and len(bind)==110 and len(routes)==287 and len({x['anchor'] for x in routes})==267)
    check('exclusions',sum(x['disposition']=='exclude_other_institution' for x in routes)==3)
    check('FORM6',sum(x['form_id']=='FORM-000006' for x in routes)==153 and len({x['anchor'] for x in routes if x['form_id']=='FORM-000006'})==141)
    out={'counter_task_id':first['thread_id'],'producer_task_id':pfirst['thread_id'],'checks':checks,'passed':all(x['pass'] for x in checks),'counts':{'operations':len(payload['operations']),'local_decisions':len(dec),'bound_records':len(bind),'routes':len(routes),'route_paragraphs':267,'source_packet_paragraphs':len(paragraphs),'heading_units':len(units)},'limits':'Finite identity/hash/anchor/field/composition checks only; no literary acceptance, formal installation, or future bytes certified.'}
    (JOB/'qa-report.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'checks':len(checks),'passed':out['passed'],'failures':[x for x in checks if not x['pass']]},ensure_ascii=False,indent=2))
elif mode == 'register':
    output={'counter_task_id':'01a129a2-1bef-7770-bc10-9dd7a14da93a','current_zh_sha256':digest(ROOT/'build/zh-critical.txt'),'paragraphs_sha256':digest(ROOT/'build/manifests/paragraphs.jsonl'),'new_read_paragraph_count':len(paragraphs),'records':[{'anchor':a,'manifest_line':p['line'],'paragraph_sha256':p['sha256'],'mode':'本C已完整显示并阅读全文；267路由段、局部决定及P相关源窗并集，另补三个直接窗口'} for a,p in sorted(paragraphs.items())],'heading_units':[{'anchor':a,'manifest_line':p['line'],'heading_text_sha256':sha(p['data']['heading_critical']),'mode':'仅称名片段审查，不译章题外围'} for a,p in sorted(units.items())],'inherited_reading':'原AH/AY、组织P/C及称谓A的包级阅读仍归原身份；本C不声称全书重读或重裁343/211。'}
    (JOB/'source-reading-register.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('written register',len(paragraphs),'paragraphs',len(units),'headings')
