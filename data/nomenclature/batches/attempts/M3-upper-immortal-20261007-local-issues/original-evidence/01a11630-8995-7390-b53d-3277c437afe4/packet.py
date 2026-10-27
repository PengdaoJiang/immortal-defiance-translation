"""Local delta/evidence packaging only; never installs or rewrites upstream files.

prepare writes this job's unfrozen packet. verify is read-only and prints QA.
freeze runs QA, writes its report and handoff, then writes the final lock last.
This is not a Chinese-text transform or a substitute for novel_pipeline validation.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
REL = JOB.relative_to(ROOT).as_posix()
P = 'build/cli-construction/m3-upper-immortal-local-producer-20261007-ca/job-01'
C = 'build/cli-construction/m3-six-ready-counters-20261007-cc/job-04'
A = 'data/nomenclature/batches/attempts/M3-upper-immortal-20261007-local-issues/adjudication.md'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07'
AH = 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02'
BS = 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02'
TASK = '01a11630-8995-7390-b53d-3277c437afe4'
P_LOCK = 'B2AF09C4AB2AA5704F860252CCB830BBF2EE60BB3DBCD38D48FEF0D749644F2F'
C_LOCK = '7B30A6F93B2F9D8909E5B98CA157010D13DA8AB42E4C70000C51CD20BDD3BBBC'
RANGES = [(584, 14, 22), (772, 47, 53), (779, 1, 14), (790, 11, 24)]
REPLACEMENTS = {
    'UI-003': ('a cultivator of merely the High Immortal class',
               'a mere High Immortal-class qi adept'),
    'UI-020': ('Would you go there now, High Immortal?',
               'Do you wish to go there now, High Immortal?'),
}
HOST_FILES = {'prompt.txt', 'request.json', 'request.json.tmp', 'prompt.txt.tmp',
              'stdout.jsonl', 'stderr.log', 'result.md'}


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def ref(path):
    data = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(data), 'bytes': len(data)}


def write(name, value):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen: all mutations prohibited'
    assert name not in HOST_FILES and '/' not in name and '\\' not in name
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)+'\n'
    (JOB/name).write_bytes(text.encode('utf-8'))


def identity():
    with (JOB/'stdout.jsonl').open(encoding='utf-8') as stream:
        line = stream.readline().rstrip('\r\n')
    event = json.loads(line)
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    return {'event': event, 'record_without_line_ending': line,
            'record_sha256': digest(line.encode('utf-8')),
            'source': REL+'/stdout.jsonl:first-line',
            'limit': 'Only first runtime event; no hash of the growing host log.'}


def paras():
    result = {}
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            result[row['paragraph_id']] = row
    return result


def selected_windows(all_paras):
    return [all_paras[f'SU-{u:06d}-P{n:04d}']
            for u, lo, hi in RANGES for n in range(lo, hi+1)]


def input_locks():
    # Expectations are inherited from actual frozen locks, not newly guessed.
    expected = {P+'/handoff-locks.json': P_LOCK, C+'/handoff-locks.json': C_LOCK}
    for folder in (P, C):
        handoff = read_json(ROOT/folder/'handoff-locks.json')
        for row in handoff['outputs']:
            previous = expected.setdefault(row['path'], row['sha256'])
            assert previous == row['sha256']
        for row in read_json(ROOT/folder/'input-locks.json')['inputs']:
            previous = expected.setdefault(row['path'], row['sha256'])
            assert previous == row['sha256']
    for path in ('AGENTS.md', 'data/governance/schema.md', A):
        expected.setdefault(path, digest((ROOT/path).read_bytes()))
    full = {'AGENTS.md', 'data/governance/schema.md', A,
            P+'/producer.md', P+'/sources.md', P+'/uses.md', P+'/duplicate-coverage.json',
            C+'/counter-review.md', C+'/use-review.md', C+'/source-review.md'}
    specific = {
        AY+'/producer.md': 'Lines 7,159,362; 152–161 displayed/read for the qi-adept context.',
        AY+'/sources.md': 'Lines 1–36 read; only qi at30 and AH source inheritance used.',
        AH+'/producer.md': 'Exact duplicate/retained targets:67,79–81,94,96,156–157.',
        AH+'/sources.md': 'Date header and OUP-adept line25; other local references inherited.',
        BS+'/counter-review.md': '47 and122–133, specifically129 for qi adept.',
        BS+'/sources-review.md': 'Header1–12 and36–46, specifically43 for qi component limits.',
        'data/nomenclature/name-analysis.tsv': 'NAME-000591,000805,000895,000896 only.',
        'data/nomenclature/chinese-origins.tsv': 'ZHOR-009380,009381,012753,011542–011544; old005085/005086 seen but no old external claim revived.',
        'data/nomenclature/items.tsv': 'NOM-003099 row only.',
        P+'/uses.jsonl': '33 values read through uses.md; exact target rows read; whole JSON mechanically checked.',
        'build/manifests/paragraphs.jsonl': '44 complete paragraphs in the four declared continuous windows; other data loaded only for checks.',
        'build/zh-critical.txt': 'Full bytes hashed; the 44 windows matched to this generated text, no whole-book reading claimed.',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': 'Header/declarations read; projection field bound, no PROJECT rerun.',
    }
    duplicates = read_json(ROOT/P/'duplicate-coverage.json')
    for row in duplicates['changes']+duplicates['retained_or_outside']:
        specific.setdefault(row['path'], 'Only specified current duplicate/retained lines (or Upper hits in reading-notes); no whole old package reread.')
    rows = []
    for path in sorted(expected):
        record = ref(ROOT/path)
        assert record['sha256'] == expected[path], 'Changed input: '+path
        record['expected_sha256'] = expected[path]
        record['contact'] = ('Full literary/instruction document read.' if path in full
                             else specific.get(path, 'Hash/chain verification or inherited record only; no new literary rereading claim.'))
        rows.append(record)
    inherited = read_json(ROOT/P/'input-locks.json')
    return {'producer_task_id': TASK, 'identity': identity(), 'stage': 'M3', 'accepted': False,
            'dispatch': 'Root AGENTS read; current-entry excerpt supplied by host, continuation page not reopened.',
            'source_critical_sha256': inherited['source_critical_sha256'],
            'm2_snapshot_sha256': inherited['m2_snapshot_sha256'],
            'chinese_projection_sha256': inherited['chinese_projection_sha256'],
            'projection_limit': 'Current snapshot declaration only; no independent whole-project projection recomputation.',
            'inputs': rows, 'new_external_access': False}


def make_delta():
    uses = {r['use_id']: r for r in map(json.loads, (ROOT/P/'uses.jsonl').read_text(encoding='utf-8').splitlines())}
    changes = []
    for use_id, (old, new) in REPLACEMENTS.items():
        for name in ('uses.jsonl', 'uses.md', 'producer.md'):
            if use_id == 'UI-020' and name == 'producer.md':
                assert old not in (ROOT/P/name).read_text(encoding='utf-8')
                continue
            path = ROOT/P/name
            lines = path.read_text(encoding='utf-8').splitlines()
            matches = [(i, text) for i, text in enumerate(lines, 1) if old in text]
            assert len(matches) == 1
            n, line = matches[0]
            assert line.count(old) == 1
            start = line.index(old)
            changes.append({'delta_id': f'UI-R-{len(changes)+1:03d}', 'use_id': use_id,
                            'path': path.relative_to(ROOT).as_posix(), 'file_sha256': ref(path)['sha256'],
                            'line_1based': n, 'line_sha256_utf8_without_newline': digest(line.encode('utf-8')),
                            'start_char_in_line': start, 'end_char_in_line': start+len(old),
                            'old': old, 'new': new, 'occurrences_in_line': 1,
                            'action': 'proposed_consumption_overlay_only'})
    source_bindings = [{k: uses[uid][k] for k in ('use_id', 'anchor', 'source_critical_sha256',
                        'source_phrase', 'start_char', 'end_char', 'root_occurrence', 'selected_root')}
                       for uid in REPLACEMENTS]
    return {'producer_task_id': TASK, 'stage': 'M3', 'accepted': False,
            'base_handoff': ref(ROOT/P/'handoff-locks.json'),
            'application': 'Unique exact old/new authority for two uses; after actual distinct bilingual C and eligible A, main alone may consume it. Never mutate frozen targets or reuse their producer identity for these new bytes.',
            'source_bindings': source_bindings, 'changes': changes,
            'producer_UI020_disposition': 'No old English duplicate in producer.md; its grouped790P22 reference remains unchanged.',
            'unchanged': {'other_use_count': 31, 'total_use_count': 33,
                          'duplicate_coverage': ref(ROOT/P/'duplicate-coverage.json'),
                          'duplicate_changes_count': 13, 'retained_or_outside_count': 10},
            'not_an_installation': True}


def make_evidence(all_paras):
    out = ['# 本轮直接源窗、锚和继承说明', '',
           f'P：`{TASK}`；实际本轮中文阅读日期2026-10-07。只读现行generated critical text。', '',
           '源窗共44段：584P14—22（9）、772P47—53（7）、779P1—14（14）、790P11—24（14）。以下逐段照录，不改源字；段SHA为zh_critical字符串的UTF-8字节，不含文件行分隔符。', '',
           '## 连续中文原文', '']
    for row in selected_windows(all_paras):
        out += [f"### {row['paragraph_id']}", '', f"段SHA-256：`{row['critical_sha256']}`", '', row['zh_critical'], '']
    out += ['## 两个消费锚', '',
            '|用法|源锚|半开范围|中文span|', '|---|---|---|---|',
            '|UI-003|SU-000779-P0011|[32,42)|区区上仙级别的炼气士|',
            '|UI-020|SU-000790-P0022|[18,27)|上仙现在可是要去？|', '',
            '原字符坐标包括段首空格。两个span保持原样；本轮不另称元神、品数、黄龙或796受称者。', '',
            '## 直接命名理由和来源记录', '',
            f'- `{AY}/producer.md:159`：qi adept承772—779，练／炼同译但不改中文，区别入门境阶。',
            f'- `{BS}/counter-review.md:129`：旧C支持古称区分；第47行保High/grade与非最高阶、非身体永存等限度。旧身份和锁不转署本P。',
            f'- `{P}/sources.md`及`{C}/source-review.md`已全文读。旧High/Upper比较和Immortal/grade来源整体按这些文件的URL、日期、页段、失败记录、责任继承；本轮无外访、无重选词根。', '',
            '|直接相关旧源|原日期／原接触层级|本次继承用途及限度|', '|---|---|---|',
            f'|AY SEP-Laozi2026：<https://plato.stanford.edu/archives/spr2026/entries/laozi/>|2026-10-07；AY sources.md:30，§4网页152—161；本P只读本地记录。|qi及qi-cultivation提供文化词根；不称整名qi adept在该文已有，不移入河上公体系、方法或实际效力。|',
            f'|AH OUP-adept：<https://www.oxfordlearnersdictionaries.com/definition/english/adept_2>|2026-10-07；AH sources.md:25，名词义网页正文；AY明确继承。|adept组件表熟手，不授独占宗教职权。与qi的组合为锁定P文学构式；bs sources-review.md:43保该层次。|',
            '|P N2-SEP／C-SEP：<https://plato.stanford.edu/archives/fall2024/entries/daoism-religion/>|P/C原2026-10-07；§6／6.1及6.2开头，C定位L285—299。|沿原Immortal语域，不认证小说四类表或肉身不死；不是本人重访。|',
            '|P N2-HIGH／N2-UPPER：<https://www.oxfordlearnersdictionaries.com/definition/english/high_1>；<https://www.oxfordlearnersdictionaries.com/definition/english/upper_1>|P/C原2026-10-07；各自sources所列义项／音标；P最初upper无后缀失败也保原记录。|只支构件比较；High整名及小说适用是原P/C的文学判断，本轮保根。|',
            '|P N2-GRADE：<https://www.oxfordlearnersdictionaries.com/definition/english/grade_1>|P/C原2026-10-07；义2—4网页正文。|品标grade与本句无数字class区别保留；不建立现实官制或全书换算。|',
            '|C-PRON：<https://www.oxfordlearnersdictionaries.com/definition/english/immortal_1>|C原2026-10-07；L88—108音标／通常义。|仅继承C实际读音与字面联想比较；本轮未听录音或重核音标，不新增声学结论。|',
            '|旧Columbia：<https://afe.easia.columbia.edu/cosmos/ort/daoism.htm>|AC／bh原2026-10-07相关网页段；直接P/C都标继承。|immortals/transcendents对照沿原层级；本轮不冒全文或重新访问。|',
            '|M2上仙：<https://dict.revised.moe.edu.tw/dictView.jsp?ID=132076&la=0&powerMode=0>|SRC-M2-M391-094、SRC-M2-L499B-082；2026-10-04；辞书页面及古籍转引层级。|称人仙义可参，升仙动作义及所转引九等不能当小说品数表。|',
            '|M2炼气士：<https://dict.revised.moe.edu.tw/dictView.jsp?ID=64412&q=1&word=%E9%8D%8A>|SRC-M2-L499A-028；2026-10-03，承cultivation-three的C；当前挂接C未重访，本P也未重访。|完整称人义；不证明现实最早用词或统一职业，不授权改小说练／炼。|',
            '|M2气词族：<https://dict.revised.moe.edu.tw/dictView.jsp?ID=54428&la=0&powerMode=0>；<https://zh.daoinfo.org/index.php?title=%E7%85%89%E6%B0%A3&variant=zh-hans>|SRC-M2-L499A-026／027；2026-10-03继承；前者辞书释义1—3，后者机构参考页，非古籍原典／同行评议论文。|只保炼养／呼吸等词域；不输入小说具体进阶、路线、医疗效力或化元机制。|', '',
            '旧ZHOR-005086在本次定位时看见；现行011542—011544明限旧封神直引无需恢复。本轮不重新采用旧直引，不为选英语构式恢复其外部断言。bs及其原上游AH/AY真实身份沿锁定记录，不将旧外访日期写成新访问日期。', '',
            '## 本轮实读的现行中文记录', '',
            '下面按记录ID摘出原始TSV整行；文件哈希在input-locks.json。引用是继承当前附着边界，不作新M2采用。', '']
    selections = [('data/nomenclature/items.tsv', {'NOM-003099'}),
                  ('data/nomenclature/name-analysis.tsv', {'NAME-000591','NAME-000805','NAME-000895','NAME-000896'}),
                  ('data/nomenclature/chinese-origins.tsv', {'ZHOR-009380','ZHOR-009381','ZHOR-012753','ZHOR-011542','ZHOR-011543','ZHOR-011544'})]
    for path, ids in selections:
        out += [f'### {path}', '']
        for line in (ROOT/path).read_text(encoding='utf-8').splitlines():
            if line.split('\t')[0] in ids:
                out += ['```text', line, '```', '']
    out += ['## 阅读和未重读的明确界线', '',
            '直接P/C文学理由和13条DUP／10条保留去向全读；所有旧目标指定行也已读。33处具体命名值经uses.md全读，对应JSON作字段检查。P的source-inventory、254段阅读，C的346段／108导航，以及106／343项全包责任均只按旧记录继承；本P不声称重读那些正文或重做其文学判断。', '',
            '输入清单逐文件contact区分全文、指定行与仅机械核哈希。读取文件作哈希或解析导航不是全文文学阅读。正文实读仅上列44段；外源无新搜。formal projection仅核现行快照声明，未重跑PROJECT。', '']
    return '\n'.join(out)


def prepare():
    assert not (JOB/'handoff-locks.json').exists()
    assert ROOT.name == 'immortal-defiance-translation'
    locks = input_locks()
    write('input-locks.json', locks)
    write('exact-delta.json', make_delta())
    write('source-evidence.md', make_evidence(paras()))
    subject = {'stage': 'M3', 'scope': ['UI-003','UI-020'], 'status': 'proposed_for_new_C_A',
               'producer_task_id': TASK, 'payloads': [ref(JOB/name) for name in
               ('exact-delta.json','source-evidence.md','input-locks.json')],
               'unchanged_base': ref(ROOT/P/'handoff-locks.json'),
               'limit': 'Local actual-byte delta subject; not installed formal M3 subject, no future acceptance.'}
    write('production-subject.json', subject)
    text = (JOB/'producer.md').read_text(encoding='utf-8')
    text, count = re.subn(r'(?m)^subject_sha256: (?:PENDING_SUBJECT|[0-9A-F]{64})$',
                         'subject_sha256: '+ref(JOB/'production-subject.json')['sha256'], text)
    assert count == 1
    write('producer.md', text)
    print(json.dumps({'prepared': True, 'task_id': TASK, 'changes': 5, 'source_paragraphs': 44}))


def verify():
    checks = []
    def check(name, passed, detail=None):
        row = {'check': name, 'passed': bool(passed)}
        if detail is not None:
            row['detail'] = detail
        checks.append(row)
    ident = identity()
    check('Own first thread.started identity; distinct from direct P/C/A',
          ident['event']['thread_id'] == TASK and TASK not in
          {'01a11603-5209-7941-b50e-ff09f3685064', '01a11617-30ef-7570-a682-3e270185b816',
           '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'})
    locks = read_json(JOB/'input-locks.json')
    mismatches = [x['path'] for x in locks['inputs'] if ref(ROOT/x['path'])['sha256'] != x['sha256']]
    check('All declared actual inputs unchanged', not mismatches,
          {'count': len(locks['inputs']), 'mismatches': mismatches})
    for folder, expected in ((P,P_LOCK),(C,C_LOCK)):
        handoff = read_json(ROOT/folder/'handoff-locks.json')
        check('Exact direct handoff '+folder, ref(ROOT/folder/'handoff-locks.json')['sha256']==expected)
        check('All direct handoff outputs '+folder, all(ref(ROOT/f['path'])['sha256']==f['sha256'] for f in handoff['outputs']), len(handoff['outputs']))
    check('B571 critical and D82B snapshot file locks',
          ref(ROOT/'build/zh-critical.txt')['sha256']==locks['source_critical_sha256'] and
          ref(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')['sha256']==locks['m2_snapshot_sha256'])
    snapshot = read_json(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    check('F0CA snapshot declaration (not PROJECT recomputation)', snapshot['chinese_projection_sha256']==locks['chinese_projection_sha256'])
    delta = read_json(JOB/'exact-delta.json')
    check('Exactly five English-only edits to three declared files',
          len(delta['changes'])==5 and {x['path'] for x in delta['changes']}=={P+'/'+n for n in ('producer.md','uses.md','uses.jsonl')} and
          [x['use_id'] for x in delta['changes']].count('UI-003')==3 and
          [x['use_id'] for x in delta['changes']].count('UI-020')==2)
    virtual = {}
    for row in delta['changes']:
        path = ROOT/row['path']
        check('Locked old target '+row['delta_id'], ref(path)['sha256']==row['file_sha256'])
        lines = path.read_bytes().splitlines(keepends=True)
        raw = lines[row['line_1based']-1]
        text = raw.decode('utf-8').rstrip('\r\n')
        start, end = row['start_char_in_line'], row['end_char_in_line']
        check('Exact old literal/line/span '+row['delta_id'],
              digest(text.encode('utf-8'))==row['line_sha256_utf8_without_newline'] and
              text[start:end]==row['old'] and text.count(row['old'])==1)
        values = virtual.setdefault(row['path'], path.read_bytes())
        old, new = row['old'].encode('utf-8'), row['new'].encode('utf-8')
        check('Unique literal and selected value '+row['delta_id'], values.count(old)==1 and
              (row['old'],row['new'])==REPLACEMENTS[row['use_id']])
        virtual[row['path']] = values.replace(old,new,1)
    original = [json.loads(x) for x in (ROOT/P/'uses.jsonl').read_text(encoding='utf-8').splitlines()]
    proposed = [json.loads(x) for x in virtual[P+'/uses.jsonl'].decode('utf-8').splitlines()]
    changed = [old['use_id'] for old,new in zip(original,proposed) if old!=new]
    check('33 total, only two English fields change, other31 exact record bytes unchanged',
          len(original)==len(proposed)==33 and changed==['UI-003','UI-020'] and
          all({k:v for k,v in old.items() if k!='english'}=={k:v for k,v in new.items() if k!='english'} for old,new in zip(original,proposed)) and
          all(a==b for a,b in zip((ROOT/P/'uses.jsonl').read_bytes().splitlines(keepends=True), virtual[P+'/uses.jsonl'].splitlines(keepends=True))
              if json.loads(a)['use_id'] not in REPLACEMENTS))
    for use_id,(old,new) in REPLACEMENTS.items():
        for name in ('uses.jsonl','uses.md') + (('producer.md',) if use_id=='UI-003' else ()):
            value=virtual[P+'/'+name].decode('utf-8')
            check('Synchronized '+use_id+' '+name, old not in value and value.count(new)==1)
    check('UI020 no producer literal manufactured', REPLACEMENTS['UI-020'][0] not in (ROOT/P/'producer.md').read_text(encoding='utf-8'))
    all_paras=paras()
    for row in delta['source_bindings']:
        p=all_paras[row['anchor']]
        check('Unchanged source anchor '+row['use_id'],
              p['zh_critical'][row['start_char']:row['end_char']]==row['source_phrase'] and
              digest(p['zh_critical'].encode('utf-8'))==p['critical_sha256']==row['source_critical_sha256'])
    windows=selected_windows(all_paras)
    critical=(ROOT/'build/zh-critical.txt').read_text(encoding='utf-8')
    evidence=(JOB/'source-evidence.md').read_text(encoding='utf-8')
    check('44 actual consecutive paragraphs in evidence match critical and paragraph hashes',
          len(windows)==44 and all(p['zh_critical'] in critical and p['zh_critical'] in evidence and
          p['critical_sha256']==digest(p['zh_critical'].encode('utf-8')) for p in windows))
    duplicate=read_json(ROOT/P/'duplicate-coverage.json')
    check('13 duplicate records and10 retained destinations intact',
          len(duplicate['changes'])==13 and len(duplicate['retained_or_outside'])==10 and
          ref(ROOT/P/'duplicate-coverage.json')==delta['unchanged']['duplicate_coverage'])
    check('13 original duplicate targets still match locked old literals', all(
          ref(ROOT/x['path'])['sha256']==x['file_sha256'] and
          (ROOT/x['path']).read_text(encoding='utf-8').splitlines()[x['line_1based']-1].count(x['old'])==x['occurrences_in_line']
          for x in duplicate['changes']))
    check('No replacement full uses or duplicate package produced', all(not (JOB/n).exists() for n in ('uses.jsonl','uses.md','duplicate-coverage.json')))
    subject=read_json(JOB/'production-subject.json')
    check('Actual subject payload hashes and producer binding',
          all(ref(ROOT/f['path'])==f for f in subject['payloads']) and
          (JOB/'producer.md').read_text(encoding='utf-8').count('subject_sha256: '+ref(JOB/'production-subject.json')['sha256'])==1)
    check('No new root,品数 or generic cultivator in new UI003',
          REPLACEMENTS['UI-003'][1]=='a mere High Immortal-class qi adept' and
          'grade' not in REPLACEMENTS['UI-003'][1] and 'cultivator' not in REPLACEMENTS['UI-003'][1])
    return {'producer_task_id':TASK,'stage':'M3','accepted':False,
            'result':'pass' if all(x['passed'] for x in checks) else 'fail', 'checks':checks,
            'scope':'Read-only literal/hash/anchor and in-memory delta QA. No installation; no semantic acceptance; no PROJECT validation.',
            'source_paragraphs_actually_read':44,'changed_use_ids':['UI-003','UI-020'],
            'unchanged_use_count':31,'exact_delta_count':5,'new_external_access':False}


def freeze():
    assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
    qa=verify()
    assert qa['result']=='pass', json.dumps(qa,ensure_ascii=False)
    write('qa.json',qa)
    subject=ref(JOB/'production-subject.json')['sha256']
    write('handoff.md', f'''# 局部返修P交接

P：`{TASK}`；真实身份仅取本job首条thread.started。2026-10-07，M3，completed P、非accepted。

UI-003选择 **a mere High Immortal-class qi adept**；UI-020选择 **Do you wish to go there now, High Immortal?**。实际理由见producer.md。唯一差分exact-delta.json共5处：R1在直接P的uses.jsonl、uses.md、producer.md，N1在前两份；无虚构producer的N1旧值。其余31处、原13条DUP／10条保留去向不变。

直接旧P锁 `{P_LOCK}`，直接旧C锁 `{C_LOCK}`；局部A及全部实际依赖见input-locks.json。主体 `{subject}`。新稿仅覆盖两处实际字节，不重发33处整包；与旧P主体、解释及DUP一起消费时须保原署属和限制，不能回写旧锁。

source-evidence.md列44个连续中文段和直接旧源记录／URL／原访问日期／接触层级。无新外访。有限QA通过，现行B571／D82B／F0CA保原绑定；F0CA只核快照声明，未跑PROJECT。

下一步必须由另一真实任务独立双语C审本次实际新字节，再由与本轮P/C互异且适格的A明确裁定；根若产生或反审本次结论须另交A。主任务唯一正式安装／收据写入。本P不签新C/A、不接受其余整包，也不预签未来采用。

本job产物只在当前目录；根、源、他人稿、冻结稿和宿主维护文件未改。handoff-locks.json最后写出后冻结即停。复核命令 `python packet.py verify` 只读；prepare/freeze拒绝改写已冻结产物。此脚本只打包局部差分和源窗，不绕过正式novel_pipeline验证。
''')
    outputs=[ref(JOB/n) for n in ('producer.md','exact-delta.json','source-evidence.md','input-locks.json',
                                  'production-subject.json','qa.json','packet.py','handoff.md')]
    lock={'producer_task_id':TASK,'identity_source':'own stdout.jsonl first thread.started.thread_id',
          'role':'producer','stage':'M3','status':'completed','frozen':True,'accepted':False,
          'scope':['UI-003','UI-020'],'subject_sha256':subject,
          'input_manifest':ref(JOB/'input-locks.json'),'direct_P_handoff':ref(ROOT/P/'handoff-locks.json'),
          'direct_C_handoff':ref(ROOT/C/'handoff-locks.json'),'direct_A':ref(ROOT/A),
          'outputs':outputs,'next':'Distinct real independent bilingual C, then eligible distinct A; main alone installs.',
          'freeze_rule':'No changes after this lock. No self-hash. Host-maintained files excluded.'}
    # Everything above has been checked; this is the last write of the task.
    write('handoff-locks.json',lock)
    print(json.dumps({'frozen':True,'task_id':TASK,'accepted':False,'checks_passed':len(qa['checks']),
                      'handoff_sha256':ref(JOB/'handoff-locks.json')['sha256'],'subject_sha256':subject}))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=('prepare','verify','freeze'))
    action=parser.parse_args().action
    if action=='prepare':
        prepare()
    elif action=='freeze':
        freeze()
    else:
        report=verify()
        print(json.dumps(report,ensure_ascii=False,indent=2))
        raise SystemExit(0 if report['result']=='pass' else 1)
