"""装配已由本任务写定的判断及逐字证据；不自动裁断文学意义。"""
from pathlib import Path
import csv
import hashlib
import json
import sys

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
TASK = '01a115fc-be34-7d21-b611-cfbd58fbd875'
P = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-04/'
C = 'build/cli-construction/m3-species-persons-counters-20261007-bh/job-01/'
OLD = 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02/'
HOST = {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}

def sha(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest().upper()

def readj(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def dump(name, obj):
    path = JOB / name
    assert path.resolve().is_relative_to(JOB.resolve())
    assert path.name not in HOST and not path.name.endswith('.tmp')
    assert not (JOB / 'handoff-locks.json').exists(), '已冻结'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def table(rel):
    with (ROOT / rel).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def lock(rel):
    data = (ROOT / rel).read_bytes()
    return {'path': rel, 'sha256': sha(data), 'bytes': len(data)}

def record_hash(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')))

def main():
    assert not (JOB / 'handoff-locks.json').exists(), '已冻结'
    with (JOB / 'stdout.jsonl').open(encoding='utf-8') as f:
        first = f.readline().rstrip('\r\n')
    event = json.loads(first)
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    dump('identity-evidence.json', {'producer_task_id': TASK, 'source': '本job的stdout.jsonl首条事件', 'event': event, 'event_line_utf8_without_newline_sha256': sha(first), 'notes': '宿主动态日志未修改，不锁日志后续增长字节。'})
    expected = {
        '仙逆.txt': '0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3',
        'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
        'data/editorial/patches.json': '7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA',
        P+'handoff-locks.json': 'B42BEFEEC49CB41DF7096BBCD9975B0C28ECC71F069E2C45C229155054FA942A',
        C+'handoff-locks.json': '1367A9DDDB486FA0A1590EF4C29162320D215B82EE25ABDBA1902D11313EE4EE',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
        'data/nomenclature/items.tsv': '79EAC255A448A7C89413F83FFC1D2EAD75B05B4D21AA9602951AA2F04ED317E6',
        'data/nomenclature/chinese-origins.tsv': '5AF334BC91D8590EECC456420B7B13BAE9634D3C38D40078108DD3C0478ABC21',
        P+'species-production.md': '255F004B32CFEE16D723A1C519B2563B5FA4DAC5A4479F22C7F098F5AF9A32E7',
        P+'naming-decisions-final.md': 'F900FFF6F16BAD9AB62E6704F70FDA6BA412D1BD3E40E478A51DF4BBFF9958E8',
        P+'production-subject.json': '1BE7DB5D74BF2386CDB37116720136E6887EB73E91D1985234AED4A9D467DB10',
        C+'counter-review.md': '22856D944FEF458D0A556DECB885F96486E06B5E94A029DE3AE1321655D7FE1A',
        C+'review-subject.json': '423D3D5E2A8A9DE70D58F08510C09A9DCD23ADA4CFDDF2E63A53AABD01FBF23F',
        OLD+'species-production.md': '0675DAA0D930A61DE68C9A5A44572EE26EA183FA0EECF186445315A24001674A'
    }
    for rel, digest in expected.items():
        assert lock(rel)['sha256'] == digest, rel
    additional = [
        'AGENTS.md', 'data/governance/schema.md', 'docs/editorial/codex-governance.md',
        'data/nomenclature/schema.md', 'scripts/novel_pipeline.py', 'data/editorial/issues.tsv',
        'data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md',
        'data/nomenclature/dossiers.tsv', 'data/research/sources.tsv',
        'data/nomenclature/batches/M2-N1-0006.m2-repair-20260828.producer.json',
        'data/nomenclature/batches/M2-N1-0116.m2-repair-20260828.producer.json',
        'data/nomenclature/discovery/r1-20261004-items-0001-1100-external-screening.dispositions.json',
        'data/nomenclature/discovery/r1-20261004-items-2201-3317-external-screening.producer.md'
    ]
    snapshot = readj(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    dump('input-locks.json', {'producer_task_id': TASK, 'accessed_at': '2026-10-07', 'inputs': [lock(x) for x in list(expected)+additional], 'snapshot_declared_chinese_projection_sha256': snapshot['chinese_projection_sha256'], 'limits': '文件锁不是逐行实读声明。只消费派单七点、直接照应、有效记录与补丁契约；未安装提案不充现行读本。入口文本使用宿主所摘，不重读该页历史。'})
    paragraphs = [json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines()]
    by_anchor = {p['paragraph_id']: p for p in paragraphs}
    spans = [(56,12,25),(57,1,9),(124,43,64),(382,30,71),(383,1,13),(619,21,60),(620,1,9),(740,37,41),(741,1,5),(744,49,58),(744,69,75),(798,24,50),(1098,30,48),(1112,1,11),(1181,38,59)]
    chosen = [p for p in paragraphs if any(p['source_unit_id']==f'SU-{su:06}' and a<=p['ordinal']<=b for su,a,b in spans)]
    evidence_lines = ''.join(json.dumps(p, ensure_ascii=False)+'\n' for p in chosen)
    (JOB/'direct-evidence.jsonl').write_text(evidence_lines, encoding='utf-8', newline='\n')
    evidence_md = ['# 本次直接正文证据', '', '来源：SRC-LOCAL-CRITICAL；访问日期：2026-10-07。B571现行读本；源行指不可变底本。此处均为本任务实际展示核读的连续范围，不计上游全书阅读。', '']
    for p in chosen:
        evidence_md += [f"## {p['paragraph_id']}（源行{p['source_line']}）", '', p['zh_critical'].lstrip(), '']
    (JOB/'direct-evidence.md').write_text('\n'.join(evidence_md), encoding='utf-8', newline='\n')
    dump('reading-scope.json', {'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at': '2026-10-07', 'continuous_ranges': [{'source_unit_id': f'SU-{su:06}', 'first_ordinal': a, 'last_ordinal': b} for su,a,b in spans], 'actual_evidence_paragraphs': len(chosen), 'additional_navigation': '700—797单元只定向检索皮甲取得链，命中后补读740、741、744列明连续范围；未声称通读该区间。两项后继检索以现行items/chinese-origins/dossiers的对应ID和有效档案记录为主，另查attempts/discovery相应ID、ZHOR-004197、墨晶兽、吉每吞；没有搜其他job未交稿。', 'upstream_locators': [{'path': P+'naming-decisions-final.md', 'lines': [25,31,32,34,35,38]}, {'path': C+'counter-review.md', 'lines': [39,40,42,43,46]}, {'path': OLD+'species-production.md', 'lines': [21,83,137,169,189]}], 'unexamined_scope': '全书族类史、TP/N0旧义务、506P2、841P39、343P11以及与七点无关的命名来源。'})
    authored = readj(JOB/'decisions.authored.json')
    baseline = (ROOT/'仙逆.txt').read_text(encoding='utf-8-sig').splitlines()
    ledger = readj(ROOT/'data/editorial/patches.json')
    patches, anchors, issues = [], [], []
    for d in authored['source_decisions']:
        p = by_anchor[d['anchor']]
        old_line = baseline[p['source_line']-1]
        assert old_line == p['zh_diplomatic'] == p['zh_critical']
        old_hash = sha(old_line)
        assert old_hash == p['diplomatic_sha256'] == p['critical_sha256']
        same_line = [x for x in ledger['patches'] if x.get('source_line') == p['source_line']]
        assert not same_line and not p['patch_ids']
        a = {'anchor': d['anchor'], 'source_line': p['source_line'], 'baseline_sha256': expected['仙逆.txt'], 'baseline_entire_line': old_line, 'baseline_line_utf8_without_newline_sha256': old_hash, 'critical_before': p['zh_critical'], 'critical_before_sha256': p['critical_sha256'], 'existing_same_source_line_patches': same_line, 'existing_paragraph_patch_ids': p['patch_ids'], 'dependency_note': '现行7A44补丁表无同源行补丁，该段无全局补丁命中；不覆盖旧补丁。如主任务安装时此行发生新变化，须重新核依赖及失效范围。', 'disposition': d['disposition']}
        if d['new'] is None:
            a.update({'new': None, 'patch_id': None, 'retained_expression': d['old']})
        else:
            if 'context_old' in d:
                assert old_line.count(d['context_old']) == 1
                start = old_line.index(d['context_old']) + d['context_old'].index(d['old'])
            else:
                starts = [i for i in range(len(old_line)) if old_line.startswith(d['old'], i)]
                start = starts[d['occurrence']-1]
            end = start + len(d['old'])
            new_line = old_line[:start]+d['new']+old_line[end:]
            patch_id = f"PATCH-M1-M3-SPECIES-BY-L{p['source_line']}"
            issue_id = f"ISSUE-M1-M3-SPECIES-BY-L{p['source_line']}"
            a.update({'patch_id': patch_id, 'old': d['old'], 'new': d['new'], 'old_start_codepoint_0': start, 'old_end_codepoint_0_exclusive': end, 'new_start_codepoint_0': start, 'new_end_codepoint_0_exclusive': start+len(d['new']), 'start_column_1': start+1, 'critical_after_proposed': new_line, 'critical_after_proposed_sha256': sha(new_line), 'new_baseline_layer_entire_line': new_line})
            patches.append({'patch_id': patch_id, 'issue_id': issue_id, 'status': 'proposed', 'kind': 'replace_line', 'source_line': p['source_line'], 'expected': old_line, 'replacement': [new_line], 'reason': d['reason'], 'depends_on': []})
            issues.append([issue_id, 'high', 'referent', 'proposed', str(p['source_line']), d['old'], d['new'], 'high', d['anchor']+'；见本job中文生产稿及直接证据', '仅局部P提案；未反审、未裁定、未安装'])
        anchors.append(a)
    dump('source-anchors.json', {'position_convention': 'Unicode码点零起点、右端不含；包含底本两个全角缩进。整行哈希均UTF-8且不含换行符。', 'anchors': anchors})
    dump('source-patches.proposed.json', {'schema_version': 1, 'baseline_sha256': expected['仙逆.txt'], 'application_model': ledger['application_model'], 'policy': '本job仅四个拟增补丁；均为proposed，另经真实C/A及主任务正式登记后才可采用。', 'patches': patches})
    header = (ROOT/'data/editorial/issues.tsv').read_text(encoding='utf-8-sig').splitlines()[0]
    issue_text = header+'\n'+''.join('\t'.join(x)+'\n' for x in issues)
    (JOB/'source-issues.proposed.tsv').write_text(issue_text, encoding='utf-8', newline='\n')
    items, origins, dossiers = table('data/nomenclature/items.tsv'), table('data/nomenclature/chinese-origins.tsv'), table('data/nomenclature/dossiers.tsv')
    successors = []
    for d in authored['nomenclature_decisions']:
        item = next(x for x in items if x['item_id']==d['item_id'])
        origin_rows = [x for x in origins if x['item_id']==d['item_id']]
        dossier_rows = [x for x in dossiers if x['item_id']==d['item_id']]
        active_dossier = next(x for x in dossier_rows if x['stage']=='M2' and x['status']=='accepted')
        dossier_doc = readj(ROOT/active_dossier['dossier_path'])
        old_record = next(x for x in dossier_doc['item_records'] if x['item_id']==d['item_id'])
        entry = {'item_id': d['item_id'], 'status': 'proposed', 'item_old': item, 'item_old_canonical_json_sha256': record_hash(item), 'origin_rows_observed': origin_rows, 'dossier_rows_observed': dossier_rows, 'active_dossier_item_old': old_record, 'active_dossier_path': active_dossier['dossier_path'], 'effective_successor_check': '对应现行表和有效档案中仍保该错句；未找到解决争议的有效后继。历史superseded行不充新证据；此项不包括其他任务私有未交稿。', 'preserve_item_fields': ['item_id','zh_form','kind','canonical_owner_id'], 'limits': d['limits']}
        if d['item_id']=='NOM-000117':
            new_notes = item['notes']
            for old, new in d['notes_substitutions']:
                assert new_notes.count(old)==1
                new_notes = new_notes.replace(old,new)
            new_sense = old_record['novel_sense']
            for old,new in d['dossier_field_substitutions']['novel_sense']:
                assert new_sense.count(old)==1
                new_sense = new_sense.replace(old,new)
            entry.update({'item_changes': {'notes': {'old': item['notes'], 'new': new_notes}}, 'dossier_passage_successor': {'novel_sense': {'old': old_record['novel_sense'], 'new': new_sense}}, 'claim_successor': None, 'retained_supported_claim_ids': ['ZHOR-006200']})
        else:
            old_claim = next(x for x in origin_rows if x['claim_id']=='ZHOR-004197')
            new_notes = item['notes']
            for old,new in [(old_record['novel_sense'],d['new_novel_sense']),(old_record['uncertainty_confidence'],d['new_uncertainty']),('证据锚：SU-001098-P0041。','证据锚：SU-001098-P0040—P0042；声源对照SU-001112-P0003—P0011。')]:
                assert new_notes.count(old)==1
                new_notes = new_notes.replace(old,new)
            excerpt = '\n'.join(by_anchor[f'SU-001098-P{n:04}']['zh_critical'].lstrip() for n in [40,41,42])
            new_claim_fields = {'item_id': d['item_id'], 'claim_type': old_claim['claim_type'], 'lineage': old_claim['lineage'], 'claim_text': d['new_novel_sense'], 'source_id': 'SRC-LOCAL-CRITICAL', 'locator': d['new_locator'], 'evidence_excerpt_or_fact': excerpt, 'accessed_at': '2026-10-07', 'notes': d['new_claim_notes']}
            entry.update({'item_changes': {'notes': {'old': item['notes'], 'new': new_notes}}, 'dossier_passage_successor': {'novel_sense': {'old': old_record['novel_sense'], 'new': d['new_novel_sense']}, 'uncertainty_confidence': {'old': old_record['uncertainty_confidence'], 'new': d['new_uncertainty']}}, 'claim_successor': {'supersedes_claim_id_if_adopted': 'ZHOR-004197', 'old_record': old_claim, 'new_fields': new_claim_fields, 'claim_id': None, 'evidence_receipt_id': None, 'status': 'proposed', 'adoption_note': '旧行及锁定档案不覆盖；本提案不是supported记录。正式编号、生命周期和新证据链由主任务受控登记。'}, 'retained_supported_claim_ids': []})
        successors.append(entry)
    dump('nomenclature-successors.proposed.json', {'producer_task_id': TASK, 'accepted': False, 'successors': successors, 'policy': '只后继具体本书义说明；旧文学档案与收据不改，正式采用须真实且互异的P/C/A。新外源结论、ID合并与全史重写均不在本包。'})
    print(json.dumps({'outputs_assembled': True, 'evidence_paragraphs': len(chosen), 'patch_proposals': len(patches), 'retained_source_anchors': 1, 'note_successors': len(successors), 'accepted': False}, ensure_ascii=False))

if __name__ == '__main__':
    main()
