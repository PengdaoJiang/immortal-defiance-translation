"""本案有限只读核验；只向标准输出输出 JSON，不生成或安装源文。"""
import copy
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-670-container-evidence-20261007-cz/job-01'
P_ID = '01a1168c-5a6a-7ef1-81a9-b9bac646f783'
C_ID = '01a1169f-0001-7d20-a98c-2ef3d29bb9a4'
P_LOCK = 'A497F967616187092722B9906E1AA55A505B9E86F2D0514CD6AD450CBB9EED3F'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def text_sha(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest().upper()

checks = []
def check(name, passed, **detail):
    checks.append(dict(check=name, passed=bool(passed), **detail))

def first_event(folder):
    with (folder / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        return json.loads(f.readline())

for folder, expected, label in [(JOB, C_ID, 'C'), (P, P_ID, 'P')]:
    event = first_event(folder)
    check(label + '真实身份', event == {'type': 'thread.started', 'thread_id': expected}, event=event)
check('P与C身份互异', C_ID != P_ID)
check('本份受审P交接锁', sha(P / 'handoff-locks.json') == P_LOCK, sha256=sha(P / 'handoff-locks.json'))
locks = load(P / 'handoff-locks.json')
for item in locks['outputs']:
    check('P冻结输出:' + item['path'], sha(P / item['path']) == item['sha256'])
for item in locks['inputs']:
    check('P继承输入字节:' + item['path'], sha(ROOT / item['path']) == item['sha256'])
own_inputs = load(JOB / 'input-locks.json')
for item in own_inputs['inputs']:
    check('C输入字节:' + item['path'], sha(ROOT / item['path']) == item['sha256'])

patch = load(P / 'patch-candidate-670P55.json')
record = patch['candidate_patch_record']
replacement = load(P / 'replacement-670P55.json')['source_issue_670']
manifest = [json.loads(line) for line in (ROOT / 'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines()]
by_id = {p['paragraph_id']: p for p in manifest}
critical = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines()
baseline = (ROOT / '仙逆.txt').read_text(encoding='utf-8-sig').splitlines()
positions = defaultdict(list)
for i, line in enumerate(critical, 1):
    positions[line].append(i)
spans = {666: (52, 54), 667: (1, 7), 670: (49, 59), 671: (1, 2)}
selected = [p for p in manifest if (int(p['source_unit_id'][3:]) in spans and spans[int(p['source_unit_id'][3:])][0] <= p['ordinal'] <= spans[int(p['source_unit_id'][3:])][1]) or p['paragraph_id'] == 'SU-000046-P0020']
evidence = []
for p in selected:
    locs = positions[p['zh_critical']]
    check('直接原段:' + p['paragraph_id'], len(locs) == 1 and text_sha(p['zh_critical']) == p['critical_sha256'])
    evidence.append(dict(paragraph_id=p['paragraph_id'], source_line=p['source_line'], critical_physical_lines=locs,
                         exact_text=critical[locs[0]-1], sha256=p['critical_sha256'], patch_ids=p['patch_ids']))
check('直读段数', len(evidence) == 24, count=len(evidence))
for p in load(P / 'source-read-670P55.json')['paragraphs']:
    m = by_id[p['paragraph_id']]
    check('P的20段记录复核:' + p['paragraph_id'], p['exact_text'] == m['zh_critical'] and p['paragraph_sha256'] == m['critical_sha256'] and p['critical_physical_lines'] == positions[m['zh_critical']])

expected = record['expected']
new = record['replacement'][0]
anchor = patch['anchor_attestation']
target = by_id['SU-000670-P0055']
changes = [dict(zero_based_index=i, one_based_index=i+1, old=a, new=b) for i,(a,b) in enumerate(zip(expected,new)) if a != b]
check('基线完整哈希', sha(ROOT / '仙逆.txt') == patch['baseline_sha256'])
check('源行完整锚含缩进', baseline[record['source_line']-1] == expected == target['zh_critical'] == anchor['full_expected_line'])
check('锚行号与物理行分别正确', record['source_line'] == target['source_line'] == anchor['paragraph_manifest_source_line'] == 43243 and positions[expected] == [anchor['critical_physical_line']] == [43244])
check('完整锚行哈希', text_sha(expected) == anchor['expected_line_sha256'] == target['critical_sha256'])
check('完整锚唯一', baseline.count(expected) == critical.count(expected) == 1, baseline_occurrences=baseline.count(expected), critical_occurrences=critical.count(expected))
check('候选尚未出现在当前读本', new not in critical)
check('只替换唯一仙字', len(record['replacement']) == 1 and len(expected) == len(new) and changes == [dict(zero_based_index=4,one_based_index=5,old='仙',new='天')] and expected.count('仙') == 1, differences=changes)
check('两份P载荷原句与候选一致', replacement['current_exact_text'] == expected and replacement['proposed_exact_text'] == new)

ledger = load(ROOT / 'data/editorial/patches.json')
same_line = [p for p in ledger['patches'] if p.get('source_line') == record['source_line']]
global_hits = [dict(patch_id=p['patch_id'],status=p['status'],old_count=expected.count(p['expected']),new_count=new.count(p['expected'])) for p in ledger['patches'] if p['kind'] == 'replace_global' and (p['expected'] in expected or p['expected'] in new)]
check('当前ledger哈希', sha(ROOT / 'data/editorial/patches.json') == patch['current_patches_sha256'])
check('所有状态无同源行补丁', not same_line, same_line_records=same_line)
check('所有状态全局模式均不触碰新旧锚', not global_hits, global_pattern_hits=global_hits)
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline
approved = pipeline.validate_patch_ledger(ledger, pipeline.load_config())
check('标准pipeline现行ledger契约有效', len(approved) == 391, approved_record_count=len(approved))
candidate_doc = copy.deepcopy(ledger)
candidate_doc['patches'].append(record)
try:
    pipeline.validate_patch_ledger(candidate_doc, pipeline.load_config())
    rejection = None
except pipeline.PipelineError as exc:
    rejection = str(exc)
check('未登记候选不能直接追加', rejection is not None and 'unknown issue_id' in rejection, actual_validator_message=rejection)
check('patch候选ID未占正式ledger', record['patch_id'] not in {p['patch_id'] for p in ledger['patches']})
check('候选reason确有冻结引用笔误', 'SU-000667-P0052—P0006' in record['reason'])
check('正确命名与安置证据已在冻结P', 'SU-000666-P0052' in (P/'rework-670P55.md').read_text(encoding='utf-8') and replacement['container_use']['direct_placement_anchor'] == 'SU-000667-P0005' and 'SU-000666-P0054' in replacement['child_endpoint']['continuity_anchors'])

with (ROOT / 'data/nomenclature/items.tsv').open(encoding='utf-8-sig', newline='') as f:
    items = {p['item_id']:p for p in csv.DictReader(f, delimiter='\t')}
with (ROOT / 'data/nomenclature/forms.tsv').open(encoding='utf-8-sig', newline='') as f:
    forms = [p for p in csv.DictReader(f, delimiter='\t') if p['item_id'] in ['NOM-000001','NOM-000091','NOM-000676']]
for item,owner,surface in [('NOM-000001','TERM-0012','仙逆'),('NOM-000091','ENT-0006','天逆珠'),('NOM-000676','ENT-0267','王平')]:
    check('既有端点:' + item, items[item]['canonical_owner_id'] == owner and items[item]['zh_form'] == surface)
snapshot = load(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
check('M2快照锁', sha(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json') == 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA')
check('critical锁', sha(ROOT/'build/zh-critical.txt') == snapshot['source_critical_sha256'] == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0')
check('快照内既有中文projection绑定', snapshot['chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C')

result = dict(artifact_type='670P55独立C有限只读QA', counter_reviewer_task_id=C_ID, producer_task_id=P_ID,
              reviewed_handoff_sha256=P_LOCK, accepted=False, installed=False, read_only=True,
              all_mechanical_checks_pass=all(c['passed'] for c in checks), check_count=len(checks),
              failed_count=sum(not c['passed'] for c in checks), checks=checks,
              direct_read_paragraph_count=len(evidence), direct_source_evidence=evidence,
              endpoint_rows=[items[i] for i in ['NOM-000001','NOM-000091','NOM-000676']], existing_form_rows=forms,
              patch_conflict_scan=dict(total_records=len(ledger['patches']),approved_records=len(approved),
                                      global_records=sum(p['kind']=='replace_global' for p in ledger['patches']),
                                      same_line_records=same_line,global_pattern_hits=global_hits),
              findings=['reason引用笔误留在原冻结稿中；处分见C及difference-dispositions.json。',
                        '候选未登记issue，标准validator拒绝直接追加符合预期；不声称可直接安装。'],
              limits=['仅检查既有F0CA快照字段绑定，未独立重算全项目projection。',
                      '未运行build、补丁施用、M1/M2全项目QA或文学自动裁定。',
                      '全表模式扫描仅核目标锚冲突，不是全表文学审读；脚本不写任何文件。'])
print(json.dumps(result, ensure_ascii=False, indent=2))
raise SystemExit(0 if result['all_mechanical_checks_pass'] else 1)
