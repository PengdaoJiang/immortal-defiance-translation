"""Local, limited M3 producer package. verify is read-only; freeze is terminal."""
import copy
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-other-local-rework-20261007-cl/job-01'
C = ROOT / 'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01'
BP = ROOT / 'build/cli-construction/m3-final-natural-producers-20261007-bp/job-02'
A = ROOT / 'data/nomenclature/batches/attempts/M3-other-20261007-route-issue/adjudication.md'
P_HASH = 'E12D9AE751AF5FE71C5E9FE3D252E8E5A2AE997B110EE5F3EFBDFE6C39D220E9'
C_HASH = 'CF79961D994BA9BA8543D8C0853AF37BFBD83A84F9126B3231586C94759AAAFA'
A_HASH = '5A77CCF5AE02CB56E483965A7C82B18E98F962A5B1724779A0CDFDA39CD803E0'
ZH_HASH = 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
M2_HASH = 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
PROJECTION = 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
SUCCESSOR = 'affected-use-routing.successor.json'
NESTED = [190, 198, 204, 208, 213, 246, 247, 248, 249, 250]
AUTHORITY = ('producer.md for the limited C01 successor; all other records retain CL producer.md + '
             'usage-routing.md and their exact inherited P/C/A, subject to CT counter-review.md '
             'and route-review.json limits; navigation is not independent name emission or new reading')
EXCLUSION = '普通词界排除：原本／阳光明媚；非“本阳”称名，不输出NOM-001437专名；保留锚点和原导航来源。'
READING = '本限定返修P实读B571连续SU-001847-P0037—P0043；原排除及此前阅读责任仍归锁定P/C。'
ARTIFACTS = ['package.py', 'producer.md', SUCCESSOR, 'precise-old-new.json',
             'source-window.json', 'inherited-constraints.json', 'identity-evidence.json',
             'input-locks.json', 'qa.json', 'handoff.md']


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def sha(path):
    return digest(path.read_bytes())


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def record(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}


def mutable():
    assert not (JOB / 'handoff-locks.json').exists(), 'frozen; no further writes'


def write(name, obj):
    mutable()
    assert name in ARTIFACTS + ['handoff-locks.json']
    text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, indent=2) + '\n'
    (JOB / name).write_bytes(text.encode('utf-8'))


def identity():
    with (JOB / 'stdout.jsonl').open('rb') as stream:
        raw = stream.readline().rstrip(b'\r\n')
    event = json.loads(raw.decode('utf-8-sig'))
    assert event['type'] == 'thread.started'
    assert event['thread_id'] not in [read(P / 'handoff-locks.json')['producer_task_id'],
                                     read(C / 'handoff-locks.json')['counter_task_id'],
                                     '01a0b8cd-4168-7bb2-a7fd-afa33b150d85']
    return {'path': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(),
            'selector': 'first thread.started line only', 'event': event,
            'selected_line_sha256_without_newline': digest(raw)}


