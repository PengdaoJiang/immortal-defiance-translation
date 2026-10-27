"""Local M3 dossier assembly and finite read-only QA. Never edits governed inputs."""
import argparse
import collections
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
TASK = '01a1166a-4659-7120-8321-cb54a2c61412'
BASE = 'build/cli-construction/'
BS = BASE + 'm3-places-resume-titles-counter-20261007-bs/job-01/'
CC = BASE + 'm3-six-ready-counters-20261007-cc/job-06/'
BX = BASE + 'm3-artifacts-titles-local-producers-20261007-bx/job-02/'
CB = BASE + 'm3-org-chinese-titles-local-counter-20261007-cb/job-02/'
AY = BASE + 'm3-resume-natural-producers-20261007-ay/job-02/'
W = BASE + 'm3-three-natural-packages-producer-20261007-w/job-02/'
A = 'data/nomenclature/batches/attempts/M3-places-20261007-local-issues/adjudication.md'
VERSIONS = {
    'zh_critical_sha256': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'paragraphs_sha256': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
    'm2_snapshot_sha256': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
    'chinese_projection_sha256': 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C',
}
HANDOFFS = {
    BS: '8ECE5BE217CAE42653CDE1D40714BFE1252FFD7F2B72BC86ED6EB2D65475FBDD',
    CC: 'A551B00E733A2741804C91F51090831A5646013CED6EE88FA668358038C53C4A',
    BX: '6B628AF414CD44A384987C46CD147063337470A17D6DBE0F351B73D62B504EE4',
    CB: 'D2B970F0BE61EA56A914DB066E39E8B76B9C93D0CD797CF6487B5CA509F994BC',
}
HEAD = 'Heavenly Venerable’s Nie Trials'
GROUNDS = 'the grounds of the Heavenly Venerable’s Nie Trials'
SHORT_GROUNDS = 'the grounds of the Nie Trials'
R2A = 'they bore one name alone: cultivators of the Inner Realm!'
R2B = 'held partly by our side and partly by those cultivators of the Primordial Starfield'
RANGES = {
    1518: [(1, 14)], 1537: [(20, 36)],
    1912: [(14, 17), (29, 44)], 1918: [(8, 10), (21, 33)],
    1942: [(14, 21)], 1945: [(1, 16)], 1946: [(51, 61)],
    1948: [(3, 13), (24, 34)], 1955: [(49, 59)],
}

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def filehash(path):
    return digest(path.read_bytes())

def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8-sig')

def js(rel):
    return json.loads(read(rel))

def write(name, value):
    p = JOB / name
    assert p.parent == JOB and name not in {'prompt.txt', 'request.json', 'result.md', 'stdout.jsonl', 'stderr.log'}
    if isinstance(value, str):
        p.write_text(value, encoding='utf-8', newline='\n')
    else:
        p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def lock_record(rel, scope):
    p = ROOT / rel
    return {'path': rel, 'sha256': filehash(p), 'bytes': p.stat().st_size, 'actual_reading_scope': scope}

def collect_expected(obj, result):
    if isinstance(obj, dict):
        p = obj.get('fixed_path') or obj.get('path')
        h = obj.get('sha256')
        if p and h:
            p = Path(p)
            if not p.is_absolute():
                p = ROOT / p
            result.setdefault(str(p.resolve()).lower(), set()).add(h.upper())
        for v in obj.values():
            collect_expected(v, result)
    elif isinstance(obj, list):
        for v in obj:
            collect_expected(v, result)

def source_maps():
    paragraphs = {j['paragraph_id']: j for j in map(json.loads, read('build/manifests/paragraphs.jsonl').splitlines())}
    headings = {j['source_unit_id'] + '#heading': j for j in map(json.loads, read('build/manifests/source-units.jsonl').splitlines())}
    return paragraphs, headings

def source_text(anchor, paragraphs, headings):
    return paragraphs[anchor]['zh_critical'] if anchor in paragraphs else headings[anchor]['heading_critical']

def line_operation(rel, number, new, issue, old_substring=None, status='proposed-current-version'):
    line = read(rel).splitlines()[number - 1]
    old = line if old_substring is None else old_substring
    assert line.count(old) == 1
    return {
        'issue': issue, 'path': rel, 'file_sha256': filehash(ROOT / rel),
        'selector': {'line_1_based': number, 'line_sha256_utf8_without_eol': digest(line.encode()),
                     'exact_fragment': old, 'occurrence': 1},
        'action': 'supersede-in-successor-only', 'old': old, 'new': new,
        'status': status,
    }

