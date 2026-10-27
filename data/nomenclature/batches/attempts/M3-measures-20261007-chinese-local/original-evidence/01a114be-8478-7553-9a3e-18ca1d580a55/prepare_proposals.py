"""只摘存已读段、生成局部提案并调用既有格式验证；不生成或安装定本。"""
import csv
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
assert ROOT == Path('.')
assert not (JOB / 'handoff-locks.json').exists(), '已冻结，禁止重写'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def put(name, value):
    p = JOB / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
def read(name): return json.loads((ROOT / name).read_text(encoding='utf-8'))

BASE = '0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3'
CRIT = 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
PARA = '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD'
C = 'build/cli-construction/m3-measures-complete-counter-20261007-aj/job-01/'
P = 'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/'
expected = {'仙逆.txt': BASE, 'build/zh-critical.txt': CRIT, 'build/manifests/paragraphs.jsonl': PARA,
 C+'handoff-locks.json': 'F86DE4B3310782DDF213F875E209E92F43EBDA0346492EE2CFE76CD0342B4AA8',
 C+'counter-review.md': 'CFC219A39543A35404FB39294ACFB33225894E76FC74CDDF4A6F001F57141482',
 P+'handoff-locks.json': 'E404DEAE7FFA16824537685D9840EB3C440A004E770F7F8E1C9F52DF3F93E463'}
for name, value in expected.items(): assert sha(ROOT/name) == value, name
c_context_lock = next(x['sha256'] for x in read(C+'handoff-locks.json')['outputs'] if x['path']=='reviewed-context.jsonl')
assert sha(ROOT/C/'reviewed-context.jsonl') == c_context_lock
identity_line = (JOB/'stdout.jsonl').open(encoding='utf-8').readline().rstrip('\r\n')
identity = json.loads(identity_line)
assert identity['type']=='thread.started' and identity['thread_id']=='01a114be-8478-7553-9a3e-18ca1d580a55'
put('identity.json', {'producer_task_id': identity['thread_id'], 'source': 'stdout.jsonl:first-line', 'event': identity, 'event_text_sha256': hashlib.sha256(identity_line.encode()).hexdigest().upper()})
inputs = list(expected) + ['AGENTS.md','schemas/chinese-alignment-record.schema.json','scripts/novel_pipeline.py','project.json','data/editorial/patches.json','data/editorial/issues.tsv',C+'reviewed-context.jsonl','data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md']
inputs += ['data/alignment/carryover/m3-local-three-20261006/'+n for n in ['producer.md','counter-review.md','adjudication.md','minimal-additions.json']]
put('input-locks.json', {'path_base': str(ROOT), 'access_date': '2026-10-07', 'locks': [{'path': n, 'sha256': sha(ROOT/n)} for n in inputs], 'missing_requested_path': 'data/alignment/schema.md', 'reading_limits': '旧三字C/A仅读开头30行；其余阅读边界见producer.md。整件锁定不表示全文读过；当前入口由宿主摘入。'})
rows = [json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines()]
byid = {x['paragraph_id']:x for x in rows}
base_lines = (ROOT/'仙逆.txt').read_text(encoding='utf-8').splitlines()
ranges = [(125,20,33),(1850,48,55),(1850,25,29),(1850,1,4),(1849,1,48),(1567,17,33),(1858,45,54),(1859,1,12),(1969,1,27)]
read_ids = {x['paragraph_id'] for x in rows if any(x['source_unit_id']==f'SU-{u:06d}' and lo<=x['ordinal']<=hi for u,lo,hi in ranges)}
searches = [
 (r'办个时辰|半个时辰后|不但一炷香|不到一炷香的时间|数白丈|数百丈之宽|尽百丈|近百丈一般|几百丈一般|数百万战场|数百里.*战场',15),
 (r'尽百丈|近百丈一般|几百丈一般|数白丈|数百丈之宽|不但一炷香|不到一炷香的时间|数百万战场',None),
 (r'尽(百|千|万|十|数)|近百丈|仅百丈',22),
 (r'近百丈',8),(r'(?<!无)尽[百千万十][丈里尺寸倍]',8),(r'仅百丈',8),
 (r'数百丈.{0,3}宽|宽.{0,3}数百丈',8),(r'(化作|化为|形成|膨胀).{0,25}近百丈',8),(r'不但.{0,6}(时间|时辰|一炷香)',8),
 (r'半个时辰后，光柱再现',1),(r'半个时辰后，他已然飞出三千里',1),(r'半个时辰后，一夜摸索',1),
 (r'不到一炷香的时间，这几十个魂魄',1),(r'数百丈',2),(r'数十丈之宽',1),(r'数丈之宽',1)]
search_records = []
for pattern, limit in searches:
    hits = [x for x in rows if re.search(pattern,x['zh_critical'])]
    shown = hits if limit is None else hits[:limit]
    ids = [x['paragraph_id'] for x in shown]
    read_ids.update(ids)
    search_records.append({'pattern':pattern,'display_limit':limit,'displayed_complete_paragraph_ids':ids})
extra = [x for x in rows if x['source_unit_id'] in {'SU-001848','SU-001849','SU-001850','SU-001858','SU-001859','SU-001969'} and re.search(r'一炷香|数千|数万|数百|数百万', x['zh_critical'])]
read_ids.update(x['paragraph_id'] for x in extra)
selected = [x for x in rows if x['paragraph_id'] in read_ids]
for x in selected:
    assert x['zh_diplomatic']==base_lines[x['source_line']-1]
    assert hashlib.sha256(x['zh_critical'].encode()).hexdigest().upper()==x['critical_sha256']