def direct_locks():
    assert sha(P / 'handoff-locks.json') == P_HASH
    assert sha(C / 'handoff-locks.json') == C_HASH
    assert sha(A) == A_HASH
    paths = []
    for base in [P, C]:
        paths.append(base / 'handoff-locks.json')
        for row in read(base / 'handoff-locks.json')['output_files_relative_to_job']:
            path = base / row['path']
            assert sha(path) == row['sha256'] and path.stat().st_size == row['bytes'], str(path)
            paths.append(path)
    p_inputs = {row['path']: row for row in read(P / 'input-locks.json')['files']}
    for name in ['usage.md', 'short-recall.jsonl']:
        path = BP / name
        assert sha(path) == p_inputs[path.relative_to(ROOT).as_posix()]['sha256']
        paths.append(path)
    paths += [A, ROOT / 'AGENTS.md', ROOT / 'data/governance/schema.md',
              ROOT / 'build/zh-critical.txt', ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json',
              ROOT / 'scripts/novel_pipeline.py', ROOT / 'data/editorial/patches.json', ROOT / '仙逆.txt']
    assert sha(ROOT / 'build/zh-critical.txt') == ZH_HASH
    assert sha(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json') == M2_HASH
    return [record(path) for path in paths]


def source_window():
    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline as pipeline
    _, _, _, _, corpus, critical = pipeline._current_corpus_for_assembly()
    assert critical == ZH_HASH == sha(ROOT / 'build/zh-critical.txt')
    rows = [{'anchor': p.paragraph_id, 'text': p.zh_critical,
             'text_sha256': digest(p.zh_critical.encode('utf-8'))}
            for p in corpus.paragraphs if p.source_unit_id == 'SU-001847'
            and 37 <= int(p.paragraph_id.rsplit('P', 1)[1]) <= 43]
    assert [r['anchor'] for r in rows] == [f'SU-001847-P{i:04}' for i in range(37, 44)]
    return {'critical_sha256': critical, 'method': 'read-only standard novel_pipeline._current_corpus_for_assembly',
            'paragraphs': rows}


def expected_successor(task):
    old = read(P / 'affected-use-routing.json')
    new = copy.deepcopy(old)
    new['producer_task_id'] = task
    new['route_authority'] = AUTHORITY
    row = new['uses_and_explicit_exclusions'][137]
    assert row['anchor'] == 'SU-001847-P0040' and row['item_id'] == 'NOM-001437'
    assert row['disposition'] == 'sun of a Great Heavenly Venerable; his sun/the sun and outline condition retained'
    assert row['naming_use_in_this_scope'] is True
    row.update(disposition=EXCLUSION, naming_use_in_this_scope=False, reading=READING)
    return old, new


def changes(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        assert a.keys() == b.keys()
        return sum((changes(a[k], b[k], path + '/' + k) for k in a), [])
    if isinstance(a, list) and isinstance(b, list):
        assert len(a) == len(b)
        return sum((changes(x, y, path + '/' + str(i)) for i, (x, y) in enumerate(zip(a, b))), [])
    return [] if a == b else [{'json_pointer': path, 'old': a, 'new': b}]


def constraints():
    review = read(C / 'route-review.json')
    return {'basis': record(C / 'route-review.json'),
            'status': 'inherited_C_limits_not_new_review_or_acceptance',
            'route_ordinals_are_1_based': True,
            'rows': [{'route_ordinal_1_based': n,
                      **{key: review['rows'][n - 1][key]
                         for key in ['c_disposition', 'c_reason', 'c_source_read_basis']}}
                     for n in [236] + NESTED],
            'additional_limit': '继承C正文：1103P52“没有界限”保普通boundary泛论修辞，不强塞全术号。',
            'all_other_C_limits': '完整counter-review.md及route-review.json按其原锁继承；此摘录不替代其余用法、声源、阶段与整行禁止覆盖限制。'}


def build():
    mutable()
    ev = identity()
    task = ev['event']['thread_id']
    files = direct_locks()
    old, new = expected_successor(task)
    write('identity-evidence.json', ev)
    write(SUCCESSOR, new)
    window = source_window()
    write('source-window.json', window)
    write('inherited-constraints.json', constraints())
    inherited = [record(P / 'precise-delta.json') | {'operations': 62},
                 record(P / 'combined-preview.json') | {'previews': 50},
                 record(P / 'affected-use-routing.json') | {'unchanged_rows': 259, 'changed_index_0_based': 137}]
    write('input-locks.json', {'producer_task_id': task, 'files': files,
          'inherited_payloads': inherited,
          'read_scope': 'producer.md明确区分实读与仅核哈希；35项P/C产物锁检查不等于逐项文学重读。',
          'source_binding': {'critical_sha256': ZH_HASH, 'm2_snapshot_sha256': M2_HASH,
                             'chinese_projection_sha256_host_declared_only': PROJECTION,
                             'pending_source_changes_installed': False}})
    write('precise-old-new.json', {'producer_task_id': task, 'role': 'producer', 'stage': 'M3',
          'status': 'limited_rework_proposal_not_accepted',
          'authority': record(A), 'upstream_counter_finding': 'C01',
          'input': record(P / 'affected-use-routing.json'), 'successor': record(JOB / SUCCESSOR),
          'selector': {'json_pointer': '/uses_and_explicit_exclusions/137', 'route_ordinal_1_based': 138},
          'old': old['uses_and_explicit_exclusions'][137], 'new': new['uses_and_explicit_exclusions'][137],
          'exact_field_changes_including_attribution': changes(old, new),
          'inherited_payloads': inherited,
          'reason': '原本修饰既有情形，阳光明媚修饰晌午；上万修士遮蔽天光造成阴森。跨词子串“本阳”不构成称名。',
          'application_limit': '只在本job建立完整后继；不得覆盖旧JSON。待不同真实C核修后字节及适格A裁定，不能把本P或旧C当整包接受。'})
    write('producer.md', f'''# 普通阳光误命中：限定返修P

2026-10-07；producer task_id：`{task}`，取本job宿主stdout.jsonl首条thread.started；证据见identity-evidence.json。仅负责C01这一个实际记录和后继归属说明，未签C/A/accepted、正式收据或未来subject。

直接P为`01a1164e-53a9-7fe1-99a7-9195b72b8018`，CL/job-01 handoff `{P_HASH}`；直接C为`01a1166d-d72f-70c1-95ce-90e29367d3c6`，CT/job-01 handoff `{C_HASH}`。根限定处分为M3-other-20261007-route-issue/adjudication.md，锁`{A_HASH}`。路径及实字锁见input-locks.json。根尚未对原件62差分、50预览、全部260路由作整件A；本返修不代其接受。

## 实际纠错

受改位置为CL affected-use-routing.json的uses_and_explicit_exclusions[137]（一基第138条）。原行将SU-001847-P0040标为naming_use_in_this_scope=true并给大天尊之阳英语；它与P usage-routing.md:17和BP usage.md:54已写明的排除相矛盾。完整旧行、新行及全部字段差分见precise-old-new.json。

本次连续读B571的1847P37—43：P37告知绿魔洲修士来临；P38—39写地宫修士警觉；P40写上万修士飞来遮天，把“原本阳光明媚的晌午”化作阴森；P41—43继续交代来者及其修为。词界是“原本／阳光明媚”，不是“本阳”。场景有日光被遮的转变，不据此补大天尊之阳、轮廓或阶位属性，也不另译本句。

新行把naming_use_in_this_scope改为false，disposition改为普通词界排除且不输出NOM-001437专名；reading同步为本P实读七段。item_id、group、anchor、surfaces和origin原值全保留。surfaces中的对象号只是继承的候选导航标记，不能越过明确排除重新发名。S1547原记录及文本已核，与源锚一致。

affected-use-routing.successor.json是本job新后继，旧JSON不覆盖。顶层producer_task_id及route_authority仅改后继责任和消费依据；其余259行逐值不变，各行原reading仍归原生产者。本P不将新顶层身份用于重署这259行的文学判断。原62差分及50预览不复制改写，按input-locks.json路径和SHA锁定继承。JSON序列化不构成其它文学改动。

## 必须随同继承的限制

CT第236条仅作“它可吞天地”的能力语境导航，不产生独立术名；190、198、204、208、213、246—250共10条仅是嵌套或重叠导航，不重复发名。1103P52“没有界限”保普通泛论修辞。这些是读到的C原限制，不是本P新造名称或新审这些场景。inherited-constraints.json逐条保C原处分、理由及其阅读依据，全部其余C用法/声源/阶段限制仍随原锁。

50预览仅供指定span组合，不能整行安装以恢复BL已被BZ覆盖的古妖Demon或Primordial Devil旧案。其它62差分、259路由、1437真实称名的既定接口、B1三处未裁状态及外源记录均保原链。本次无新外访，无新中英文根，无中文修订安装，不动正式表、源文或收据。

## 本P实际阅读与继承

完整读根AGENTS、宿主摘入的当前入口、治理schema及本条根adjudication；未重读continuation页或历史。完整读CL producer.md、usage-routing.md、handoff.md及handoff-locks；完整读CT counter-review.md（截断后已单独补读全文）、sources-and-limits.md、reading-scope.md、handoff.md及handoff-locks。上述来源URL/日期仅阅读旧记录，未登记为本P访问。

JSON实读为CL第138条及顶层归属、CT route-review第138条和上述11条导航限制；另实读BP usage.md第54行、short-recall.jsonl第1547行。标准管线只读复现B571并展示、实读SU-001847-P0037—P0043七个连续段，保存于source-window.json。读取novel_pipeline.py相应函数确认只读重建路径；不运行P/C产物脚本。

35个直接P/C产物按各自handoff逐文件核哈希；62差分和50预览本次只核锁及计数，259未改路由只做结构同一性校验，并不宣称逐项文学重读。原P450段、C463段及BP/BY全量阅读和外源研究保各自真实身份/版本/限度；不移署为本P实读。

只读QA核源锁、七段锚字、精确old/new及其回放、仅一行变化、其余259行不变、原62/50锁不变、C限制继承和本次真实身份。机械通过不等独立双语C、整件A、正式M3 QA或accepted。中文projection只继承宿主声明，未重算；未安装局部源字、化灵草或苍龙修订。冻结后停止，不派生，不进入M4/TP5或翻译。
''')
    write('handoff.md', f'''# 单条路由返修P交接

P `{task}`；身份来自本job首thread.started。交付为已完成的限定返修提案，handoff-locks.json写成即冻结；未accepted，未签C/A、正式收据或M3通过。

先读producer.md与precise-old-new.json，再核affected-use-routing.successor.json的uses_and_explicit_exclusions[137]。SU-001847-P0040已改为普通“原本／阳光”词界排除、不输出1437专名，anchor/origin保持原值。source-window.json保存1847P37—43七段实际源读。

CL旧JSON永久保留；本job后继仅变目标行3字段与顶层2个归属字段。其余259行不变；62差分、50预览按input-locks.json原路径/哈希继承，未在本job重制或重审。inherited-constraints.json保CT第236条仅能力语境、10条嵌套不重复发名及相关限制；不可把导航true当独立称名数。50预览仍仅指定span组合，不能整行恢复旧案。

本条依根限定处分修订；原件整件A仍未完成。需不同真实C阅读本次锁定新字节，再由适格真实A明确裁定。旧C不预签本稿，本P也不替根处理全部62/50/260。所有旧锁、源、正式表、收据和宿主文件未改。

qa.json为有限只读校验。命令`python -B package.py verify`只读复核并输出报告；`build`与`freeze`在handoff锁存在时拒写。package.py以锁定输入和明确old/new可重现后继，但冻结本job不得再生成或覆盖。无外源访问、无新根、无M4/TP5或试译。产物完整字节锁见handoff-locks.json；冻结即停。
''')


def verify():
    ev = identity()
    assert read(JOB / 'identity-evidence.json') == ev
    task = ev['event']['thread_id']
    locked = read(JOB / 'input-locks.json')
    actual = direct_locks()
    assert actual == locked['files'], 'input bytes changed'
    old, expected = expected_successor(task)
    new = read(JOB / SUCCESSOR)
    assert new == expected, 'successor differs from the limited intended change'
    delta = read(JOB / 'precise-old-new.json')
    diff = changes(old, new)
    assert delta['exact_field_changes_including_attribution'] == diff
    assert len(diff) == 5
    assert delta['input'] == record(P / 'affected-use-routing.json')
    assert delta['successor'] == record(JOB / SUCCESSOR)
    assert delta['old'] == old['uses_and_explicit_exclusions'][137]
    assert delta['new'] == new['uses_and_explicit_exclusions'][137]
    replay = copy.deepcopy(old)
    for op in diff:
        keys = op['json_pointer'].strip('/').split('/')
        cursor = replay
        for k in keys[:-1]:
            cursor = cursor[int(k)] if isinstance(cursor, list) else cursor[k]
        key = int(keys[-1]) if isinstance(cursor, list) else keys[-1]
        assert cursor[key] == op['old']
        cursor[key] = op['new']
    assert replay == new
    rows = new['uses_and_explicit_exclusions']
    assert len(rows) == 260
    changed = [i for i, (a, b) in enumerate(zip(old['uses_and_explicit_exclusions'], rows)) if a != b]
    assert changed == [137]
    assert set(k for k in rows[137] if rows[137][k] != delta['old'][k]) == {'disposition', 'naming_use_in_this_scope', 'reading'}
    assert rows[137]['naming_use_in_this_scope'] is False
    assert 'Venerable' not in rows[137]['disposition'] and 'sun' not in rows[137]['disposition']
    assert len(read(P / 'precise-delta.json')['operations']) == 62
    assert len(read(P / 'combined-preview.json')) == 50
    assert read(JOB / 'inherited-constraints.json') == constraints()
    cr = read(C / 'route-review.json')
    assert cr['rows'][137]['producer_route'] == delta['old']
    assert cr['rows'][137]['c_disposition'] == 'return_exact_route'
    assert cr['rows'][235]['c_disposition'] == 'support_context_link_only_no_name_emission'
    assert all(cr['rows'][i - 1]['c_disposition'] == 'support_nested_navigation_no_duplicate_emission' for i in NESTED)
    src = source_window()
    assert read(JOB / 'source-window.json') == src
    origin = json.loads((BP / 'short-recall.jsonl').read_text(encoding='utf-8-sig').splitlines()[1546])
    assert origin['s'] == 1547 and origin['anchor'] == rows[137]['anchor']
    assert origin['text'] == src['paragraphs'][3]['text']
    assert '原本阳光明媚的晌午' in origin['text']
    assert delta['inherited_payloads'] == locked['inherited_payloads']
    for entry in locked['inherited_payloads']:
        assert sha(ROOT / entry['path']) == entry['sha256']
    if (JOB / 'handoff-locks.json').exists():
        for row in read(JOB / 'handoff-locks.json')['output_files_relative_to_job']:
            assert sha(JOB / row['path']) == row['sha256']
            assert (JOB / row['path']).stat().st_size == row['bytes']
    return {'producer_task_id': task, 'status': 'passed', 'failures': [],
            'checks': {'unchanged_locked_input_files': len(actual), 'direct_P_outputs': 18, 'direct_C_outputs': 17,
                       'changed_route_index_0_based': changed, 'route_row_count': 260, 'unchanged_route_rows': 259,
                       'exact_changed_row_fields': ['disposition', 'naming_use_in_this_scope', 'reading'],
                       'metadata_changes': ['producer_task_id', 'route_authority'], 'old_new_replay': 'equal',
                       'preserved_anchor_and_origin': True, 'target_name_emission': False,
                       'inherited_delta_operations': 62, 'inherited_previews': 50,
                       'inherited_context_only_route': 236, 'inherited_nested_no_duplicate_routes': NESTED,
                       'continuous_source_paragraphs_actually_read': 7, 'B571_standard_pipeline_reproduced': ZH_HASH,
                       'origin_S1547_text_matches_source': True, 'own_first_thread_started_verified': True},
            'limits': 'finite read-only identity/hash/anchor/structural QA; not independent bilingual C, whole-package A, formal M3/PROJECT QA, acceptance, new source research or a reread of inherited 62/50/259'}


def freeze():
    mutable()
    report = verify()
    write('qa.json', report)
    ev = identity()
    payloads = [{'path': name, 'sha256': sha(JOB / name), 'bytes': (JOB / name).stat().st_size}
                for name in ARTIFACTS]
    lock = {'producer_task_id': ev['event']['thread_id'], 'role': 'producer', 'stage': 'M3',
            'context_policy': 'full-context', 'status': 'frozen_completed_limited_rework_proposal_not_accepted',
            'frozen_at_utc': datetime.now(timezone.utc).isoformat(), 'identity_evidence': ev,
            'job_directory': str(JOB), 'scope': 'C01 only: uses_and_explicit_exclusions[137], SU-001847-P0040',
            'direct_producer': record(P / 'handoff-locks.json'),
            'direct_counter': record(C / 'handoff-locks.json'), 'limited_root_disposition': record(A),
            'canonical_input_manifest': {'path': 'input-locks.json', 'sha256': sha(JOB / 'input-locks.json')},
            'source_binding': read(JOB / 'input-locks.json')['source_binding'],
            'inherited_payloads': read(JOB / 'input-locks.json')['inherited_payloads'],
            'output_files_relative_to_job': payloads, 'qa': report['checks'],
            'whole_prior_package_adjudicated': False,
            'formal_subject': 'not produced or signed; only actual local bytes locked',
            'next_chain': 'distinct real C reads this frozen successor; eligible real A explicitly adjudicates; neither signed here',
            'stop_condition': 'Frozen now; stop at M3. No further writes, dispatch, source/table/receipt changes, acceptance, M4/TP5 or translation.'}
    write('handoff-locks.json', lock)
    print(json.dumps({'status': lock['status'], 'handoff_sha256': sha(JOB / 'handoff-locks.json'),
                      'producer_task_id': ev['event']['thread_id'], 'qa': 'passed'}, ensure_ascii=False))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'build':
        build()
        print('Local draft built; not frozen.')
    elif mode == 'verify':
        print(json.dumps(verify(), ensure_ascii=False, indent=2))
    elif mode == 'freeze':
        freeze()
    else:
        raise SystemExit('Use build, verify, or freeze')
