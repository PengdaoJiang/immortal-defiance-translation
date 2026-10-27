"""有限契约和锚校验，不评判文学结论，不安装提案。"""
import sys
sys.dont_write_bytecode = True
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT=Path(r'.')
JOB=Path(__file__).resolve().parent
if (JOB/'handoff-locks.json').exists():
    raise SystemExit('本job已冻结；禁止重新生成报告。可在未冻结副本中复核。')
def h(b): return hashlib.sha256(b).hexdigest().upper()
def load(p): return json.loads(p.read_text('utf-8'))
locks=load(JOB/'input-locks.json')
for p,expected in locks.items(): assert h((ROOT/p).read_bytes())==expected,p
identity=load(JOB/'identity.json')
line=(JOB/'stdout.jsonl').read_bytes().splitlines()[0]
assert json.loads(line)==identity['record']
assert h(line)==identity['line_sha256_without_line_ending']
assert identity['record']['thread_id']=='01a115c7-af16-7ce0-b046-33cf272f36c6'
paras={p['paragraph_id']:p for p in map(json.loads,(ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8').splitlines())}
baseline=(ROOT/'仙逆.txt').read_text('utf-8').splitlines()
proposal=load(JOB/'patches.proposed.json')
anchors=load(JOB/'patch-anchors.json')['points']
assert len(anchors)==15 and len(proposal['patches'])==14
existing=load(ROOT/'data/editorial/patches.json')
patch_byid={p['patch_id']:p for p in proposal['patches']}
for a in anchors:
    p=paras[a['paragraph_id']]
    old=baseline[a['source_line']-1];new=a['proposed_full_line']
    assert old==a['baseline_full_line']==a['current_critical_full_line']==p['zh_diplomatic']==p['zh_critical']
    assert p['source_line']==a['source_line']
    assert h(old.encode('utf-8'))==a['baseline_line_sha256_utf8_without_eol']==a['current_critical_paragraph_sha256']
    assert h(new.encode('utf-8'))==a['proposed_line_sha256_utf8_without_eol']
    assert not [x for x in existing['patches'] if x.get('source_line')==a['source_line']]
    assert not p['patch_ids']
    if a['edit']:
        e=a['edit'];s,t=e['old_start_0based'],e['old_end_exclusive']
        assert old[s:t]==e['old']
        assert old[:s]+e['new']+old[t:]==new
        assert new[e['new_start_0based']:e['new_end_exclusive']]==e['new']
        q=patch_byid[a['patch_id']]
        assert q['expected']==old and q['replacement']==[new] and q['status']=='proposed'
    else: assert a['point']==2 and old==new and a['patch_id'] is None
    for g in existing['patches']:
        if g['kind']=='replace_global' and g['status']=='approved':
            assert old.count(g['expected'])==new.count(g['expected']),(a['paragraph_id'],g['patch_id'])
assert len({x['source_line'] for x in proposal['patches']})==14
assert len({x['patch_id'] for x in existing['patches']+proposal['patches']})==len(existing['patches'])+14
assert all('\n' not in p['replacement'][0] and '\r' not in p['replacement'][0] for p in proposal['patches'])

# Standard repository validator reads only its configured issue path here.
# The copied combined issues are a generated verification fixture inside this job.
fixture=JOB/'contract-validation'
(fixture/'data/editorial').mkdir(parents=True,exist_ok=True)
issue_bytes=(ROOT/'data/editorial/issues.tsv').read_bytes()
new_issue_lines=(JOB/'issues.proposed.tsv').read_text('utf-8').splitlines()
assert issue_bytes.splitlines()[0].decode('utf-8')==new_issue_lines[0]
combined_issues=issue_bytes+b''.join((s+'\n').encode('utf-8') for s in new_issue_lines[1:])
(fixture/'data/editorial/issues.tsv').write_bytes(combined_issues)
spec=importlib.util.spec_from_file_location('novel_pipeline_checked',ROOT/'scripts/novel_pipeline.py')
sys.path.insert(0,str(ROOT))
pipeline=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pipeline;spec.loader.exec_module(pipeline)
pipeline.ROOT=fixture
config=load(ROOT/'project.json')
active_before=pipeline.validate_patch_ledger(existing,config)
combined=dict(existing);combined['patches']=existing['patches']+proposal['patches']
active_after=pipeline.validate_patch_ledger(combined,config)
assert active_before==active_after

names=list(csv.DictReader((ROOT/'data/nomenclature/name-analysis.tsv').open(encoding='utf-8'),delimiter='\t'))
items=list(csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8'),delimiter='\t'))
successors=list(csv.DictReader((JOB/'name-successors.proposed.tsv').open(encoding='utf-8'),delimiter='\t'))
assert len(successors)==2 and list(successors[0])==list(names[0])
for p in successors:
    assert None not in p
    assert p['status']=='proposed' and p['review_receipt_id']==p['recommended_strategy']==p['pinyin_form']==''
    assert p['name_analysis_id'] not in {x['name_analysis_id'] for x in names}
changes=load(JOB/'nomenclature-successors.proposed.json')['changes']
assert len(changes)==4
for c in changes:
    if c['file'].endswith('name-analysis.tsv'):
        old=next(p for p in names if p['name_analysis_id']==c['key'])
        assert old==c['old_row'] and c['proposed_successor_row'] in successors
        assert c['after_acceptance_lifecycle_only']=={'status':'superseded'}
    else:
        old=next(p for p in items if p['item_id']==c['key'])
        assert old[c['field']]==c['old'] and c['new']!=c['old']
        assert c['old'].split('不确定性：')[0]==c['new'].split('不确定性：')[0]
        assert c['old'].split('；证据锚：')[1]==c['new'].split('；证据锚：')[1]
for line in (JOB/'source-evidence.jsonl').read_text('utf-8').splitlines():
    p=json.loads(line); assert p==paras[p['paragraph_id']]
for p in load(JOB/'payload-manifest.json')['files']:
    assert h((JOB/p['path']).read_bytes())==p['sha256']
subject=h((JOB/'payload-manifest.json').read_bytes())
assert (JOB/'producer.md').read_text('utf-8').count('subject_sha256: '+subject)==1
report={
    'status':'有限机械核验通过；不等于中文C/A或accepted',
    'task_id':identity['record']['thread_id'],
    'locked_input_files_verified':len(locks),
    'points':15,'proposed_replace_line_patches':14,'retained_points':[2],
    'baseline_and_current_critical_exact':True,'stable_paragraph_and_source_line_verified':True,
    'character_spans_and_before_after_hashes_verified':True,
    'existing_same_line_patches':0,'existing_global_occurrence_counts_affected':0,
    'standard_validator':'scripts/novel_pipeline.py:validate_patch_ledger；旧账加14条proposed及本job组合issues，验证成功',
    'new_active_approved_patches':len(active_after)-len(active_before),
    'new_critical_generated':False,'formal_files_written':False,
    'nomenclature_successor_rows':2,'item_notes_exact_old_new_changes':2,
    'source_evidence_rows':len((JOB/'source-evidence.jsonl').read_text('utf-8').splitlines()),
    'subject_sha256':subject,
    'limits':'没有运行M1/M2/M3全项目接受或新critical重建；没有以代码证明意义、声源、人物身份或阅读质量。仅有限契约核验。'
}
(JOB/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
