"""Reproduce this counter-review's local replacement, using the locked standard validator.

Only local job files are written, through apply_patch. No external fetches or formal writes.
--write creates files once; the default verifies the delivered bytes and prints validation.
"""
from __future__ import annotations

import argparse
import collections
import copy
import csv
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
sys.path.insert(0, str(ROOT))
P = ROOT / 'build/cli-construction/resume-m2-middle527-split-20261004-g/job-01'
SELF_TASK = '01a10519-e6ab-7860-b45e-a1a5bac2816f'
P_TASK = '01a104cb-7188-7410-8ba0-6635e71b6673'
LOCKS = {
    P / 'handoff.md': 'AA0886799059D88AEC235987DB07860EE9A60FF0B68E949DF66464200C18B8D2',
    P / 'generate_payload.py': '2E356F3ACB04DBB6A1ED18F1C558B4AC646DDDF9CE28B1BE6741BAA5C40FCC30',
    P / 'payload/chinese-origins.tsv': '388EFAB16A5AF3FBDB7ECCCBD7B3560E007568F798C3F8F1153337FC1CD00CFA',
    P / 'payload/sources.tsv': 'BB7B3DBCD889F8E59289AE16A78B08A2121414A71E041DC6FBCEFAB1AD5E60D0',
    P / 'payload/input-dispositions.fragment.json': '367A1CE16F0BEFD2C92CA822556CDDA3BECFFDD14ED76BAC9CD245D38840BF35',
}

# These are counter-review judgments implementing the already locked C/A, not new research.
CORRECTED_NOTES = {
    'NOM-001101': '本书义：闪雷族中受敬称的第二步修士周天子，前往雷晶殿冲击榜位，并因任务玉简与王林发生冲突。称名以周天子整体记录；子可作号尾比较，但1321P51—52只证明人物称名，不证明周天／子切分，不确定其是否周姓。义界：不按皇帝义天子或周天运转释此人名，也不凭本背景排除姓—名结构。授号史、本名与确切词界未证。证据锚：SU-001321-P0051、SU-001321-P0052。',
    'NOM-001229': '本书义：修真联盟昔日太上长老、重玄子师长龙磐子的整体称名；其寿尽坐化传闻被当场重现推翻。子只作可能号式后缀的比较背景；不把龙磐确定为道号核心，不凭该字排除龙姓结构，也不补授号史。与龙形盘绕、重玄子及泛称联盟长老分开。证据锚：SU-001540#heading。',
    'NOM-001236': '本书义：被烨寞封印、获释后化血色红影冲出的强者自报赤魂子；他以被释放之恩抵消对王林的杀意，不等于受其控制。赤魂子按整体称名保留，子仅作号式后缀比较；血影与自报不足以证明赤魂是确定的道号核心、宗教典源或授号缘由。不把人物并为泛称赤红魂魄。证据锚：SU-001576-P0051。',
    'NOM-001599': '本书义：罗天远古修真家族第九长老一木子的整体称名；以青衣老者形象出场并使用木系神通。称名可能呈号式，子只提供后缀比较；不据一字判其姓一，也不反向排除未证的姓氏可能，不据木术确证号源。第九是长老序位，不进入称名；数量一木、普通木子及其他子尾人物不并入。证据锚：SU-000920-P0036。',
    'NOM-001855': '本书义：云天内宗五品炼丹大师欧阳子的稳定整体称名；他为上一任掌门首徒，主动放弃权势而专心炼丹，并自创祭丹法。子只作号式比较；208P23—24未明示道号，不将其写成已确认的炼丹师道号，不据此排除欧阳复姓，也不肯定欧阳姓、单名子。不另造俗名；欧阳家的儿子这一普通描述不属本项。证据锚：SU-000208-P0023、SU-000208-P0024。',
    'NOM-002024': '本书义：仙卫之术模仿古神、偏重肉身，与封印仆从之法有别（SU-000878-P0001—P0004）；塔山的仙卫之术虽将元神融散于体内，仍有神智（SU-000940-P0010）。构形：[仙卫傀儡]＋[之]＋[术]；仙卫之术是当地短称。义界：制造法、控制仆从的封印法、仙卫产物各自分开；塔山的状态不概括为早期碎玉仙卫及所有成功或失败炼制品的统一规则。元神词义背景不担保炼制、忠诚和神智法则。首锚仍为SU-000878-P0001，神智论断准确附后见SU-000940-P0010，不写为878本章已述。',
}

