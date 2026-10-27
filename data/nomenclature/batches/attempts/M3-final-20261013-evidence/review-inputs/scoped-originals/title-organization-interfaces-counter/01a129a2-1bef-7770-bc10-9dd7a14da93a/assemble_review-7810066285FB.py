"""Bind this C's explicit Markdown judgments to reviewed records; no literary inference.

Only writes new C artifacts in this job. Does not install a nomenclature candidate,
modify an upstream artifact, or replace novel_pipeline.py formal validation.
"""
import csv
import hashlib
import io
import json
import pathlib
import re
import sys
from datetime import datetime, timezone

ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT/'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-01'
TASK = '01a129a2-1bef-7770-bc10-9dd7a14da93a'
if (JOB/'handoff-locks.json').exists():
    raise SystemExit('Frozen: no output may be rewritten.')

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def lock(p):
    return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size}

def put(name, obj):
    (JOB/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')

def record_hash(obj):
    return sha(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode('utf-8'))

identity = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
assert identity == {'type':'thread.started','thread_id':TASK}
payload = read(P/'precise-payload.json')
decisions = read(P/'local-use-decisions.json')['decisions']
routes = [json.loads(line) for line in (P/'actual-use-routes.jsonl').read_text(encoding='utf-8').splitlines()]
bindings = read(P/'local-use-bindings.json')['bindings']

mode=sys.argv[1]
if mode == 'compile':
    operations=[]
    for line in (JOB/'delta-review.md').read_text(encoding='utf-8').splitlines():
        if re.match(r'^\|\d+\|', line):
            index, label, verdict, reason = line.strip('|').split('|')
            n=int(index); original=payload['operations'][n-1]
            operations.append({'operation_one_based':n,'source_payload_sha256':sha((P/'precise-payload.json').read_bytes()),'reviewed_record_sha256_canonical_json':record_hash(original),'item_id':original['item_id'],'form_id':original.get('form_id'),'input_path':original['input_path'],'line':original['line'],'anchor':original['anchor'],'old':original['old'],'new':original['new'],'C_disposition':verdict,'C_reason':reason,'scope_label':label})
    assert [x['operation_one_based'] for x in operations] == list(range(1,26))
    put('delta-review.json', {'counter_task_id':TASK,'role':'counter-reviewer','status':'completed','not_accepted':True,'operations':operations})

    local=[]; route_opinions={}; groups=[]; reading_routes=False
    for line in (JOB/'use-review.md').read_text(encoding='utf-8').splitlines():
        if line.startswith('|R|'): reading_routes=True
        if not re.match(r'^\|\d',line): continue
        cells=line.strip('|').split('|')
        if not reading_routes:
            number, label, verdict, reason=cells
            n=int(number); d=decisions[n-1]
            local.append({'decision_one_based':n,'reviewed_record_sha256_canonical_json':record_hash(d),'item_id':d['item_id'],'related_item_id':d.get('related_item_id'),'anchors':d['anchors'],'reviewed_surface':d['surface'],'reviewed_new':d['new'],'C_disposition':verdict,'C_reason':reason,'binding_rows_one_based':[i+1 for i,b in enumerate(bindings) if b['decision_zero_based']==n-1]})
        else:
            numbers, verdict, reason=cells; indices=[]
            for part in numbers.split(','):
                lo,sep,hi=part.partition('-'); indices.extend(range(int(lo),int(hi)+1) if sep else [int(lo)])
            groups.append({'routes_one_based':indices,'C_disposition':verdict,'C_reason':reason})
            for n in indices:
                assert n not in route_opinions, ('duplicate C route',n)
                route_opinions[n]=(verdict,reason)
    assert [x['decision_one_based'] for x in local]==list(range(1,40))
    assert sorted(route_opinions)==list(range(1,288)),('route gaps', sorted(set(range(1,288))-set(route_opinions)))
    assert sorted(i for d in local for i in d['binding_rows_one_based'])==list(range(1,111))

    extra=None
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        d=json.loads(line)
        if d['paragraph_id']=='SU-000783-P0005':
            text=d['zh_critical']; surface='雷仙殿的使者'; s=text.index(surface)
            extra={'anchor':d['paragraph_id'],'source_paragraph_sha256':d['critical_sha256'],'source_surface':surface,'span_zero_based':[s,s+len(surface)],'existing_P_combination':'envoys of the Hall of the Thunder Immortals','C_disposition':'沿已给全形与复数规则落地，不新增候选或FORM','C_reason':'除了他与申公虎外再没有的否定范围保留；同段规范形另保恐怕所标猜测。','P_route_count_unchanged':287}
            break
    assert extra
    put('local-use-review.json',{'counter_task_id':TASK,'review_of_decisions_sha256':sha((P/'local-use-decisions.json').read_bytes()),'review_of_bindings_sha256':sha((P/'local-use-bindings.json').read_bytes()),'decisions':local,'supplementary_use':extra,'not_accepted':True})
    fields=['route_one_based','item_id','form_id','anchor','paragraph_sha256','manifest_line','recall_line','source_surface','span_zero_based','P_nominal_base','P_disposition','P_route_record_sha256_canonical_json','C_disposition','C_reason','C_task_id']
    buf=io.StringIO(newline=''); writer=csv.DictWriter(buf,fieldnames=fields,delimiter='\t',lineterminator='\n'); writer.writeheader()
    for n,r in enumerate(routes,1):
        verdict,reason=route_opinions[n]
        row={k:r[k] for k in ['item_id','form_id','anchor','paragraph_sha256','manifest_line','recall_line','source_surface']}
        row.update(route_one_based=n,span_zero_based=json.dumps(r['span_zero_based']),P_nominal_base=r['nominal_base'],P_disposition=r['disposition'],P_route_record_sha256_canonical_json=record_hash(r),C_disposition=verdict,C_reason=reason,C_task_id=TASK)
        writer.writerow(row)
    (JOB/'route-dispositions.tsv').write_text(buf.getvalue(),encoding='utf-8')

    inputs=[lock(JOB/'prompt.txt'),lock(P/'prompt.txt'),lock(P/'handoff-locks.json')]
    inputs+=read(P/'handoff-locks.json')['outputs']
    inputs+=read(P/'input-locks.json')['locks']
    seen=set(); unique=[]
    for v in inputs:
        if v['path'] not in seen:
            assert sha((ROOT/v['path']).read_bytes())==v['sha256'],v['path']
            seen.add(v['path']);unique.append(v)
    put('input-locks.json',{'counter_task_id':TASK,'producer_task_id':payload['producer_task_id'],'locks':unique,'reading_scope':'所有P本案文学稿／负载／局部决定及路由完整读；420中文段和两称名题片段见source-reading-register；旧整包只读本案必要条目与继承A，不因hash核验声明全文阅读。','identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event':'first thread.started','thread_id':TASK,'host_mutable_log_not_hashed':True}})
    put('delivery-qa.json',{'counter_task_id':TASK,'checks':[{'check':'25 operation opinions bind exact records','pass':len(operations)==25},{'check':'39 decision opinions','pass':len(local)==39},{'check':'110 binding rows each assigned once','pass':True},{'check':'287 route rows each assigned once','pass':True},{'check':'route opinions authored in use-review.md, no semantic inference by code','pass':True},{'check':'all input locks remain unchanged','pass':True},{'check':'finite source QA passed','pass':read(JOB/'qa-report.json')['passed']},{'check':'420 full paragraphs and two heading-name fragments registered','pass':read(JOB/'source-reading-register.json')['new_read_paragraph_count']==420}], 'passed':read(JOB/'qa-report.json')['passed'],'counts':{'op_opinions':len(operations),'local_decision_opinions':len(local),'binding_rows':110,'routes':287,'literary_route_groups':len(groups),'supplementary_same_paragraph_use':1},'limits':'Index/linkage QA only; literary opinions are explicit in review.md/delta-review.md/use-review.md. No A, no formal install, no future bytes certified.'})
    print(json.dumps({'compiled':True,'operations':len(operations),'decisions':len(local),'routes':len(route_opinions),'route_groups':len(groups),'input_locks':len(unique)},ensure_ascii=False))