def assemble():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen output: stop; do not rebuild.'
    identity = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert identity == {'type': 'thread.started', 'thread_id': TASK}
    expected = {}
    for prefix, sha in HANDOFFS.items():
        assert filehash(ROOT / prefix / 'handoff-locks.json') == sha
        collect_expected(js(prefix + 'handoff-locks.json'), expected)
    for prefix in (BX, CB):
        collect_expected(js(prefix + 'input-locks.json'), expected)

    scopes = {
        'AGENTS.md': '全文亲读；现行入口使用宿主摘文，没有重读历史页。',
        A: '全文亲读；只执行R1/R2派定范围。',
        BS+'producer.md': '全文亲读；本轮只继承未涉范围原有状态，不重签369整包。',
        BS+'use-review.md': '1–28行连续读，特别9/21/23/25的天尊涅声源和全部时序限度；其余只定位。',
        BS+'sources.md': '全文亲读本地来源说明；无网页新访。',
        AY+'producer.md': '定向亲读267/279两实际旧字段及其完整行；另451/465/469依赖定位。未通读整稿。',
        AY+'use-review.md': '天尊涅相关检索命中用于定位；其余中文阅读继承，不声称重读。',
        CC+'counter-review.md': '开头版本责任、R1/R2及指定疑点表（1–67行）亲读；后部未纳为本轮新读。',
        CC+'review-index.md': '只亲读1390条（181行）；不重审全索引。',
        CC+'sources-review.md': '只亲读E-BS-TIANZUN/E-BS-NIRVANA两行（9–10），保原访问层级。',
        BX+'producer.md': '1–46行连续亲读；其中44行为本件1389实际选词与继承边界；86–90仅定位说明。',
        BX+'precise-delta.json': '亲读operations40–47；44仅核排除界面，本件不改；其余只哈希锁。',
        BX+'nie-use-bindings.json': '175绑定机械逐锚/字段检查；77显式处所尾缀及两题名片段已见；非175原文新通读。',
        BX+'heading-heads.json': '只亲读索引5/6及当前两题名；名头保留，外围处所本P补足。',
        BX+'sources.md': '全文亲读本地说明，采用Heavenly/Celestial相关已有访问责任；未新访。',
        BX+'input-locks.json': '锁和相关文件来源核验；非文学通读。',
        CB+'counter-review.md': '1–40行连续亲读，尤37行175用法实际独立C支持；80–85及相关限度定位。',
        CB+'sources-review.md': '全文亲读本地来源说明；本件仅继承词头相关证据，未重新访问十页。',
        CB+'input-locks.json': '锁和相关文件来源核验；非文学通读。',
        W+'inputs/place-items.tsv': '只亲读NOM-001390一行及列头。',
        W+'inputs/place-chinese-origins.tsv': '只亲读ZHOR-005517/1390及列头；2026-08-10原访问日不改。',
        W+'inputs/place-m2-dossiers.tsv': '只亲读DOS-006444/1390及列头；旧链不改。',
        'build/zh-critical.txt': '整文件只核B571哈希；实际中文新读来自同锁段索引，见source-context.jsonl。',
        'build/manifests/paragraphs.jsonl': '仅RANGES所列连续段为新亲读；175定位检查是机械核验。',
        'build/manifests/source-units.jsonl': '只亲读SU-001912/001918题名；其余只机械定位。',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': '亲读版本字段；F0CA是快照绑定，未声称重算全项目projection。',
    }
    for prefix in HANDOFFS:
        scopes[prefix+'handoff-locks.json'] = '版本/身份/有效组合/所需输出锁核验；未把整清单当文学亲读。'
    inputs = [lock_record(p, s) for p, s in scopes.items()]
    for item in inputs:
        key = str((ROOT / item['path']).resolve()).lower()
        if key in expected:
            assert item['sha256'] in expected[key], item['path']
    assert filehash(ROOT/'build/zh-critical.txt') == VERSIONS['zh_critical_sha256']
    assert filehash(ROOT/'build/manifests/paragraphs.jsonl') == VERSIONS['paragraphs_sha256']
    assert filehash(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json') == VERSIONS['m2_snapshot_sha256']
    snapshot = js('data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['chinese_projection_sha256'] == VERSIONS['chinese_projection_sha256']

    paragraphs, headings = source_maps()
    context = []
    for anchor, row in paragraphs.items():
        unit = int(row['source_unit_id'][3:])
        if any(a <= row['ordinal'] <= b for a, b in RANGES.get(unit, [])):
            assert digest(row['zh_critical'].encode()) == row['critical_sha256']
            context.append({'anchor': anchor, 'text': row['zh_critical'], 'text_sha256': row['critical_sha256'],
                            'read_by': TASK, 'reading': '本轮已连续亲读；不是由导出自动宣称完成。'})
    for anchor in ['SU-001912#heading', 'SU-001918#heading']:
        text = headings[anchor]['heading_critical']
        context.append({'anchor': anchor, 'text': text, 'text_sha256': digest(text.encode()),
                        'read_by': TASK, 'reading': '本轮亲读题头原字；只作称名单位，不生产整章题译文。'})
    write('source-context.jsonl', ''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in context))

    ops = []
    ops.append(line_operation(BS+'producer.md', 59,
        '1390完整说明形选 **the grounds of the Heavenly Venerable’s Nie Trials**；已明确该试炼时的空间短式为 **the grounds of the Nie Trials**。1389体系头明确承接BX的 **Heavenly Venerable’s Nie Trials**；本P不另选所有天尊词根。Grounds仅译试炼之地的空间中心，不另发Trials或内部天尊。此地可容十九层悬空宫殿、传送阵和等候区；不据地名断定地表训练场，也不把1390与1389治理记录合并。', 'R1'))
    ops.append(line_operation(BS+'producer.md', 61,
        '本局部P六测：Heavenly Venerable保共同称谓，Nie保含义未定的涅，Trials保体系，grounds保场所外层；十九层试炼空间与其活动同名而分记录。长式分为grounds / of the Heavenly Venerable’s / Nie Trials，首见可读，重提可用the grounds of the Nie Trials；enter/leave/at the grounds of the Nie Trials及the seventeenth level of the Nie Trials均成立。庄重称谓和试炼语域沿书内功能；不把专业词语先例当本书语源。Nirvana Grounds不能由1945长者解释证明完整涅槃借义；Transformation Grounds把未定涅唯一化为变化；Tianzun Nie Trial Grounds较难辨共同已选称谓。保Nie会失去一个熟悉英语宗教词的即时回响，但能让1945原解释发挥作用，收益大于这一代价。', 'R1'))
    ops.append(line_operation(BS+'producer.md', 63,
        '原Nirvana候选及其外源访问保留为历史比较，不再消费为所选小说语源或整名。1945P9–10为年长者对弟子的解释：第十层分界，后九层（11–19）还需道的理解与明悟；只在此释名接口用 `The “Nie” in the name refers to those last nine levels.`。此片段不处理下一句现行“没闯过一层”；继承C支持的通关所得最低意义及原声源，不安装没→每，也不添成佛、终极解脱或全部十九层同奖。1948P8–9及P26–29为传承声音/王林认识的后续依据；不倒灌1912最初介绍。', 'R1'))
    ops.append(line_operation(BS+'producer.md', 69, 'grounds of the Heavenly Venerable’s Nie Trials', 'R1', 'Nirvana Grounds'))
    ops.append(line_operation(BS+'use-review.md', 23,
        '1945P9–10是长者的释名：涅联系后九层（11–19）的悟道与造化。现行P10“没闯过一层”与同段造化及1948P8–9/P26–29有局部冲突，继承C支持的通关所得最低意义，不改中文也不声称每字补丁已安装。英语名选Nie；撤销此行原Nirvana主选及“小说化专名借义”的积极语源用法。说者、后九层和后续传承场景均保，见本局部P。', 'R1'))
    old267 = '`cultivators united in one cause`'
    ops.append(line_operation(AY+'producer.md', 267,
        '`'+R2A+'`（仅在SU-001518-P0010对应“界外之修”的外→内窄修经独立中文P/C/A并安装后，重新绑定新定本才可消费；当前B571上撤销one cause最低式，不把此条件名句装作已译）',
        'R2-1518', old267, 'conditional-Chinese-repair-required'))
    old279 = '建议英文最低`under divided control`只可经C/A定句，不静改我界外为界内。'
    ops.append(line_operation(AY+'producer.md', 279,
        '局部新P采用有界指代构式 `'+R2B+'`，只作用“被我界外与那些太古星辰之修，同时掌握”。保“我”方与“那些”对方及同时分区占有；前接“这里似被分裂一般”的似、此处昆虚、联盟总部七彩界的原因均须保留。当前源字外未校，此构式以连续发话已确立的我方回指承接，不签为我界内字形已修，不把双方控制写成合作统治。',
        'R2-1537', old279))

    uses = []
    counts = collections.Counter()
    old_bindings = js(BX+'nie-use-bindings.json')
    assert len(old_bindings) == 175
    for i, row in enumerate(old_bindings):
        text = source_text(row['source_anchor'], paragraphs, headings)
        start, end = row['span']
        assert text[start:end] == row['surface'] == '天尊涅'
        assert row['new_head'] == HEAD
        tail = text[end:]
        suffix = '试炼之地' if tail.startswith('试炼之地') else '之地' if tail.startswith('之地') else ''
        counts[suffix or '裸称'] += 1
        new_policy = (
            '共同名头保Heavenly Venerable’s Nie Trials；Nie含义未定，泛指参与者属格，不改为仙祖所有物。'
            + ('本锚完整'+row['surface']+suffix+'消费为the grounds of the Heavenly Venerable’s Nie Trials；语境已明可the grounds of the Nie Trials。外层之地/试炼之地恰好消费一次。' if suffix else
               '本锚裸称仍用Heavenly Venerable’s Nie Trials；前称已明可the Nie Trials。依原P/C保体系用法或局部空间转喻，不一律补grounds。')
            + '内部天尊不再发一个称号；外围层数/宫殿/大殿/内外/出入/镜像/神识/称号不被本名吞掉。'
              '闯、再闯、通过、失败、未闯、传闻、计划和比较沿BS及CB锁定原判断；不将名头索引当整句替换。'
        )
        if row['source_anchor'] == 'SU-001945-P0010':
            new_policy += '本段长者释涅只指后九层，见producer；不把没→每当已校。'
        if row['source_anchor'] == 'SU-001972-P0005':
            new_policy += '保原第一层及阴冷说者语气，不按十七层后见知识补十字。'
        ops.append({
            'issue': 'R1-175-use-consumption', 'path': BX+'nie-use-bindings.json',
            'file_sha256': filehash(ROOT/BX/'nie-use-bindings.json'),
            'selector': {'json_pointer': f'/{i}/consumption'},
            'action': 'supersede-in-successor-only', 'old': row['consumption'], 'new': new_policy,
            'status': 'proposed-current-version',
        })
        uses.append({
            'upstream_index_0_based': i,
            'upstream_pointer': f'/{i}', 'upstream_source_file': row['source_file'],
            'upstream_line_1_based': row['line_1_based'],
            'source_anchor': row['source_anchor'], 'source_text_sha256': digest(text.encode()),
            'upstream_span': row['span'], 'upstream_surface': row['surface'],
            'old_effective_head': row['new_head'], 'new_effective_head': HEAD,
            'head_disposition': 'retained-exactly; old_head in BX remains historical pre-BX value',
            'consumed_span': [start, end+len(suffix)], 'consumed_surface': text[start:end+len(suffix)],
            'full_noun_construction': GROUNDS if suffix else 'the '+HEAD,
            'contextual_short_form': SHORT_GROUNDS if suffix else 'the Nie Trials',
            'short_form_condition': 'Only when the same named trial system is already unambiguous in local context; no automatic first-mention shortening.',
            'old_consumption': row['consumption'], 'new_consumption': new_policy,
            'reading_attribution': '继承BX/n/ba原P与CB真实独立C的175用法责任；本轮机械逐锚复核。仅source-context.jsonl所列段为本轮新亲读。',
            'source_paragraph_also_read_this_round': row['source_anchor'] in {c['anchor'] for c in context},
        })
    assert dict(counts) == {'裸称': 98, '之地': 73, '试炼之地': 4}

    r2uses = []
    for anchor, surface, english, condition in [
        ('SU-001518-P0010', '他们只有一个名字，那就是界外之修！', R2A, '外→内在此精确称名内的中文窄修独立审裁并安装；重新绑定未来实际中文后才可采用。不预签未来hash。'),
        ('SU-001537-P0030', '被我界外与那些太古星辰之修，同时掌握', R2B, None),
    ]:
        text = paragraphs[anchor]['zh_critical']; assert text.count(surface) == 1
        start = text.index(surface)
        r2uses.append({'source_anchor': anchor, 'current_text_sha256': digest(text.encode()),
                       'current_surface': surface, 'span': [start, start+len(surface)], 'new_english_unit': english,
                       'current_B571_consumable_proposal': condition is None, 'Chinese_dependency': condition,
                       'source_correction_performed': False,
                       'protected_context': '前两次不是召河/不是罗天须连续保留，集体舍分域名而合称的高潮不可改成共同目标。' if condition else
                           '炎雷子弥留报告王林；前句云海仍我界内、昆虚似分裂及七彩界原因、后句危局须保。our side回指说者我方，those保疏离敌方。'})
    write('precise-delta.json', {
        'producer_task_id': TASK, 'stage': 'M3', 'status': 'local-P-awaiting-independent-C-and-A',
        'binding': VERSIONS, 'execution': 'Reviewable successor instructions only. Never mutate old files. Select only listed existing fields/fragments; no global replace. A conditional operation withdraws the defective old phrase but does not license its future English now.',
        'operations': ops,
        'retained_BX_actual_fields': [
            {'path': BX+'precise-delta.json', 'file_sha256': filehash(ROOT/BX/'precise-delta.json'),
             'json_pointer': f'/operations/{i}', 'value': js(BX+'precise-delta.json')['operations'][i],
             'disposition': '继承当前BX精确后继及其旧文件定位；本轮不再生产天尊词根，不覆盖0079其他终裁。'}
            for i in [40,41,42,43,45,46,47]
        ],
        'R2_source_units': r2uses,
        'heading_interface': [
            {'path': BX+'heading-heads.json', 'file_sha256': filehash(ROOT/BX/'heading-heads.json'),
             'json_pointer': f'/{i}/new_naming_construction', 'old': HEAD, 'new': HEAD,
             'disposition': '名头字段严格保留，不将grounds写进三字名头；本P用法175绑定中的173/174分别提供外层处所/裸称。'}
            for i in [5,6]
        ],
        'exclusions': ['府壁/东海/地星/forms中文另P', '任何其他涅境与全体天尊称号词根', '未选REND/历史projection_gap/旧subject/旧C索引', '源/正式表/收据/M4/TP5/章译'],
    })
    write('use-bindings.json', {'source': BX+'nie-use-bindings.json', 'source_sha256': filehash(ROOT/BX/'nie-use-bindings.json'),
                               'count': 175, 'suffix_counts': dict(counts), 'records': uses})
    write('input-locks.json', {'producer_task_id': TASK, 'identity_event': identity, 'binding': VERSIONS,
                             'scope': 'R1 1389/1390 and 175 actual use bindings; R2 two bounded units only',
                             'inputs': inputs, 'lock_is_not_full_read_claim': True})
    write('reading-scope.md', READING.format(paragraphs=len(context)-2, binding_mentions=sum(u['source_paragraph_also_read_this_round'] for u in uses)))
    write('sources.md', SOURCES)
    write('producer.md', PRODUCER)
    verify()

def pointer(obj, path):
    for bit in path.lstrip('/').split('/'):
        obj = obj[int(bit)] if isinstance(obj, list) else obj[bit]
    return obj

def verify():
    locks = json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    checks = []
    def check(name, okay):
        checks.append({'check': name, 'pass': bool(okay)})
        assert okay, name
    for x in locks['inputs']:
        check('unchanged-input:'+x['path'], filehash(ROOT/x['path']) == x['sha256'])
    payload = json.loads((JOB/'precise-delta.json').read_text(encoding='utf-8'))
    for i, op in enumerate(payload['operations']):
        check(f'old-file:{i}', filehash(ROOT/op['path']) == op['file_sha256'])
        if 'json_pointer' in op['selector']:
            actual = pointer(js(op['path']), op['selector']['json_pointer'])
            check(f'actual-field:{i}', actual == op['old'])
        else:
            line = read(op['path']).splitlines()[op['selector']['line_1_based']-1]
            check(f'line-and-fragment:{i}', digest(line.encode()) == op['selector']['line_sha256_utf8_without_eol'] and line.count(op['old']) == 1)
    paras, headings = source_maps()
    uses = json.loads((JOB/'use-bindings.json').read_text(encoding='utf-8'))
    old = js(BX+'nie-use-bindings.json')
    seen = set()
    for i, u in enumerate(uses['records']):
        t = source_text(u['source_anchor'], paras, headings)
        a,b = u['consumed_span']; c,d = u['upstream_span']
        check(f'use-anchor-span:{i}', digest(t.encode()) == u['source_text_sha256'] and t[a:b] == u['consumed_surface'] and t[c:d] == '天尊涅')
        check(f'original-binding-retained:{i}', old[i]['source_anchor'] == u['source_anchor'] and old[i]['span'] == u['upstream_span'] and old[i]['new_head'] == u['new_effective_head'] == HEAD)
        check(f'one-head-only:{i}', u['full_noun_construction'].count(HEAD) == 1)
        seen.add((u['source_anchor'], tuple(u['upstream_span'])))
    check('175-unique-existing-bindings', len(seen) == len(old) == len(uses['records']) == 175)
    check('77-explicit-place-98-bare', uses['suffix_counts'] == {'裸称': 98, '之地': 73, '试炼之地': 4})
    for x in payload['R2_source_units']:
        t = paras[x['source_anchor']]['zh_critical']; a,b = x['span']
        check('R2-current-anchor:'+x['source_anchor'], digest(t.encode()) == x['current_text_sha256'] and t[a:b] == x['current_surface'])
    check('1518-conditional-not-current', payload['R2_source_units'][0]['current_B571_consumable_proposal'] is False and bool(payload['R2_source_units'][0]['Chinese_dependency']))
    check('1537-referential-current-proposal', payload['R2_source_units'][1]['current_B571_consumable_proposal'] is True)
    check('no-C-A-signature', payload['producer_task_id'] == TASK and payload['status'] == 'local-P-awaiting-independent-C-and-A')
    for row in map(json.loads, (JOB/'source-context.jsonl').read_text(encoding='utf-8').splitlines()):
        check('new-read-record:'+row['anchor'], source_text(row['anchor'], paras, headings) == row['text'] and digest(row['text'].encode()) == row['text_sha256'])
    check('projection-binding-only', js('data/editorial/m2-chinese-nomenclature-snapshot.json')['chinese_projection_sha256'] == VERSIONS['chinese_projection_sha256'])
    report = {'producer_task_id': TASK, 'passed': True, 'checks': len(checks), 'failures': 0,
              'operations': len(payload['operations']), 'use_bindings': 175,
              'scope': 'Read-only hashes, actual old fields, exact anchors/spans, inherited binding coverage and explicit conditional block. Not literary acceptance, whole-project QA, future Chinese projection or future receipt/subject verification.',
              'details': checks}
    write('qa-report.json', report)
    print(json.dumps({k:v for k,v in report.items() if k != 'details'}, ensure_ascii=False))

def freeze():
    assert not (JOB/'handoff-locks.json').exists(), 'Already frozen: stop.'
    verify()
    identity = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert identity['type'] == 'thread.started' and identity['thread_id'] == TASK
    names = ['producer.md','precise-delta.json','use-bindings.json','source-context.jsonl','reading-scope.md','sources.md','input-locks.json','qa-report.json','build_delivery.py']
    outputs = [{'path': (JOB/n).relative_to(ROOT).as_posix(), 'sha256': filehash(JOB/n), 'bytes': (JOB/n).stat().st_size} for n in names]
    manifest = {
        'producer_task_id': TASK, 'identity_source': 'This job host stdout.jsonl first thread.started only; host log remains mutable and unmodified.',
        'identity_event': identity, 'role': 'producer', 'stage': 'M3', 'context_policy': 'full-context',
        'status': 'frozen local P; awaiting independent real bilingual C and qualified distinct A; not accepted',
        'frozen_at_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'binding': VERSIONS,
        'scope': 'Only R1 1389/1390 shared name and all 175 inherited uses; R2 SU-001518-P0010 and SU-001537-P0030.',
        'root_A': {'path': A, 'sha256': filehash(ROOT/A)},
        'upstream_handoffs': [{'path': p+'handoff-locks.json', 'sha256': h} for p,h in HANDOFFS.items()],
        'outputs': outputs,
        'local_payload_sha256': filehash(JOB/'precise-delta.json'),
        'formal_subject': 'No formal PROJECT or batch subject assigned/certified. Local payload byte digest only.',
        'unresolved_dependency': '1518P10 conditional English requires independently adjudicated and installed Chinese 外→内 repair at its exact anchor, then fresh binding. This P does not repair Chinese or certify future bytes.',
        'other_status_limits': 'Whole places package remains subject to its own A. Inherited BX/CB support is not adoption of all titles. 1945没字 and other source issues retain existing limits.',
        'write_boundary': JOB.as_posix(), 'source_or_formal_tables_or_receipts_written': False,
        'C_signed': False, 'A_signed': False, 'accepted': False, 'M3_passed': False,
        'stop_after_freeze': True,
    }
    write('handoff-locks.json', manifest)
    print('FROZEN handoff SHA256 '+filehash(JOB/'handoff-locks.json'))

READING = '''# 本轮实际亲读与继承

P `01a1166a-4659-7120-8321-cb54a2c61412`，身份取本job首thread.started。没有用owner或环境ID代签。

根AGENTS和指定places-local-issues A已全文读；现行入口用宿主摘文，无历史页重读。四份handoff及所需从属字节已核。精确文件阅读界限见input-locks.json的actual_reading_scope，不以文件hash冒认通读。

本轮连续原文亲读为 **{paragraphs}个正文段＋2个题头**，全部原字、当前段hash及锚保存在source-context.jsonl：1518P1–14；1537P20–36；1912P14–17/P29–44；1918P8–10/P21–33；1942P14–21；1945P1–16；1946P51–61；1948P3–13/P24–34；1955P49–59。两个题头为SU-001912、SU-001918；SU编号与显示章号不相同，原记录不改。

175用法来自BX nie-use-bindings，含162个正文段和2个题头、同段重复另计。CB已记录对175绑定及中文的实际独立阅读；BS A/A续给1912至2073的声源与时序细则。本轮继承这些有效责任；只对175逐锚、旧字段及尾缀作确定性核验，其中 **{binding_mentions}个绑定（含同段重复）**所在完整段/题头也在本轮新读清单中。77处显式处所的短窗口曾用于尾缀检查，不另计作77段通读。W/AY全量阅读和BS原补读均保原真实任务署属与数量；本轮没有机械复制其材料冒新读。

文学生产责任归本P：在锁定共同头上选择grounds of构式，撤Nirvana积极语源消费，保1945长者解释；R2恢复命名高潮/两军占有。未涉范围沿W→AY→BS、CC支持的原边界及BX→CB限定继承，未把整包标accepted。府壁、东海、地星/forms中文另P，本轮只读根A划界，不重做。

新外访0；sources.md记录继承访问的日期与层级。有限QA不是独立C或A，也不是全书命名穷尽负审。脚本只编本job交接与核既有字节，不运行会改写主build的语料管线，不生成新定本或候选正式表。
'''

SOURCES = '''# 本件来源与使用限度

本P新外访为0。已锁材料已提供本次所需的英语构件比较和中文解释；没有为配额增加来源，没有查用既有英文小说、平台目录或衍生命名表。以下日期均是原访问者日期，不是本P复访。

|继承来源|原责任/日期/实见范围|本件用途与限度|
|---|---|---|
|BX02-HV，[Bokenkamp书评，JCS49](https://www.cuhk.edu.hk/ics/journal/articles/v49p461.pdf)|BX P 01a115ea-4430-7811-9d81-0e1e74a8775f，2026-10-07，印页463/PDF3词语及464署名；CB C 01a11607-50b7-7f92-8895-d5b36e00b858同日相同窄范围复核|只继承Heavenly Venerable专业词头先例及CB支持，不证明本书宗教借源、十九层或完整名称。没读被评书，不冒读。|
|BX02-CV，[Golden Elixir三清图注](https://www.goldenelixir.com/taoism/ill_sanqing.html)|BX/CB均2026-10-07，L32–43文字图注|Celestial Venerable仍是有效比较项；不将未选词说成错误，也不借图认小说人物。|
|E-BS-TIANZUN，[Met器物2015.500.7.10](https://www.metmuseum.org/art/collection/search/666569)|BS P 01a115c3-0f75-7fb3-a57e-05db8cc4f29f，2026-10-07，器物信息与说明；CC C 01a11617-3144-7942-ac64-85f15ffa55a8同日说明正文复核|Celestial Worthy是保留的备选证据；本件不采用Worthy组成另一套天尊涅，不宣告Worthy必道德褒义。|
|E-BS-NIRVANA，[SEP Buddha](https://plato.stanford.edu/entries/buddha/)|BS 2026-10-07开头与§1；CC同日导言、§1起首及其后不自我讨论；都未声称全条通读|只继承为Nirvana的强义负担及旧选择的限制材料。本P不由该外词证明本书单字涅语源；撤旧主选的积极借义消费，保访问史。|
|SRC-LOCAL-CRITICAL／ZHOR-005517，1390|固定W中文输入的accessed_at仍2026-08-10，后续2026-08-28链仅治理更新；本轮当前原文实读日2026-10-07另记|当前B571书内称名和场所外层；题头自身不证明十九层与入场方式，二者据本轮1912/1918等连续段和原P/C。|

grounds、of、trial空间/活动关系及R2的one name、our side、those是本P按当前原文设计的英语，不伪称外源给出现成《仙逆》整名。Nie保音继承BX/CB及既有拼写链；不据英文文献确定涅的完整中文历史义。来源说明所提其他称号/人物/占测组件不因本轮读到而纳入本P研究范围。旧403、失败下载、搜索摘要和未读底层书刊都不升级。
'''

PRODUCER = '''# 天尊涅共同构件与两处阵营失义：局部新P

2026-10-07。P **01a1166a-4659-7120-8321-cb54a2c61412**，取本job首`thread.started.thread_id`。本稿只生产R1/R2，交另一真实双语C和第三适格A；不签accepted、收据或M3通过。精确载荷为precise-delta.json和use-bindings.json，最终handoff-locks绑定。

R1选择 **Heavenly Venerable’s Nie Trials** 为1389体系共同名头，1390完整处所构式为 **the grounds of the Heavenly Venerable’s Nie Trials**，明确前称后的短式为 **the grounds of the Nie Trials**。R2恢复两个被删的文学作用：1518P10保“一个名字”的高潮，但Inner Realm方案必须等待精确中文窄修；1537P30以 **held partly by our side and partly by those cultivators of the Primordial Starfield** 保说者我方与敌方同时分区控制。

## 输入、优先与继承

已读根A `data/nomenclature/batches/attempts/M3-places-20261007-local-issues/adjudication.md`。BS P为01a115c3-0f75-7fb3-a57e-05db8cc4f29f，handoff **8ECE5BE217CAE42653CDE1D40714BFE1252FFD7F2B72BC86ED6EB2D65475FBDD**；CC C为01a11617-3144-7942-ac64-85f15ffa55a8，handoff **A551B00E733A2741804C91F51090831A5646013CED6EE88FA668358038C53C4A**。有效未涉部分继续为W→AY→BS九稿及CC的有界支持，不重做369整包，不把尚待整包A的范围写成accepted。

实际比较BX P 01a115ea-4430-7811-9d81-0e1e74a8775f，handoff **6B628AF414CD44A384987C46CD147063337470A17D6DBE0F351B73D62B504EE4**，以及CB C 01a11607-50b7-7f92-8895-d5b36e00b858，handoff **D2B970F0BE61EA56A914DB066E39E8B76B9C93D0CD797CF6487B5CA509F994BC**。不是只据根A转述其选词。BX operations40–43/45–47的1389真实旧文件后继、175处new_head及题名名头原字均保；44的入列短语不在本件。CB的F01/F02属别处说明，不据其未决扩大本件称号范围。

本P列出的字段/完整称名span优先，其余原有效链和条件继承。旧文件只作地址，绝不原地应用差分；不重写旧C索引、历史old_head、旧subject、未选REND或旧候选的状态。源版本仍B57118A8…／段索引4D6960D7…，M2 D82BBFAF…／中文projection F0CA8E51…，完整锁见input-locks。本轮未消费任何在途稿、未来源字、化灵草或苍龙修订。

## R1：同一名称的体系与处所

1912P31–37同一对话从天尊涅转至天尊涅之地、天尊涅试炼之地。改为Nie体系而留Nirvana场所，会让英语读者误以为另一个试炼；改天尊为Worthy亦会掩共同构件。我继承已受CB具体支持的Heavenly Venerable’s Nie Trials，并使grounds作透明空间外层。of将试炼名完整保在同一构式里；不另造Nie Grounds这个新的不透明专名。单数属格沿BX的泛指参与者结构，不因仙祖创造就译成创制者之名或认一个天尊独占。

原BS以Nirvana触发宗教回响的文学代价已明，但1945P9–10并不足以证明涅等于完整佛教涅槃。改回Nie有明确收益：保未定义余地，使后出的本书释名自行解释，而不用英语术语预先注入解脱。Heavenly/Worthy两种专业对应都可成立；本件选择Heavenly取共同称谓一致，不证明Worthy有错。Transformation先把涅释尽，Tianzun加Nie又弃已可辨的称谓头，均不取。

完整处所长式稍长，分为grounds / of the Heavenly Venerable’s / Nie Trials三个声组；名头内的属格不会再套一层Trials'。复述时the grounds of the Nie Trials较轻。可用enter/leave/at the grounds of the Nie Trials，the seventeenth level of the Nie Trials。grounds是复数形中心，不能写a grounds；不把它理解成地面操场。1918P22–32有传送阵、十九座悬空宫殿、大陆等候区；空间词足以包括这些，不能改成十九次考试或十九个独立国家。

175绑定按原顺序全部给出：73处天尊涅之地、4处天尊涅试炼之地（含1912题头）、98处裸称。前两类外层完整消费一次，裸称保体系或既有空间转喻，不强补grounds；此前同名已明才可the Nie Trials。每条保原锚、旧span、当前段hash、原new_head和精确consumption old/new。新增消耗span只扩到实际之地/试炼之地，不吞宫殿、层、内外、传送阵、动词或外围人物称号，不对内部天尊再发一次。两题名只处理称名片段，保原章号，不产整章题译稿。

声源与时序是构式的约束。1912赤发老者介绍十九层、元神离窍的进入方法及仙祖创造；P34模仿来由是其转述，P38–39古族及更上层联合试炼是据说/传闻，P43王林仍怀疑进入方法。1918才实际进入，叙述用神识，身体留在原处，传闻法宝所化仍是王林听闻；不能因at/enter/leave把肉身搬入。1944镜/水/叶为远观，1946分影认可与后来帝都册封不同；1955P55所谓血为元神精气。未亲读的这些旧段细则继承BS/CB实际责任，不冒称全部新读。

1945P9–10是年长者对弟子的解释，不换成无声源的旁白教义：1–9层、10层分界、11–19后九层须明悟道，故释名单元为 **The “Nie” in the name refers to those last nine levels.** 它只消费释名句，不替下一句“没闯过一层”作字面修复。继承C支持的通关获造化最低意义；1948P8–9的传承声音、P26–29王林的认识才进一步证实本地收益，不能倒灌最初命名或所有十九层。这里不另定造化词根，也不承诺复活、成佛或脱离轮回。没→每仍未安装。

通过、失败、所到层数、欲闯、未参加以及人物对战力的比较按BS/CB原用法继续；尤其1953同层可各自单独试炼、1972P5原第一层与冷笑、后期回忆/传闻不能由本次统一头词机械修正。

## R2：1518P10共同名字——条件稿

亲读1518P1–14：召河与罗天援军汇合，P8万众一心，P10连续两个“不是”舍地域分称，接“只有一个名字”形成共同阵营称名的高潮；P11援修与云海相接，P12转为界外入侵者。one cause只是目标相同，必须撤销。当前P10实字仍是“界外之修”，既不能悄译Inner而说源无冲突，也不能继续以不含名字的泛语遮去它。

我给唯一条件采用片段 **they bore one name alone: cultivators of the Inner Realm!**，对应“他们只有一个名字，那就是界外之修！”。前接“在这一刻／不是召河修士／不是罗天修士”须连贯保留，不让名字成为永久新组织或实际众人口号；此处声源是叙述者。Inner Realm条件由当前连续上下文明示，而不是外版、剧情百科或推测古史。

**该片段当前B571不可安装。** 依赖仅为此锚称名中外→内的独立中文窄修P/C/A、安装及新定本实际重新绑定。本P没有生成patch、修改中文、声称中文已接受，亦未预签未来hash。若将来该窄修不获支持，本条件稿不生效，须明确处理这一处；不回落到已判失义的one cause。字面Outer Realm只能作为当前冲突的审读事实，不能冒充本P选定的正确阵营。这个依赖不阻断本件R1与1537P30的独立审理。

## R2：1537P30我／彼战况——现行有界指代稿

亲读1537P20–36：炎雷子对王林疾述战争，P21/23/24反复“我界内”，P27已弥留，P28–29召河被侵略者盘踞，P30先说云海尚在我界内、再说昆虚因联盟总部七彩界如被分裂，P31第四战内外受敌的危局继续。故我方与“那些太古星辰之修”必须保留，不能只给under divided control。

本P选 **held partly by our side and partly by those cultivators of the Primordial Starfield**，只对应“被我界外与那些太古星辰之修，同时掌握”。our side沿此人连续发话中的我方，those保敌方距离；partly/partly承前面的分裂，明确两方各控一部，不像shared control容易让人联想合作共管。这里不证明精确分界、占有比例或全部太古星辰人口参战；同时占有而非先后易主的关系仍在。

代价是这个有界单位不逐字发出有冲突的界外地域名，借前文明示的我方回指；该代价明列，不能伪称完全逐字对应。前面昆虚、似被分裂的似、七彩界的因果以及后文战况必须保留。这与1518不同：此句报告谁控制哪里，核心是我彼占有；1518本身就在制造集体名字，不能用我方泛指替代名字。1537方案可在当前B571作为新P提案独立审；它不是外→内源校，也不裁定炎雷子整句字形已无疑。

## 交接与有限核验

precise-delta逐项记录现存文件hash、行号/行hash或JSON pointer、实际old/new，只有7个散文字段/片段及175个既有consumption字段发生后继变化；175个new_head及1389实际主选保留。用法附卷的完整span是本P新消费说明，不篡改BX原索引。条件操作明确不能在现版应用。

source-context列本轮亲读原字；reading-scope区分新读、继承与机械查锚；sources保原访问者、日期、页段层级。有限QA核输入前后hash、old字段精确匹配、175覆盖、锚/span、R2条件阻断和当前版本绑定，不以它裁文学。没有运行改变源或正式表的转换；府壁/东海/地星/forms中文留其获派P。

本件冻结后即停。请由主任务消费本确切锁交真实独立C及适格A；1518中文依赖须作为未解决条件明裁。没有用户生产或签收劳动要求，也没有因局部新P而接受未涉369整包或全部天尊词根。
'''

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['assemble','verify','freeze'])
    mode = parser.parse_args().mode
    if mode != 'freeze':
        assert not (JOB/'handoff-locks.json').exists(), 'Frozen: stop; no regeneration.'
    {'assemble': assemble, 'verify': verify, 'freeze': freeze}[mode]()