INTERFACES = {
    'NOM-001164': (71, 77, 'IFACE-SHISHI-LIU-TIE', ['SU-001406-P0063', 'SU-001406-P0065', 'SU-001406-P0066', 'SU-001406-P0067', 'SU-001406-P0068']),
    'NOM-001614': (79, 85, 'MOE-CALL-WIND-RAIN', ['SU-001308-P0039', 'SU-001308-P0040', 'SU-001308-P0041', 'SU-001308-P0042', 'SU-001308-P0043', 'SU-001308-P0044', 'SU-001308-P0045']),
    'NOM-001734': (87, 93, 'MOE-REINCARNATION', ['SU-000256-P0049', 'SU-000812-P0037']),
    'NOM-001962': (95, 101, 'IFACE-CHINESETHOUGHT-YINYANG', ['SU-000425-P0015', 'SU-000425-P0016', 'SU-000425-P0017']),
}

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def jread(path):
    return json.loads(path.read_text(encoding='utf-8'))

def tsv(path):
    with path.open(encoding='utf-8', newline='') as fh:
        reader = csv.DictReader(fh, delimiter='\t')
        return reader.fieldnames, list(reader)

def tsv_bytes(fields, rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8')

def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def import_locked(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def ref(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes())}

def locked_runtime():
    summary = jread(P.parent / 'summary.json')
    p_job = next(x for x in summary['jobs'] if x['task_id'] == P_TASK)
    assert p_job['status'] == 'completed' and p_job['exit_code'] == 0
    events = []
    for line in (P / 'stdout.jsonl').read_text(encoding='utf-8').splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get('type') in {'thread.started', 'turn.completed', 'turn.failed', 'error'}:
            events.append(event)
    assert events[0] == {'type': 'thread.started', 'thread_id': P_TASK}
    assert events[-1]['type'] == 'turn.completed'
    assert not any(e['type'] in {'turn.failed', 'error'} for e in events)
    first = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8').readline())
    assert first == {'type': 'thread.started', 'thread_id': SELF_TASK}
    return p_job['status']

def apply_patch_bytes(path, data):
    """Use bounded apply_patch arguments to respect the Windows argv size limit."""
    assert path.resolve().is_relative_to(JOB)
    assert path.name not in {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}
    existing = path.read_bytes() if path.exists() else b''
    if existing == data:
        return
    assert data.startswith(existing), f'refusing to overwrite differing output: {path}'
    launcher = Path(shutil.which('apply_patch') or '')
    body = launcher.read_text(encoding='utf-8')
    match = re.search(r'"%~dp0([^"\r\n]+)"\s+--codex-run-as-apply-patch', body)
    assert match, 'cannot locate the existing apply_patch executable'
    exe = (launcher.parent / match.group(1)).resolve()
    text = data[len(existing):].decode('utf-8')
    assert text.endswith('\n')
    chunks = []
    current = []
    size = 0
    for line in text.splitlines():
        if current and size + len(line) > 10000:
            chunks.append(current)
            current, size = [], 0
        assert len(line) < 16000, 'one line exceeds the bounded patch size'
        current.append(line)
        size += len(line) + 2
    if current:
        chunks.append(current)
    last_line = existing.decode('utf-8').splitlines()[-1] if existing else None
    for chunk in chunks:
        added = ''.join('+' + line + '\n' for line in chunk)
        if last_line is None:
            patch = '*** Begin Patch\n*** Add File: ' + path.as_posix() + '\n' + added + '*** End Patch\n'
        else:
            patch = '*** Begin Patch\n*** Update File: ' + path.as_posix() + '\n@@\n ' + last_line + '\n' + added + '*** End of File\n*** End Patch\n'
        assert len(patch.encode('utf-16-le')) < 60000
        result = subprocess.run([str(exe), '--codex-run-as-apply-patch', patch], capture_output=True, cwd=JOB)
        if result.returncode:
            raise RuntimeError(result.stderr.decode('utf-8', errors='replace') + result.stdout.decode('utf-8', errors='replace'))
        last_line = chunk[-1]
    assert path.read_bytes() == data, f'apply_patch byte mismatch: {path}'

def replace_payload(producer, pipeline):
    for path, expected in {**producer.EXPECTED, **LOCKS}.items():
        assert sha(path.read_bytes()) == expected, path
    fragment = jread(P / 'payload/input-dispositions.fragment.json')
    original = copy.deepcopy(fragment)
    fields, claims = tsv(P / 'payload/chinese-origins.tsv')
    source_fields, sources = tsv(P / 'payload/sources.tsv')
    old_claims = copy.deepcopy(claims)
    projection = jread(producer.PROJECTION)
    projected = {row['input_id']: row for row in projection['inputs']}
    _, item_rows = tsv(producer.ITEMS)
    items = {row['item_id']: row for row in item_rows}
    _, forms = tsv(producer.FORMS)
    _, existing_sources = tsv(producer.BASE_SOURCES)
    anchors = producer.load_anchors()
    assert isinstance(anchors, dict)
    for path, expected in {e['path']: e['sha256'] for g in fragment['dispositions'] for e in g['evidence']}.items():
        assert sha((ROOT / path).read_bytes()) == expected, path
    text_cache = {}
    def lines(path):
        if path not in text_cache:
            text_cache[path] = (ROOT / path).read_text(encoding='utf-8').splitlines(keepends=True)
        return text_cache[path]
    def scope_text(scope):
        result = ''.join(lines(scope['artifact']['path'])[scope['start_line']-1:scope['end_line']])
        assert sha(result.encode('utf-8')) == scope['sha256']
        return result
    # Verify all current positive locks, without expanding negative literary text.
    for group in fragment['dispositions']:
        if group['mode'] == 'reuse':
            member = group['inherited_chain']['members'][0]
            scope_text(member['reviewed_scope'])
            assert member['name_analysis_ids'] == [] and member['external_claims'] == []
    six_c = producer.SIX_C
    six_a = producer.SIX_A
    six_lines = lines(six_c['path'])
    six_a_lines = lines(six_a['path'])
    group_by_item = {g['input_ids'][0].removeprefix('item:'): g for g in fragment['dispositions']}
    row_by_item = collections.defaultdict(list)
    for c in claims:
        row_by_item[c['item_id']].append(c)

    for item_id, new_note in CORRECTED_NOTES.items():
        group = group_by_item[item_id]
        old_note = items[item_id]['notes']
        prefix = '当前候选items.notes（原样）=' + old_note
        assert group['in_book_interpretation'].startswith(prefix)
        group['in_book_interpretation'] = '当前采用中文义与限制=' + new_note + group['in_book_interpretation'][len(prefix):]
        for claim in row_by_item[item_id]:
            old = '当前items.notes=' + old_note
            assert old in claim['notes']
            claim['notes'] = claim['notes'].replace(old, '当前采用中文义与限制=' + new_note, 1)
        if item_id == 'NOM-002024':
            extra = [f'SU-000878-P{i:04d}' for i in range(1, 5)] + ['SU-000940-P0010']
        elif item_id == 'NOM-001101':
            extra = ['SU-001321-P0051', 'SU-001321-P0052']
        elif item_id == 'NOM-001855':
            extra = ['SU-000208-P0023', 'SU-000208-P0024']
        else:
            extra = []
        old_anchors = {x['anchor']: x for x in group['local_anchors']}
        for anchor in extra:
            old_anchors[anchor] = {'anchor': anchor, 'sha256': sha(anchors[anchor].encode('utf-8'))}
        group['local_anchors'] = list(old_anchors.values())
        group['inherited_chain']['members'][0]['local_anchors'] = copy.deepcopy(group['local_anchors'])

    for item_id, (start, end, source_key, extra) in INTERFACES.items():
        group = group_by_item[item_id]
        section_lines = six_lines[start-1:end]
        section = ''.join(section_lines)
        adopted = next(l.strip().removeprefix('**建议采用文字：**') for l in section_lines if l.startswith('**建议采用文字：**'))
        bridge = next(l.strip().removeprefix('**来源支持与当地桥接。**') for l in section_lines if l.startswith('**来源支持与当地桥接。**'))
        limit = section_lines[-1].strip()
        a_row = next(l.strip() for l in six_a_lines if l.startswith('| ' + item_id + ' '))
        group['rationale'] = f'{item_id}；仅采用后出六接口A所采C的本成员完整判断；source_key={source_key}。原R04本源／因果通挂不恢复。锁定定位：{six_c["path"]}:{start}—{end}；A成员行：{a_row}'
        group['in_book_interpretation'] = f'当前采用中文义与限制={adopted}；当地桥接={bridge}'
        group['limits'] = limit
        # Retain old locks as history; only current, adopted C prose is active.
        old_anchors = {x['anchor']: x for x in group['local_anchors']}
        for anchor in extra:
            old_anchors[anchor] = {'anchor': anchor, 'sha256': sha(anchors[anchor].encode('utf-8'))}
        group['local_anchors'] = list(old_anchors.values())
        member = group['inherited_chain']['members'][0]
        member['local_anchors'] = copy.deepcopy(group['local_anchors'])
        assert section.strip() in scope_text(member['reviewed_scope']).strip()
        for claim in row_by_item[item_id]:
            claim['notes'] = f'承接既裁后出六接口；source_key={source_key}；对应C={six_c["path"]}:{start}—{end}（{six_c["sha256"]}）；对应A={six_a["path"]}（{six_a["sha256"]}）。当前采用中文义与限制={adopted}；当地桥接={bridge}；完整适用限制={limit}。来源访问日继承所锁原链，非本反审重访；当前receipt留空。'

    for claim in claims:
        if 'ID=113554&ver=4' in claim['locator']:
            old = '版本=登记来源为台湾教育部《重编国语辞典修订本》2021；对应具体词条URL与本次访问日单列。'
            assert old in claim['notes']
            claim['notes'] = claim['notes'].replace(old, '版本=本项实际核读入口为〈真人〉第四版（ver=4）义1；SRC-MOE-REVISED的2021标题是复用登记总入口，不改写此词条实际版本；访问日继承原C的2026-10-04。')

    # Current dispatch explicitly retires this independent packaging. No claim is redirected to 1062.
    retired = group_by_item['NOM-001240']
    assert retired['required_claim_ids'] == ['ZHOR-014441']
    assert items['NOM-001240']['research_status'] == 'deprecated'
    retired['mode'] = 'historical-exit'
    retired['item_ids'] = []
    retired['required_claim_ids'] = []
    retired['destination'] = 'NOM-001062'
    retired['rationale'] = 'NOM-001240依已裁短称关系退出独立包装；最小去向NOM-001062。原A定位：data/nomenclature/discovery/r1-20261004-middle-r02-r04.adjudication.md:27；现行短任务明确仅保historical-exit。'
    retired['in_book_interpretation'] = '保留历史ID与用例；当前独立外源材料不恢复。'
    retired['limits'] = '沿已裁关系，不重新批准归并；不改1062，不转挂本job被删除的独立claim。'
    retired.pop('inherited_chain')
    claims = [c for c in claims if c['claim_id'] != 'ZHOR-014441']
    # Compact the 160 unchanged negative dispositions by location only, never re-research them.
    for group in fragment['dispositions']:
        if group['mode'] != 'no-additional-external':
            continue
        item_id = group['input_ids'][0].removeprefix('item:')
        original_group = projected[item_id]['producer_source_group']
        chain = producer.CHAINS['positive-three' if original_group in {'R03', 'R06', 'R09'} else 'r02-r04']
        cpath = chain['counter']['path']
        # Index an existing member/table row by ID; no negative text enters generated prose.
        indices = [i for i, line in enumerate(lines(cpath), 1) if line.startswith('| ') and item_id in line]
        assert indices
        group['rationale'] = f'{item_id}：继承原去向；原C定位{cpath}:{indices[0]}；原A={chain["adjudication"]["path"]}。'
        group['in_book_interpretation'] = '现有中文条目与其义界继续保留于当前items；不复制本轮撤挂正文。'
        group['limits'] = '只记录已有去向，不声称穷尽无源，不清除其他有效中文材料或另一个已选背景。'
    fragment['notes'] = '本C完整替换仅覆盖原329输入：168 reuse、160 no-additional-external、1 historical-exit→NOM-001062；201 claims保既有编号，ZHOR-014441退出且不复用；3来源不变。160项只缩减旧正文为最小去向定位，不新增负向文学结论。空names包装，根须合入实际names重算并交真正PROJECT；不是M2接受。'
    source_metadata = {x['source_id']: x for x in existing_sources + sources}
    tables = {'chinese-origins': claims, 'name-analysis': [], 'forms': forms, 'dossiers': []}
    for group in fragment['dispositions']:
        for member in group.get('inherited_chain', {}).get('members', []):
            member['projection_sha256'] = pipeline.canonical_payload_sha256(pipeline._m2_external_inherited_member_projection(group, member, tables=tables, source_metadata=source_metadata))
    assert len(claims) == 201
    assert collections.Counter(g['mode'] for g in fragment['dispositions']) == {'reuse': 168, 'no-additional-external': 160, 'historical-exit': 1}
    assert {c['claim_id'] for c in claims} == {f'ZHOR-{n:06d}' for n in range(14252,14454)} - {'ZHOR-014441'}
    return original, old_claims, fragment, claims, sources, fields, source_fields, items, forms, existing_sources, anchors, tables

def delta_bytes(original, old_claims, fragment, claims):
    """Exact field changes, containing old hashes rather than reintroducing discarded prose."""
    out = ['# 精确差分', '', '旧值以规范JSON SHA256断言；新值在完整替换稿中按路径读取。本表不复制已撤正文。', '', '| 对象 | 字段路径 | 旧值SHA256 | 新值SHA256 |', '|---|---|---|---|']
    def hash_value(value):
        return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))
    changes = []
    def walk(a, b, path, entity):
        if a == b:
            return
        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(a.keys() | b.keys()):
                if key in a and key in b:
                    walk(a[key], b[key], path + '/' + key, entity)
                else:
                    changes.append((entity, path + '/' + key, hash_value(a[key]) if key in a else 'ABSENT', hash_value(b[key]) if key in b else 'ABSENT'))
        else:
            changes.append((entity, path, hash_value(a), hash_value(b)))
    for a, b in zip(original['dispositions'], fragment['dispositions']):
        assert a['group_id'] == b['group_id']
        walk(a, b, '/dispositions/' + a['group_id'], a['group_id'])
    aclaims = {c['claim_id']: c for c in old_claims}
    bclaims = {c['claim_id']: c for c in claims}
    for cid in aclaims:
        if cid in bclaims:
            walk(aclaims[cid], bclaims[cid], '/chinese-origins/' + cid, cid)
        else:
            changes.append((cid, '/chinese-origins/' + cid, hash_value(aclaims[cid]), 'ABSENT'))
    walk(original['notes'], fragment['notes'], '/notes', 'fragment')
    out.extend(f'| {entity} | `{path}` | `{before}` | `{after}` |' for entity, path, before, after in changes)
    out += ['', 'sources.tsv原字节保留；claims除列明notes和退出行外全部原值不动；160个no-additional-external的mode、input_ids、item_ids、evidence、anchors、destination不变。', '']
    return '\n'.join(out).encode('utf-8')

