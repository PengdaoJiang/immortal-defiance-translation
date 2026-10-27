"""Materialize this C's authored dispositions and read-only evidence, only in this job."""
import bisect
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-counterwalker-bead-interface-20261007-ck/job-01'
TASK = '01a11666-628c-7f92-bbeb-c32d18dace28'
PTASK = '01a11647-9138-7592-b036-506a981d0130'
EXPECTED_HANDOFF = '65C4C9EB85CA59B0423A9C7F5D66B7F856E7DF59B923D1433A0D9911CD9986CE'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def digest(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def write(name, obj):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen'
    dest = (JOB / name).resolve()
    assert dest.parent == JOB
    dest.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen'
    line = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
    event = json.loads(line)
    pline = (P / 'stdout.jsonl').read_bytes().splitlines()[0]
    pevent = json.loads(pline)
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    assert pevent == {'type': 'thread.started', 'thread_id': PTASK}
    assert TASK != PTASK
    assert sha(P / 'handoff-locks.json') == EXPECTED_HANDOFF
    h = read(P / 'handoff-locks.json')
    write('identity-evidence.json', {
        'role': 'counter-reviewer', 'event': event,
        'source': 'this job host-maintained stdout.jsonl first thread.started',
        'line_sha256_without_line_ending': digest(line),
        'producer_event': pevent,
        'producer_first_line_sha256_without_line_ending': digest(pline),
        'mutable_log_whole_file_not_locked': True,
    })

    scope = {}
    def setscope(rel, value):
        scope[rel] = value
    for name in ['producer.md', 'exact-deltas.json', 'usage-map.json', 'handoff.md']:
        setscope((P / name).relative_to(ROOT).as_posix(), '完整亲读；文学判断只限派单范围')
    setscope((P / 'source-evidence.json').relative_to(ROOT).as_posix(), '结构和全部167段逐字机械比对；167原段从锁定段落清单独立展示亲读，另补75段')
    setscope((P / 'input-manifest.json').relative_to(ROOT).as_posix(), '定向读3004输入/来源限度字段，其余只核锁与路径，不称全文文学阅读')
    setscope((P / 'handoff-locks.json').relative_to(ROOT).as_posix(), '完整解析核锁与身份、阶段、受审边界')
    setscope((P / 'verify_and_freeze.py').relative_to(ROOT).as_posix(), '首145行只读检查其有限QA方法；未执行P脚本或重签P')
    setscope('AGENTS.md', '全文亲读；现行入口仅用宿主摘入节，不重读历史页')
    setscope('data/governance/schema.md', '全文亲读；未写正式收据')
    setscope('build/zh-critical.txt', '整文件hash；242所读段以严格全局顺序对应到生成行，未称全书文学亲读')
    setscope('build/manifests/paragraphs.jsonl', '242段独立连续窗口亲读；全表只用于逆行者字串机械召回和生成行对应')
    setscope('data/editorial/m2-chinese-nomenclature-snapshot.json', '整文件hash；读source_critical与chinese_projection锁值，不重算全projection')
    setscope('data/nomenclature/items.tsv', '2469/3003/3004现行中文行亲读，其余仅hash')
    for category in ['artifacts', 'persons']:
        setscope(f'data/nomenclature/batches/attempts/M3-{category}-20261007-complete/adjudication.md', '全文亲读；仅继承本接口权限和限制，不复审整包')
    base = 'build/cli-construction/'
    named = {
        'm3-three-natural-packages-producer-20261007-w/job-03/artifact-naming.md': '150–218全文亲读；首次193–215输出截断后补齐，非全文整包',
        'm3-three-natural-packages-producer-20261007-w/job-03/artifact-inputs.json': '3004完整item/navigation、NEG-LATE-N06组处置理由限度定向亲读；其余不重审',
        'm3-resume-natural-producers-20261007-ay/job-03/artifact-naming.md': '507–541完整亲读，未重做器物整包',
        'm3-three-local-and-artifacts-counters-20261007-br/job-04/review.md': '17–23亲读，重点第三批21；旧C仅审旧字节',
        'm3-resume-natural-producers-20261007-ay/job-06/decisions.md': '102–106亲读，重点104人物类根及用法限域',
        'm3-resume-natural-producers-20261007-ay/job-06/sources.md': '定向读访问/继承及Counterwalkers来源说明命中行7/19/21/25/29/33；未访问网页',
        'm3-species-persons-counters-20261007-bh/job-02/item-review.md': '164–166亲读，165为目标项',
        'm3-species-persons-counters-20261007-bh/job-02/use-review.md': '35–38亲读，37为E3目标接口',
        'm3-species-persons-counters-20261007-bh/job-02/sources-review.md': '定向亲读访问与继承说明3/12/13/14/18/20；未重新外访',
        'm3-local-final-and-long-resume-20261007-bz/job-03/selections.tsv': '397完整原行经exact-deltas亲读并对原文件核同，非全表文学阅读',
        'm3-local-final-and-long-resume-20261007-bz/job-03/producer.md': '39完整原行及3003精确片段亲读；其它结论不重审',
        'm3-local-final-and-long-resume-20261007-bz/job-03/use-rules.md': '54完整原行与局部名根亲读',
        'm3-local-final-and-long-resume-20261007-bz/job-03/n2-sources.md': '26完整原行与文学造词限度亲读',
        'm3-techniques-cultural-producers-20261007-bl/job-01/producer.md': '567完整原行亲读；1322/1726–1728排除只沿P继承，不冒新读',
        'm3-techniques-changzun-counters-20261007-cg/job-01/counter-review.md': 'R3全节23–28亲读，不重审其它R项',
        'm3-techniques-changzun-counters-20261007-cg/job-01/item-review.tsv': '397的3003完整行亲读',
        'm3-techniques-changzun-counters-20261007-cg/job-01/sources-review.md': '9及45的L/接口说明亲读',
        'm3-techniques-changzun-counters-20261007-cg/job-01/review-decisions.json': '3003→R3定位命中行；其余仅hash',
        'm3-techniques-changzun-counters-20261007-cg/job-01/handoff-locks.json': '核完整冻结状态、身份及所审bz handoff绑定，不签其未审新字节',
    }
    for k, v in named.items():
        setscope(base + k, v)
    files = {x['path']: x['sha256'] for x in h['inputs'] + h['outputs']}
    files[(P / 'handoff-locks.json').relative_to(ROOT).as_posix()] = EXPECTED_HANDOFF
    for extra in ['data/editorial/patches.json', 'data/governance/task-receipts.tsv', 'scripts/novel_pipeline.py']:
        files[extra] = sha(ROOT / extra)
        setscope(extra, '只读未改见证；pipeline仅定向查看source_line/critical生成机制命中位置，不执行')
    inputs = []
    for path, expected in files.items():
        assert sha(ROOT / path) == expected, path
        inputs.append({'path': path, 'sha256': expected, 'bytes': (ROOT / path).stat().st_size,
                       'reading_scope': scope.get(path, '仅机械核hash/链接；实质内容按受审P及已读A限度继承，不称本C亲读')})
    write('input-manifest.json', {'counter_task_id': TASK, 'captured_at': datetime.now(timezone.utc).isoformat(),
                                'inputs': inputs, 'limits': '本C实际阅读以逐文件scope及source-reading为准；没有外访或历史日志通读。'})

    e = read(P / 'source-evidence.json')
    windows = {int(k): v for k, v in e['windows'].items()}
    windows[1183] = [[1, 46]]
    windows[1215] = [[1, 10], [36, 46]]
    windows[1252] = [[1, 61]]
    allp = [json.loads(s) for s in (ROOT / 'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    critical_lines = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines()
    index = {}
    for n, s in enumerate(critical_lines, 1):
        index.setdefault(s, []).append(n)
    prev = 0
    selected = []
    hits = []
    literal_count = 0
    for p in allp:
        values = index[p['zh_critical']]
        loc = bisect.bisect_right(values, prev)
        assert loc < len(values), p['paragraph_id']
        prev = values[loc]
        if '逆行者' in p['zh_critical']:
            hits.append(p['paragraph_id'])
            literal_count += p['zh_critical'].count('逆行者')
        c = int(p['source_unit_id'][3:])
        if c in windows and any(a <= p['ordinal'] <= b for a, b in windows[c]):
            assert digest(p['zh_critical'].encode('utf-8')) == p['critical_sha256']
            selected.append({'anchor': p['paragraph_id'], 'baseline_source_line': p['source_line'],
                             'generated_critical_line': prev, 'text': critical_lines[prev - 1],
                             'critical_sha256': p['critical_sha256']})
    assert len(selected) == 242
    selected_by_id = {x['anchor']: x for x in selected}
    assert len(e['paragraphs']) == 167
    for p in e['paragraphs']:
        assert selected_by_id[p['anchor']]['text'] == p['text']
        assert selected_by_id[p['anchor']]['critical_sha256'] == p['critical_sha256']
    assert hits == e['literal_hit_anchors'] and len(hits) == 23 and literal_count == 24
    write('source-reading.json', {
        'counter_task_id': TASK, 'source_binding': h['source_binding'],
        'windows_requested': windows, 'paragraph_count': len(selected),
        'producer_window_paragraphs': 167, 'additional_paragraphs': 75,
        'literal_query': '逆行者', 'literal_hit_anchors': hits, 'literal_occurrences': literal_count,
        'paragraphs': selected,
        'mapping': 'Read from locked manifest; independently matched in strict global paragraph order to B571 generated text. source_line is baseline provenance, not a generated-line index.',
        'limits': '242 paragraphs actually displayed/read; global text matching and literal scan are mechanical, not whole-book literary reading.'})

    ds = read(P / 'exact-deltas.json')['deltas']
    dnotes = {
        'D1': ('support-name-and-routes-revise-example', ['R2'], '新珠名、类定语、复数/省称和数量边界可支持；1253试句calculate a chance of survival须改，整行不能无条件消费。'),
        'D2': ('support-with-stated-scope', [], '完整名、限定短称和1252新呼告实审可取；不把泛称诸术并入3003。'),
        'D3': ('support-with-stated-scope', [], '只替3003片段明确人物已裁接口和新字节待审裁；同一行其它结论未受本C重新审定。'),
        'D4': ('support-with-stated-scope', [], '仅统一人物根的连写，不更改元神或其它列举接口。'),
        'D5': ('support-with-stated-scope', [], '文学造词示例与新主选同形；没有外部整名先例声称。'),
        'D6': ('support-with-stated-scope', [], '力的来源根同形；1252/1253/1267的推衍与其它逆行者力量仍分路。'),
    }
    delta_rows = []
    for d in ds:
        disposition, issues, reasoning = dnotes[d['delta_id']]
        raw = (ROOT / d['input_path']).read_text(encoding='utf-8-sig')
        assert sha(ROOT / d['input_path']) == d['input_sha256']
        assert raw.splitlines()[d['line'] - 1] == d['before_line']
        assert raw.count(d['before']) == 1
        assert d['before_line'].replace(d['before'], d['after'], 1) == d['after_line']
        delta_rows.append({'delta_id': d['delta_id'], 'reviewed_exact_producer_delta': d,
                           'counter_disposition': disposition, 'issues': issues, 'reasoning': reasoning})
    write('delta-review.json', {'counter_task_id': TASK, 'producer_task_id': PTASK,
                              'reviewed_exact_deltas_sha256': sha(P / 'exact-deltas.json'),
                              'status': 'completed-counter-opinions-not-adjudication', 'deltas': delta_rows})

    u = read(P / 'usage-map.json')
    reasons = [
        '大喝者为苍松子；七彩入珠、珠崩出闪电。类称召语沿已裁人物接口，不表示多人肉身到场。',
        '低喝、再次取另一枚，继而崩珠显巨指；不与前一颗并实例。',
        '苍松子低喝，三颗投出而一颗先崩，虚影出剑气；不可建立三珠三人的对应。',
        '玉简作者回顾第一次逆行者出现及四师叔转化；类别复数和可数单人分开，同段两次字串不漏。',
        '第三枚玉简作者只知可封神通并搜得珠，尚不知究为何物。seal arts inside保被封的是能力。',
        '强大逆行者为复数，所有人的神通被封；没有分配每珠人数。their arts与施受一致。',
        'R1：当前十枚初见；限定性the beads ... had used把既往使用履历赋给眼前实物，与早先崩珠链冲突。须显明同类辨认。',
        '苍松子另取珠、喷血、吸七彩、崩珠现模糊身影并询位；不升级为真身出珠或3003专名。',
        '莫非试认保疑问；洞府人被禁制困而其神通被吸走，不能把眼前的人封入珠。',
        '白发老者低沉召语；随后虚影、巨盘、剑为多种显形，沿人物召语不并3003。',
        '七彩神通明确全是逆行者之术，复数arts of保诸术和能力来源，不换专术单名。',
        'every与here保全部/此地；show yourselves与下段虚影相容。只是命名呼告片段，守界号令前句仍需保。',
        '白发老者平静自夸所调用神通；I command不等制作人物或拥有所有珠，强弱断言保说话者。',
        '老者掐诀，诸神通降向王林；arts避免把此处写成人体群直接扑来。',
        '这一场的全部攻击崩溃，不是全类人死亡或全部库存珠毁；all的范围限当前。',
        '王林回顾知晓其存在，同句仿珠另列，英语existence不添制造史或把仿珠并原珠。',
        '王林在融合后清晰感知心念即可召术，仍是可用性而非已召出；封在珠内的arts中心正确。',
        '王林平静声，先借魂抛珠爆开，再召出巨盘；感叹号不覆盖声音叙述。',
        'that art为当前巨盘一般术回指；王林分离魂并离去不看结果，不把它当推算专术。',
        '前段已指天运一指借魂，后段限定威力；Counterwalker soul为魂来源构式，保更多耗王林元力，不接元神译根。',
        '新完整呼告可支持：P60明确体内召逆行之术，允许把算天地之术接成单一召术宾语；保低沉肃杀和以身为天地。',
        'R2：Counterwalker bead与used媒介关系可支持；calculate a chance of survival偏概率计算，未精确保留推衍具体活路。',
        '过去完成时只回顾1252所取那一颗，during his calculation可容推衍；当前不是复活实珠，玉佩在下一段才明揭。',
    ]
    assert len(reasons) == len(u['source_uses']) == 23
    uses = []
    for n, (p, why) in enumerate(zip(u['source_uses'], reasons), 1):
        issues = ['R1'] if n == 7 else ['R2'] if n == 22 else []
        uses.append({'use_id': f'U{n:02}', 'anchor': p['anchor'],
                     'reviewed_english_fragment': p['english_fragment'], 'reviewed_producer_row': p,
                     'counter_disposition': 'revise-exact-english-fragment' if issues else 'support-with-stated-scope',
                     'issues': issues, 'reasoning': why})
    cn = [
        '封术与人工祭炼分别有玉简声源；十枚是后来新见。该组通用片段可支持，U07的具体关系句另须R1返修。',
        '1184裸称保持仿珠、十枚、失败品语境；判断与推测归王林，不能逐处加Counterwalker。',
        '出界无用→融合可运转→感知可召→分离光消；并非这次已召成。',
        '借魂、取一石珠、抛出、爆开、巨盘神通依次；不命为Ni Compass或Heaven-Defiance Compass。',
        '一生逆修非类名；数珠取一→珠崩漩涡→吞入→体内术。Counterwalking Art仅此明确推算语境。',
        '回顾毁珠而后揭玉佩生机；a chance of survival在该组独立机会义可用，R2针对calculate搭配而非禁chance全词。',
        '各苍松子事件的珠数与虚影分开；三珠一先崩，不据单复定语推每珠一人。',
    ]
    contexts = [{'context_id': f'G{i:02}', 'reviewed_producer_context': p,
                 'counter_disposition': 'support-with-stated-scope', 'reasoning': why}
                for i, (p, why) in enumerate(zip(u['local_contexts'], cn), 1)]
    write('use-review.json', {'counter_task_id': TASK, 'producer_task_id': PTASK,
                            'reviewed_usage_map_sha256': sha(P / 'usage-map.json'),
                            'source_uses': uses, 'local_contexts': contexts,
                            'summary': {'literal_paragraphs': 23, 'literal_occurrences': 24,
                                        'supported_rows': 21, 'revise_rows': 2, 'supported_context_groups': 7},
                            'limits': 'English directions in C are not replacement P bytes or future acceptance; adjudicator decides.'})
    print(json.dumps({'prepared': True, 'counter_task_id': TASK, 'inputs': len(inputs),
                      'source_paragraphs': len(selected), 'deltas': len(ds), 'uses': len(uses),
                      'contexts': len(contexts)}, ensure_ascii=False))

if __name__ == '__main__':
    main()
