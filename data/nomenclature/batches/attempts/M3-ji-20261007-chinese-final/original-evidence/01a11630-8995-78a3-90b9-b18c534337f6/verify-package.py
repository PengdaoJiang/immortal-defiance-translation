"""Finite read-only checks; optional report output is confined to this unfrozen job."""
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone
import csv
import hashlib
import json
import sys

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
P='build/cli-construction/m3-ready-counters-species-local-20261007-by/job-03'
C='build/cli-construction/m3-six-ready-counters-20261007-cc/job-01'
DOS='data/nomenclature/batches/M2-N1-0116.m2-repair-20260828.producer.json'
ITEM='NOM-002314'

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def ptr(obj, pointer):
    for key in pointer.lstrip('/').split('/'):
        key=key.replace('~1','/').replace('~0','~')
        obj=obj[int(key)] if isinstance(obj,list) else obj[key]
    return obj
def row(path,key,value):
    with (ROOT/path).open(encoding='utf-8-sig',newline='') as f:
        hits=[r for r in csv.DictReader(f,delimiter='\t') if r[key]==value]
    assert len(hits)==1
    return hits[0]

def main():
    report_write='--write-report' in sys.argv
    if report_write: assert not (JOB/'handoff-locks.json').exists(), 'Frozen bytes cannot be rewritten'
    checks=[]
    def check(name,ok):
        assert ok,name
        checks.append(name)
    identity=read(JOB/'identity-evidence.json')
    raw=(JOB/'stdout.jsonl').open('rb').readline()
    event=json.loads(raw)
    check('身份来自本job首thread.started',event['type']=='thread.started' and event['thread_id']==identity['producer_task_id'] and sha(raw)==identity['event_line_sha256'] and raw.decode('utf-8')==identity['event_raw'])
    check('新P与直接P/C/A真实身份不同',identity['producer_task_id'] not in {'01a115fc-be34-7d21-b611-cfbd58fbd875','01a11617-311d-7501-8aa2-4312fef0fd1d','01a0b8cd-4168-7bb2-a7fd-afa33b150d85'})
    manifest=read(JOB/'input-locks.json')
    for f in manifest['inputs']:
        b=(ROOT/f['path']).read_bytes()
        check('输入锁未漂移:'+f['path'],sha(b)==f['sha256'] and len(b)==f['bytes'])
    for base,want in [(P,'05E548561868DEEACE3CF66853CDCB5385A5179426175D8D85A18D7CE944FD2F'),(C,'5A854B8FE10A5658C2AE419E0011D8E8FA124D6A0B552B6391A4DCA6DC66ED95')]:
        check('派单handoff:'+base,sha((ROOT/base/'handoff-locks.json').read_bytes())==want)
        for f in read(ROOT/base/'handoff-locks.json')['outputs']:
            b=(ROOT/f['path']).read_bytes()
            check('上游输出锁:'+f['path'],sha(b)==f['sha256'] and len(b)==f['bytes'])
    check('B571读本版本',sha((ROOT/'build/zh-critical.txt').read_bytes())=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0')
    check('D82B快照版本',sha((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes())=='D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA')
    check('F0CA只核快照声明',read(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')['chinese_projection_sha256']==manifest['snapshot_declared_chinese_projection_sha256'])
    e=[json.loads(s) for s in (JOB/'direct-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    e_map={p['paragraph_id']:p for p in e}
    lines=(ROOT/'build/zh-critical.txt').read_text(encoding='utf-8').splitlines()
    counts=defaultdict(int)
    for s in lines:counts[s]+=1
    root_map={}
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for line in f:
            p=json.loads(line)
            if p['paragraph_id'] in e_map:root_map[p['paragraph_id']]=p
    for p in e:
        original=root_map[p['paragraph_id']]
        check('稳定段锚及B571逐字:'+p['paragraph_id'],all(p[k]==v for k,v in original.items()) and lines[p['critical_text_line']-1]==p['zh_critical'] and sha(p['zh_critical'].encode('utf-8'))==p['critical_sha256'] and counts[p['zh_critical']]==1)
    ranges=read(JOB/'reading-scope.json')['independent_continuous_ranges']
    expected=[]
    for r in ranges:
        ids=[f"{r['source_unit_id']}-P{n:04d}" for n in range(r['first_ordinal'],r['last_ordinal']+1)]
        expected.extend(ids)
        ns=[e_map[k]['critical_text_line'] for k in ids]
        check('连续正文:'+r['source_unit_id'],ns==list(range(ns[0],ns[-1]+1)))
    check('三窗62段无重复漏段',len(e)==len(e_map)==62 and expected==[p['paragraph_id'] for p in e])
    for rel,units in [(P+'/direct-evidence.jsonl',{'SU-001098','SU-001112'}),(C+'/supplemental-evidence.jsonl',{'SU-001114'})]:
        subset=[json.loads(s) for s in (ROOT/rel).read_text(encoding='utf-8').splitlines() if json.loads(s)['source_unit_id'] in units]
        check('直接P/C相关证据字节一致:'+rel,all(all(e_map[p['paragraph_id']][k]==v for k,v in p.items()) for p in subset))
    md=(JOB/'direct-evidence.md').read_text(encoding='utf-8')
    check('可读证据完整承载JSONL',all(md.count(p['zh_critical'])==1 for p in e))
    proposal=read(JOB/'nomenclature-successors.proposed.json')
    check('只交2314 P提案',proposal['accepted'] is False and proposal['role']=='producer' and [s['item_id'] for s in proposal['successors']]==[ITEM] and proposal['producer_task_id']==identity['producer_task_id'])
    s=proposal['successors'][0]
    old=next(s for s in read(ROOT/P/'nomenclature-successors.proposed.json')['successors'] if s['item_id']==ITEM)
    check('完整现行item旧值',row('data/nomenclature/items.tsv','item_id',ITEM)==s['item_old']==old['item_old'])
    check('完整现行claim旧值',row('data/nomenclature/chinese-origins.tsv','claim_id','ZHOR-004197')==s['claim_successor']['old_record']==old['claim_successor']['old_record'])
    effective=next(x for x in read(ROOT/DOS)['item_records'] if x['item_id']==ITEM)
    check('有效档案整项旧值',effective==s['active_dossier_item_old']==old['active_dossier_item_old'])
    check('旧档案与旧查询历史保留',s['origin_rows_observed']==old['origin_rows_observed'] and s['dossier_rows_observed']==old['dossier_rows_observed'])
    check('正式身份字段无提案更动',set(s['item_changes'])=={'notes'} and set(s['dossier_passage_successor'])=={'novel_sense','uncertainty_confidence'})
    cl=s['claim_successor'];nf=cl['new_fields'];decision=read(JOB/'decisions.authored.json')['nomenclature_decisions'][0]
    check('未预占编号／收据／supported',cl['claim_id'] is None and cl['evidence_receipt_id'] is None and cl['status']=='proposed' and 'status' not in nf and 'claim_id' not in nf and 'evidence_receipt_id' not in nf)
    check('本书义同一新值',s['dossier_passage_successor']['novel_sense']['new']==nf['claim_text']==decision['new_novel_sense'])
    check('不确定性同一新值',s['dossier_passage_successor']['uncertainty_confidence']['new']==decision['new_uncertainty'])
    check('locator及claim notes重复同步',nf['locator']==decision['new_locator'] and nf['notes']==decision['new_claim_notes'])
    check('item notes精确最小替换',s['item_changes']['notes']['new']==s['item_old']['notes'].replace(effective['novel_sense'],decision['new_novel_sense']).replace(effective['uncertainty_confidence'],decision['new_uncertainty']).replace('证据锚：SU-001098-P0041。','证据锚：'+decision['new_locator']+'。'))
    check('证据日期真实且保旧日期',nf['accessed_at']=='2026-10-07' and cl['old_record']['accessed_at']=='2026-08-28')
    for x in nf['evidence_excerpt_or_fact'].splitlines():
        pid,text=x.split('：',1)
        check('claim带锚逐字引证:'+pid,text==e_map[pid]['zh_critical'].strip())
    check('关键三层与未决在当前载荷',all(t in nf['claim_text'] for t in ['未必可信','最近承吉穷','SU-001112-P0003','SU-001114-P0013','太古有灵，名为吉，吞天地一次，可长一头！','有界未决']) and '似乎／仿若' in decision['new_uncertainty'])
    diff=read(JOB/'exact-diff.json')
    check('精确差分范围8/7/9',len(diff['formal_record_differences'])==8 and len(diff['rejected_proposal_differences'])==7 and len(diff['active_repeat_dispositions'])==9)
    for d in diff['formal_record_differences']:
        if d['path']=='data/nomenclature/items.tsv': value=s['item_old'][d['field']];new=s['item_changes'][d['field']]['new']
        elif d['path']==DOS: value=effective[d['field']];new=s['dossier_passage_successor'][d['field']]['new']
        else:value=cl['old_record'][d['field']];new=nf[d['field']]
        check('正式old/new逐字:'+d['path']+'/'+d['field'],d['old']==value and d['new']==new and d['old']!=d['new'])
    for d in diff['rejected_proposal_differences']+diff['active_repeat_dispositions']:
        source=ROOT/d['path']
        if 'json_pointer' in d: actual=ptr(read(source),d['json_pointer'])
        else:
            txt=source.read_text(encoding='utf-8');check('文学旧块唯一匹配:'+d['path'],txt.count(d['old'])==1);actual=d['old']
        check('旧提案／重复old逐字:'+d['path']+d.get('json_pointer',''),actual==d['old'])
        dest=d['destination']
        if '#/' in dest:
            name,pointer=dest.split('#',1)
            check('重复new落点:'+dest,ptr(read(JOB/name),pointer)==d['new'])
        else:
            name='production.md' if dest.startswith('production.md') else 'handoff.md'
            check('文学新块落点:'+name,d['new'] in (JOB/name).read_text(encoding='utf-8'))
    subject=read(JOB/'production-subject.json')
    for f in subject['payloads']:
        b=(ROOT/f['path']).read_bytes();check('subject载荷:'+f['path'],sha(b)==f['sha256'] and len(b)==f['bytes'])
    binding='subject_sha256: '+sha((JOB/'production-subject.json').read_bytes())
    prod=(JOB/'production.md').read_text(encoding='utf-8')
    check('可读P唯一subject绑定',prod.count('subject_sha256:')==1 and binding in prod)
    check('可读P含精确后继文字',all(decision[k] in prod for k in ['new_novel_sense','new_uncertainty','new_locator','new_claim_notes']))
    if (JOB/'handoff-locks.json').exists():
        lock=read(JOB/'handoff-locks.json')
        for f in lock['outputs']:
            b=(ROOT/f['path']).read_bytes();check('冻结输出:'+f['path'],sha(b)==f['sha256'] and len(b)==f['bytes'])
        check('冻结不是接受',lock['accepted'] is False and lock['producer_task_id']==identity['producer_task_id'])
    report={'producer_task_id':identity['producer_task_id'],'checked_at':datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),'status':'passed','accepted':False,'checks_count':len(checks),'checks':checks,'limits':'有限只读机械QA：身份、锁、段锚、连续性、差分和后继一致；不判断文学采用，不作阶段QA或新投影，不改任何根文件。投影仅核快照声明。首次source_line定位失败在组装前已纠正，未产生错误证据。'}
    if report_write:(JOB/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'status':'passed','checks_count':len(checks),'report_written':report_write,'frozen':(JOB/'handoff-locks.json').exists(),'accepted':False}))

if __name__=='__main__':main()