def validate(pipeline, producer, fragment, items, forms, existing_sources, sources, anchors, tables):
    source_path = JOB / 'validation.sources.tsv'
    expected_sources = tsv_bytes(list(pipeline.RESEARCH_SOURCE_HEADER), existing_sources + sources)
    assert source_path.read_bytes() == expected_sources
    manifest = {'source_critical_sha256': fragment['source_critical_sha256'], 'screening_evidence': ref(JOB / 'payload/input-dispositions.fragment.json')}
    census = pipeline.m2_external_input_census(items)
    ids = {i for group in fragment['dispositions'] for i in group['input_ids']}
    scoped_census = {i: census[i] for i in ids}
    # The existing 1062 is an exit destination, not a 330th census input or new attachment.
    owner_ids = {i.removeprefix('item:') for i in ids} | {'NOM-001062'}
    scoped_owners = {i: items[i] for i in owner_ids}
    original_census = pipeline.m2_external_input_census
    try:
        pipeline.m2_external_input_census = lambda _owners: scoped_census
        local = pipeline.validate_m2_external_screening(manifest, fragment['source_critical_sha256'], item_owners=scoped_owners, tables=tables, context_anchors=anchors, research_sources_path=source_path, receipts=None)
    finally:
        pipeline.m2_external_input_census = original_census
    full = pipeline.validate_m2_external_screening(manifest, fragment['source_critical_sha256'], item_owners=items, tables=tables, context_anchors=anchors, research_sources_path=source_path, receipts=None)
    # A real cross-batch destination cannot be hidden from the active-owner check.
    # Do not fabricate a 1062 group or alter the validator to obtain local valid=true.
    assert not local['valid'] and not local['complete']
    assert local['errors'] == ['M2 screening omits actual formal additions/active attachments'], local['errors']
    assert local['input_total'] == local['disposed_inputs'] == 329
    assert len(local['inherited_group_ids']) == 168
    assert not full['valid'] and not full['complete']
    assert full['input_total'] == 3765 and full['disposed_inputs'] == 329
    assert any('M2 screening missing inputs' in e for e in full['errors'])
    def compact(value):
        return {key: val for key, val in value.items() if key not in {'groups', 'inherited_membership'}}
    return {'scope': '标准函数原判断；局部仅限定329 census和330 owners（包括退出目标1062）', 'local': compact(local), 'full': compact(full), 'local_boundary': '329项全部处理且168条继承链无错误；唯一局部错误为批外活动目标1062尚无其自身组。根按既有1062组装配闭合，本job不制造第330输入或豁免。', 'full_missing_inputs': 3436, 'names': [], 'receipts': None, 'literary_status': 'unaccepted counter-review replacement; requires independent adjudication and actual PROJECT'}