elif mode == 'freeze':
    assert read(JOB/'qa-report.json')['passed'] and read(JOB/'delivery-qa.json')['passed']
    for v in read(JOB/'input-locks.json')['locks']:
        assert sha((ROOT/v['path']).read_bytes())==v['sha256'],v['path']
    names=['review.md','delta-review.md','delta-review.json','use-review.md','local-use-review.json','route-dispositions.tsv','source-reading-register.json','input-locks.json','qa-report.json','delivery-qa.json','review_support.py','assemble_review.py']
    put('handoff-locks.json',{'counter_task_id':TASK,'producer_task_id':payload['producer_task_id'],'role':'counter-reviewer','stage':'M3','status':'completed','recommendation':'本稿指定局部增量完整可采；交适格A，不是accepted','frozen_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'identity_evidence':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event':'first thread.started','thread_id':TASK,'host_mutable_log_not_hashed':True},'reviewed_P_handoff':lock(P/'handoff-locks.json'),'reviewed_P_producer':lock(P/'producer.md'),'reviewed_P_payload':lock(P/'precise-payload.json'),'reviewed_P_subject':lock(P/'subject-manifest.json'),'input_manifest':lock(JOB/'input-locks.json'),'scope':{'items':payload['scope'],'forms':['FORM-000006'],'interfaces':['IF01','IF02','IF03','IF04','IF05','IF06','IF07'],'operations':25,'local_decisions':39,'bound_records':110,'routes':287,'excluded_routes':3,'FORM6_paragraphs':141,'FORM6_occurrences':153,'C_new_read_paragraphs':420,'heading_name_fragments':2,'supplementary_existing_grammatical_use':1},'unchanged_inheritance':'AH/AY→BS→称谓A及组织原P/接续P→C→原A；BX→CB与所有后继已裁覆盖保持原身份与版本。不重裁343/211，不给旧C分叉。NOM649主头、1717、IF08–10不新裁。','current_zh_sha256':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','paragraphs_sha256':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD','uninstalled_source_patches_remain_uninstalled':True,'outputs':[lock(JOB/name) for name in names],'required_local_successor':None,'unresolved':'仅待适格真实A对本新P/C裁定及主任务受控装配；源连续性等既有限度保留。','new_substantive_English_proposal_by_C':None,'next_action':'主任务交与本P/C互异且适格的真实A；A读此完整冻结链后裁定。主任务唯正式合并者；不请求用户文学审稿。','not_performed':['未写正式表／收据／源文／他人稿／宿主维护文件','未派辅助或建协调服务','未新增外访／使用既有英文小说或平台目录','未签A／accepted／M3整体验收','未进入M4/TP5、试译、全文翻译、发布或推送'],'freeze_rule':'Listed outputs are frozen; stop after handoff. Handoff excludes itself to avoid a circular digest. Host may bind its actual SHA-256.'})
    print(json.dumps({'frozen':True,'handoff_sha256':sha((JOB/'handoff-locks.json').read_bytes()),'review_sha256':sha((JOB/'review.md').read_bytes())},ensure_ascii=False))
else:
    raise SystemExit('use compile or freeze')
