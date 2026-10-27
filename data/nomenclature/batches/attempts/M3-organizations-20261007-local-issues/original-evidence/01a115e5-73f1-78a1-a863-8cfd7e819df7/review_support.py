"""Local evidence/byte checks only. No editorial or acceptance decisions."""
from pathlib import Path
import csv, hashlib, json, re, sys

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-organizations-local-producer-20261007-bu/job-01'
EXPECTED = '018FCE85C20A84A0289116DA01F5C2B6397CA20E4E92724A16D8632FF2FFFAD6'
WINDOWS = {391:[(53,58)],874:[(12,18)],930:[(23,30)],931:[(36,45)],1191:[(16,22)],1194:[(1,7),(18,37),(50,52)],1195:[(1,18)],1296:[(14,21)],1307:[(52,55)],1308:[(19,23)],1309:[(25,37),(48,52)],1310:[(1,12)],1313:[(1,8)],1386:[(25,33)],1447:[(1,7)],1506:[(29,37),(54,59)]}

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def save(name, data):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen: no writes'
    (JOB/name).write_text(data, encoding='utf-8')

def jsave(name, data):
    save(name, json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def main():
    assert sha(P/'handoff-locks.json') == EXPECTED
    handoff = json.loads((P/'handoff-locks.json').read_text(encoding='utf-8'))
    first = (JOB/'stdout.jsonl').open('rb').readline()
    event = json.loads(first)
    assert event['type'] == 'thread.started'
    assert event['thread_id'] not in [handoff['task_id'], handoff['base_producer_task_id'], handoff['prior_counter_task_id'], handoff['dispatch_adjudicator_task_id']]
    locked = []
    for row in [{'path':str(P/'handoff-locks.json'),'sha256':EXPECTED,'bytes':(P/'handoff-locks.json').stat().st_size}] + handoff['artifacts'] + handoff['inputs']:
        q = Path(row['path'])
        if not q.is_absolute(): q = P/q
        assert sha(q) == row['sha256'],str(q)
        assert q.stat().st_size == row['bytes'],str(q)
        locked.append({'path':q.as_posix(),'sha256':sha(q),'bytes':q.stat().st_size})
    schema = ROOT/'data/governance/schema.md'
    locked.append({'path':schema.as_posix(),'sha256':sha(schema),'bytes':schema.stat().st_size})
    jsave('input-locks.json',{'task_id':event['thread_id'],'identity_source':'own host-maintained stdout.jsonl first thread.started','identity_event':event,'first_record_bytes_sha256':hashlib.sha256(first).hexdigest().upper(),'reviewed_producer_task_id':handoff['task_id'],'reviewed_producer_handoff_sha256':EXPECTED,'fixed_versions':handoff['fixed_versions'],'inputs':locked,'limit':'Byte verification is not a claim to read every locked file; actual literary reading is separately recorded.'})
    delta = json.loads((P/'exact-delta.json').read_text(encoding='utf-8'))
    base = Path(delta['base_directory'])
    evidence = []
    supplemental = []
    hits = []
    for line in (base/'build/inputs/paragraphs.jsonl').open(encoding='utf-8'):
        row = json.loads(line)
        su = int(row['source_unit_id'].split('-')[1])
        if any(lo <= row['ordinal'] <= hi for lo,hi in WINDOWS.get(su,[])): evidence.append(row)
        if su == 1195 and 19 <= row['ordinal'] <= 48: supplemental.append(row)
        if '月噬' in row['zh_critical'] or '人仙道' in row['zh_critical']:
            hits.append({'anchor':row['paragraph_id'],'text':row['zh_critical']})
    upstream = [json.loads(line) for line in (P/'source-evidence.jsonl').read_text(encoding='utf-8').splitlines()]
    assert evidence == upstream
    assert hits == json.loads((P/'source-hit-inventory.json').read_text(encoding='utf-8'))
    critical = (ROOT/'build/zh-critical.txt').read_text(encoding='utf-8')
    for row in evidence + supplemental:
        assert row['zh_critical'] in critical
        assert hashlib.sha256(row['zh_critical'].encode()).hexdigest().upper() == row['critical_sha256']
    save('source-evidence.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in evidence))
    save('source-context.md','# C 独立回读的固定正文窗口\n\n直接从已锁 paragraphs.jsonl 提取并逐字核对根 B571；窗口内连续，窗口外不冒称读完。与本次 P 的172段窗口相同，阅读责任分别记录。\n\n'+'\n\n'.join(r['paragraph_id']+'\n\n'+r['zh_critical'] for r in evidence)+'\n')
    assert len(supplemental) == 30
    save('supplemental-source-evidence.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in supplemental))
    save('supplemental-source-context.md','# 补读1195P19—48\n\n为排查同章后续是否明确九名老者的职衔而补读；已转回王林场景。不是新接受本章其他命名判断。\n\n'+'\n\n'.join(r['paragraph_id']+'\n\n'+r['zh_critical'] for r in supplemental)+'\n')
    jsave('source-window-index.json',{'windows':{f'SU-{k:06}':v for k,v in WINDOWS.items()},'paragraph_count':len(evidence),'source_unit_count':len(WINDOWS),'hit_paragraphs':hits,'limit':'Generated coverage is not a literary reading or judgment.'})
    inventory = json.loads((P/'affected-field-inventory.json').read_text(encoding='utf-8'))
    selected = {(x['file'],x['line']) for x in inventory}
    selected.add(('producer.md',44))
    texts = []
    for file,n in sorted(selected):
        raw = (base/file).read_text(encoding='utf-8').splitlines()[n-1]
        texts.append(f'## {file}:{n}\n\n{raw}')
    forms = list(csv.DictReader((base/'build/inputs/forms.tsv').open(encoding='utf-8'),delimiter='\t'))
    selected_forms = [r for r in forms if r['form_id'] in ['FORM-000112','FORM-000219','FORM-000472']]
    texts += ['## Fixed FORM records\n\n'+json.dumps(selected_forms,ensure_ascii=False,indent=2)]
    save('old-field-context.md','# 被替换及保留的旧 P 字段\n\n锁定原字节的读取展示；不构成新有效稿，不回写旧稿。\n\n'+'\n\n'.join(texts)+'\n')
    spec = {'producer.md':[62,68], 'build/inherited/producer.md':[99,354,363], 'build/inherited/n2-sources.md':[3,31,34,36,45,53,59]}
    parts = []
    for fn, ns in spec.items():
        lines = (base/fn).read_text(encoding='utf-8').splitlines()
        for n in ns: parts.append(f'## {fn}:{n}\n\n{lines[n-1]}')
    save('inherited-context.md','# 继承构件与本地职称用法对照\n\n以下为已锁旧P记录，外源访问记录仍归原任务，本C没有重新访问。\n\n'+'\n\n'.join(parts)+'\n')
    virtual = {}
    checked = []
    for d in delta['changes']:
        key = (d['file'],d['line'])
        raw = (base/d['file']).read_text(encoding='utf-8').splitlines()[d['line']-1]
        assert raw.count(d['old']) == 1
        assert key not in virtual
        virtual[key] = raw.replace(d['old'],d['new'],1)
        if d['file'].endswith('.tsv'): assert len(raw.split('\t')) == len(virtual[key].split('\t'))
        checked.append({'id':d['local_change'],'file':d['file'],'line':d['line'],'unique_old_span':True})
    scanned = json.loads((P/'coverage-dispositions.json').read_text(encoding='utf-8'))['scanned_files']
    pattern = re.compile(r'Moon[- ]Devour|Moon[- ]Eater|Renxiandao|among the primordial immortal clans',re.I)
    residual = []
    for file in scanned:
        for n,raw in enumerate((base/file).read_text(encoding='utf-8').splitlines(),1):
            effective = virtual.get((file,n),raw)
            if pattern.search(effective): residual.append({'file':file,'line':n,'text':effective})
    use = list(csv.DictReader((P/'use-coverage.tsv').open(encoding='utf-8'),delimiter='\t'))
    assert len(use) == len({r['anchor'] for r in use}) == 40
    assert {r['anchor'] for r in use if 'R1' in r['issue']} == {r['anchor'] for r in hits if '月噬' in r['text']}
    assert {r['anchor'] for r in use if r['issue']=='R4'} == {r['anchor'] for r in hits if '人仙道' in r['text']}
    assert {r['anchor'] for r in use} <= {r['paragraph_id'] for r in evidence}
    jsave('mechanical-qa.json',{'task_id':event['thread_id'],'status':'completed-bounded-byte-and-coverage-checks','accepted':False,'locked_files_checked':len(locked),'delta_spans':checked,'use_rows':len(use),'source_paragraphs_extracted_and_verified':len(evidence),'source_units':len(WINDOWS),'moon_hit_paragraphs':sum('月噬' in r['text'] for r in hits),'moon_root_occurrences':sum(r['text'].count('月噬') for r in hits),'renxiandao_hit_paragraphs':sum('人仙道' in r['text'] for r in hits),'scanned_effective_files':scanned,'remaining_old_string_locations':residual,'limits':['No full 211-item review or full book reread.','F0CA inherited from locked M2 snapshot; no projection recomputation.','Residual old strings require human-readable Codex judgment; count is not acceptance.','No upstream or formal table edits and no merged subject.']})
    qa = json.loads((JOB/'mechanical-qa.json').read_text(encoding='utf-8'))
    qa['supplemental_source_paragraphs_extracted_and_verified'] = len(supplemental)
    qa['total_source_paragraphs_extracted_and_verified'] = len(evidence) + len(supplemental)
    qa['producer_verifier'] = {'command':'python '+str(P/'verify_local.py')+' --check-only','observed_exit_code':0,'observed_summary':{'inputs':27,'delta_spans':17,'changed_files':5,'use_rows':40,'moon_paragraphs':36,'direct_source_paragraphs':172,'status':'bounded QA passed'},'meaning':'Actual read-only verifier run in this C; no literary judgment.'}
    jsave('mechanical-qa.json',qa)
    print(json.dumps({'task_id':event['thread_id'],'verified_files':len(locked),'source_paragraphs':len(evidence)+len(supplemental),'delta_spans':len(checked),'use_rows':len(use),'residual_string_locations':len(residual)},ensure_ascii=False))

if __name__ == '__main__': main()