def main():
    args = argparse.ArgumentParser()
    args.add_argument('--write', action='store_true')
    options = args.parse_args()
    assert locked_runtime() == 'completed'
    assert sha((P / 'generate_payload.py').read_bytes()) == LOCKS[P / 'generate_payload.py']
    producer = import_locked('m329_locked_producer', P / 'generate_payload.py')
    assert sha(producer.PIPELINE.read_bytes()) == producer.EXPECTED[producer.PIPELINE]
    pipeline = import_locked('m329_standard_pipeline', producer.PIPELINE)
    original, old_claims, fragment, claims, sources, fields, source_fields, items, forms, base_sources, anchors, tables = replace_payload(producer, pipeline)
    outputs = {
        'payload/chinese-origins.tsv': tsv_bytes(fields, claims),
        'payload/sources.tsv': (P / 'payload/sources.tsv').read_bytes(),
        'payload/input-dispositions.fragment.json': json_bytes(fragment),
        'exact-diff.md': delta_bytes(original, old_claims, fragment, claims),
        'validation.sources.tsv': tsv_bytes(list(pipeline.RESEARCH_SOURCE_HEADER), base_sources + sources),
    }
    for name, data in outputs.items():
        path = JOB / name
        if options.write:
            apply_patch_bytes(path, data)
        else:
            assert path.read_bytes() == data, f'non-reproducible bytes: {name}'
    report = validate(pipeline, producer, fragment, items, forms, base_sources, sources, anchors, tables)
    report_bytes = json_bytes(report)
    if options.write:
        apply_patch_bytes(JOB / 'validation.json', report_bytes)
    else:
        assert (JOB / 'validation.json').read_bytes() == report_bytes
    print(json.dumps({'runtime': 'completed', 'P_task': P_TASK, 'C_task': SELF_TASK, 'mode_counts': dict(collections.Counter(g['mode'] for g in fragment['dispositions'])), 'claims': len(claims), 'sources': len(sources), 'local_valid': report['local']['valid'], 'local_complete': report['local']['complete'], 'full_valid': report['full']['valid'], 'full_complete': report['full']['complete'], 'full_inputs': report['full']['input_total'], 'full_missing': report['full_missing_inputs'], 'identity_review_group_ids': report['local']['identity_review_group_ids'], 'outputs': {n: sha(b) for n, b in outputs.items()}}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
