"""Bounded read-only verification; no corpus generation or upstream writes."""
from pathlib import Path
import json, hashlib, collections

ROOT=Path(r'.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-02'
C_ID='01a11680-b490-7ff2-9863-daed76149243'
P_ID='01a1166a-4659-7120-8321-cb54a2c61412'
P_HANDOFF='4FA66BADF9CF4283B42ECF680EECFFBF8ABE8D2649E3F3C8CE49A1356886358D'
assert not (JOB/'handoff-locks.json').exists(), 'Frozen: stop'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def obj(p): return json.loads(p.read_text(encoding='utf-8'))
def ptr(d,s):
    for k in s.strip('/').split('/'):
        k=k.replace('~1','/').replace('~0','~')
        d=d[int(k)] if isinstance(d,list) else d[k]
    return d
checks=[]
def check(k,b): checks.append({'check':k,'pass':bool(b)})
identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
check('own-first-thread.started',identity=={'type':'thread.started','thread_id':C_ID})
pe=json.loads((P/'stdout.jsonl').open(encoding='utf-8').readline())
check('P-first-thread.started',pe=={'type':'thread.started','thread_id':P_ID})
check('P-C-distinct',P_ID!=C_ID)
check('specified-P-handoff',sha((P/'handoff-locks.json').read_bytes())==P_HANDOFF)
h=obj(P/'handoff-locks.json')
for x in h['outputs']+h['upstream_handoffs']+[h['root_A']]:
    f=ROOT/x['path'];check('P-lock:'+x['path'],sha(f.read_bytes())==x['sha256'])
    if 'bytes' in x:check('P-size:'+x['path'],f.stat().st_size==x['bytes'])
for x in obj(JOB/'initial-input-observations.json'):
    check('input-unchanged:'+x['path'],sha((ROOT/x['path']).read_bytes())==x['sha256'])
    if 'producer_expected_sha256' in x:check('P-expected-input:'+x['path'],x['sha256']==x['producer_expected_sha256'])
d=obj(P/'precise-delta.json');u=obj(P/'use-bindings.json');bx=obj(ROOT/u['source'])
for i,o in enumerate(d['operations']):
    f=ROOT/o['path'];check(f'operation-{i}-file-hash',sha(f.read_bytes())==o['file_sha256'])
    s=o['selector']
    if 'line_1_based' in s:
        line=f.read_text(encoding='utf-8').splitlines()[s['line_1_based']-1]
        check(f'operation-{i}-line-hash',sha(line.encode())==s['line_sha256_utf8_without_eol'])
        check(f'operation-{i}-old-exact',s['exact_fragment']==o['old'] and line.count(o['old'])==1 and s['occurrence']==1)
    else:check(f'operation-{i}-old-pointer',ptr(obj(f),s['json_pointer'])==o['old'])
for i,x in enumerate(d['retained_BX_actual_fields']):
    check(f'retained-BX-{i}',sha((ROOT/x['path']).read_bytes())==x['file_sha256'] and ptr(obj(ROOT/x['path']),x['json_pointer'])==x['value'])
for i,x in enumerate(d['heading_interface']):
    check(f'heading-interface-{i}',sha((ROOT/x['path']).read_bytes())==x['file_sha256'] and ptr(obj(ROOT/x['path']),x['json_pointer'])==x['old']==x['new'])
context=[json.loads(s) for s in (JOB/'review-source-context.jsonl').read_text(encoding='utf-8').splitlines()]
cm={x['anchor']:x for x in context}; live={}
for s in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
    x=json.loads(s)
    if x['paragraph_id'] in cm:live[x['paragraph_id']]=(x['zh_critical'],x['critical_sha256'])
for s in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'):
    x=json.loads(s);a=x['source_unit_id']+'#heading'
    if a in cm:live[a]=(x['heading_critical'],sha(x['heading_critical'].encode()))
for x in context:
    check('independent-context:'+x['anchor'],live[x['anchor']]==(x['text'],x['text_sha256']) and sha(x['text'].encode())==x['text_sha256'])
pc=[json.loads(s) for s in (P/'source-context.jsonl').read_text(encoding='utf-8').splitlines()]
for x in pc:check('P-context:'+x['anchor'],live[x['anchor']]==(x['text'],x['text_sha256']) and x['read_by']==P_ID)
uses=u['records'];check('175-ordered-coverage',len(uses)==len(bx)==175 and [x['upstream_index_0_based'] for x in uses]==list(range(175)))
check('182-operations',len(d['operations'])==182)
check('164-anchors',len({x['source_anchor'] for x in uses})==164)
check('source-suffix-counts',collections.Counter(x['consumed_surface'] for x in uses)=={'天尊涅':98,'天尊涅之地':73,'天尊涅试炼之地':4})
pc_anchors={x['anchor'] for x in pc}
for i,x in enumerate(uses):
    b=bx[i];a=x['source_anchor'];t,th=live[a];s,e=x['consumed_span'];us,ue=x['upstream_span']
    check(f'use-{i}-identity',x['upstream_pointer']==f'/{i}' and x['upstream_source_file']==b['source_file'] and x['upstream_line_1_based']==b['line_1_based'] and a==b['source_anchor'] and x['upstream_span']==b['span'] and x['upstream_surface']==b['surface'])
    check(f'use-{i}-source-hash-span',th==x['source_text_sha256'] and t[us:ue]=='天尊涅' and t[s:e]==x['consumed_surface'] and s==us)
    expected='天尊涅试炼之地' if t[us:].startswith('天尊涅试炼之地') else ('天尊涅之地' if t[us:].startswith('天尊涅之地') else '天尊涅')
    check(f'use-{i}-maximal-name-only',x['consumed_surface']==expected and e==s+len(expected))
    check(f'use-{i}-BX-head-retained',x['old_effective_head']==x['new_effective_head']==b['new_head']=='Heavenly Venerable’s Nie Trials')
    o=d['operations'][i+7];check(f'use-{i}-delta-link',o['selector']['json_pointer']==f'/{i}/consumption' and o['old']==x['old_consumption']==b['consumption'] and o['new']==x['new_consumption'])
    check(f'use-{i}-P-reading-not-inflated',x['source_paragraph_also_read_this_round']==(a in pc_anchors))
for i,x in enumerate(d['R2_source_units']):
    t,th=live[x['source_anchor']];s,e=x['span'];check(f'R2-{i}-anchor',th==x['current_text_sha256'] and t[s:e]==x['current_surface'])
check('1518-current-outer-unmodified','界外之修' in live['SU-001518-P0010'][0] and d['R2_source_units'][0]['current_B571_consumable_proposal'] is False and d['operations'][5]['status']=='conditional-Chinese-repair-required')
check('1537-current-outer-unmodified','被我界外' in live['SU-001537-P0030'][0])
check('1945-mei-unmodified','没闯过一层' in live['SU-001945-P0010'][0])
binding=h['binding'];snapshot=obj(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
check('B571',sha((ROOT/'build/zh-critical.txt').read_bytes())==binding['zh_critical_sha256'])
check('paragraphs-4D69',sha((ROOT/'build/manifests/paragraphs.jsonl').read_bytes())==binding['paragraphs_sha256'])
check('D82B',sha((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes())==binding['m2_snapshot_sha256'])
check('F0CA-snapshot-binding-only',snapshot['chinese_projection_sha256']==binding['chinese_projection_sha256'])
if (JOB/'delta-dispositions.json').exists():
    cd=obj(JOB/'delta-dispositions.json')
    check('C-all-operations-linked',len(cd['operations'])==182 and [x['producer_operation_index_0_based'] for x in cd['operations']]==list(range(182)))
    for x in cd['operations']:
        i=x['producer_operation_index_0_based'];check(f'C-delta-{i}-exact-subject',x['reviewed_operation']==d['operations'][i])
    check('C-only-current-block-is-1518',[x['producer_operation_index_0_based'] for x in cd['operations'] if x['current_adoption_supported'] is False]==[5])
    check('C-no-A',cd['counter_reviewer_task_id']==C_ID and cd['accepted'] is False)
report={'counter_reviewer_task_id':C_ID,'producer_task_id':P_ID,'passed':all(x['pass'] for x in checks),'checks':len(checks),'failures':[x for x in checks if not x['pass']],'binding':binding,'counts':{'operations':182,'uses':175,'unique_use_body_paragraphs':162,'headings':2,'C_context_body_paragraphs':len(context)-2,'P_context_rows_matched':len(pc)},'scope':'Read-only identity, bytes, old-value selectors, exact spans, coverage, context equivalence, unchanged inputs and explicit current-source block; F0CA only snapshot binding, not recomputed projection. No literary verdict is inferred from QA; no source patch, formal mutation, global gate or future-byte certification.','details':checks}
(JOB/'qa-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='details'},ensure_ascii=False))
raise SystemExit(0 if report['passed'] else 1)