(JOB/'read-context.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in selected),encoding='utf-8')
decisions = [
 ('SU-000125-P0030','办个时辰','半个时辰','P0026约一个时辰后交地图，P0030回返仍等待，P0032看了一会后离开；半与办音同，书内相同时间框架可证，保半时辰回返而非办事一时辰。'),
 ('SU-001850-P0052','不但一炷香','不到一炷香','听战者回述很快传来厮杀声、厮杀便结束；P0051强调时间短，P0027亦述时间不多；不但无递进后件，书内不到一炷香的时间……便构式直接可比，保人物听觉估计而非全知计时。'),
 ('SU-001567-P0029','数白丈之宽','数百丈之宽','同句万丈之长与数白丈之宽并列度量，缩小两圈后仍为巨箭；白不能在数与丈间作数位，百为最小一字复原，保数百的约量及宽度，不另算缩放比或直径。'),
 ('SU-001859-P0007','数百万战场外','数百里战场外','同单元P0001写战场波及数百里，P0012重称这数百里的战场；P0007承同一战场且后接不足千里的外部位置，故仅将万校里，非补一个缺失单位，不增人数或距离。')]
patches=[]
anchors=[]
ledger=read('data/editorial/patches.json')
c_rows={x['paragraph_id']:x for x in [json.loads(s) for s in (ROOT/C/'reviewed-context.jsonl').read_text(encoding='utf-8').splitlines()]}
for pid,old,new,reason in decisions:
    x=byid[pid]; line=x['source_line']; tag=f'M3-MEASURES-20261007-L{line}'
    assert x==c_rows[pid] and x['patch_ids']==[]
    assert x['zh_critical']==base_lines[line-1] and base_lines[line-1].count(old)==1
    assert len(old)==len(new) and sum(a!=b for a,b in zip(old,new))==1
    assert not any(p.get('source_line')==line for p in ledger['patches'])
    patches.append({'patch_id':'PATCH-'+tag,'issue_id':'ISSUE-'+tag,'status':'proposed','kind':'replace_text','source_line':line,'expected':old,'replacement':new,'expected_occurrences':1,'reason':reason})
    anchors.append({'paragraph_id':pid,'baseline_sha256':BASE,'source_line':line,'baseline_full_line':base_lines[line-1],'baseline_line_sha256':x['diplomatic_sha256'],'current_critical_sha256':x['critical_sha256'],'expected':old,'start_char_0based':base_lines[line-1].index(old),'replacement':new,'proposed_full_line':base_lines[line-1].replace(old,new),'patch_id':'PATCH-'+tag,'disposition':'proposed'})
x=byid['SU-001969-P0003']
assert x==c_rows[x['paragraph_id']]
anchors.append({'paragraph_id':x['paragraph_id'],'baseline_sha256':BASE,'source_line':x['source_line'],'baseline_full_line':x['zh_diplomatic'],'baseline_line_sha256':x['diplomatic_sha256'],'current_critical_sha256':x['critical_sha256'],'expected':'尽百丈','replacement':None,'patch_id':None,'disposition':'unresolvable-proposal','reason':'近百丈较顺但不足以排定近、仅或保字勉读；P0019百丈是另一作用范围。保尽字，数量精度明示未决。'})
doc={'schema_version':1,'baseline_sha256':BASE,'application_model':'line-anchored-first-then-ordered-global','policy':'仅本次四条proposed；不是正式全表，未应用。','patches':patches}
put('patch-proposals.json',doc)
put('scope-anchors.json',{'producer_task_id':identity['thread_id'],'critical_sha256':CRIT,'paragraphs_sha256':PARA,'anchors':anchors,'actual_read_paragraph_count':len(selected),'actual_read_paragraph_ids':[x['paragraph_id'] for x in selected],'local_ranges':ranges,'bounded_searches':search_records,'local_search_extra_ids':[x['paragraph_id'] for x in extra],'limits':'仅列实际完整显示并阅读的段；检索命中数量不作未显示全文已读或全书无异文证明。C原422段未继承为本P阅读。'})
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('local_pipeline',ROOT/'scripts/novel_pipeline.py')
pipeline=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pipeline;spec.loader.exec_module(pipeline)
issues_path=JOB/'data/editorial/issues.tsv';issues_path.parent.mkdir(parents=True,exist_ok=True)
with issues_path.open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(pipeline.ISSUE_HEADER)
    for p in patches: w.writerow([p['issue_id'],'medium','wrong-character','proposed',str(p['source_line']),p['expected'],p['replacement'],'high',p['reason'],'仅局部候选四行，禁止替换正式全表；完整竞争读法及限度见producer.md。'])
pipeline.ROOT=JOB
approved=pipeline.validate_patch_ledger(doc,read('project.json'))
assert approved==[]
assert all(sha(ROOT/n)==h for n,h in expected.items())
put('mechanical-checks.json',{'standard_function':'scripts/novel_pipeline.py::validate_patch_ledger','pipeline_sha256':sha(ROOT/'scripts/novel_pipeline.py'),'scope':'模块ROOT仅在本进程指向job，读取局部候选四行issue；未改代码；仅验证proposed格式','proposed_count':len(patches),'approved_return_count':len(approved),'exact_baseline_anchors_checked':4,'single_character_replacements_checked':4,'same_paragraph_as_locked_C':5,'applied_count':0,'critical_generated':False,'full_project_transaction_run':False,'actual_read_paragraph_count':len(selected),'root_binding_after':expected})
print(json.dumps({'proposals':len(patches),'unresolvable':1,'read_paragraphs':len(selected),'standard_validation':'passed; 0 approved / 0 applied'},ensure_ascii=False))
