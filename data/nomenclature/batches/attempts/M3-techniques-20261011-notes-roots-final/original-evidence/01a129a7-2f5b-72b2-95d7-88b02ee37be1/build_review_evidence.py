"""Build only this job's review indexes; no edits to any reviewed input."""
import csv
import hashlib
import json
import re
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-02'
TASK = '01a129a7-2f5b-72b2-95d7-88b02ee37be1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def js(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def out(name, value):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen review must not be overwritten'
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    with (JOB / 'stdout.jsonl').open('rb') as stream:
        event_bytes = stream.readline()
    event = json.loads(event_bytes)
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    upstream = js(P / 'input-locks.json')
    records = {x['path']: dict(x) for x in upstream['inputs'] + upstream['protected_interface_authorities']}
    for rec in records.values():
        rec['actual_read_scope'] = '本C机械复核P依赖锁；不继承原P的阅读量为本C实读。'
    full = ['AGENTS.md', 'data/governance/schema.md',
            'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/adjudication.md',
            'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md',
            'data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md',
            'data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/adjudication.md']
    for name in full:
        records[name]['actual_read_scope'] = '全文读取；相邻A只按本份声明范围继承。'
    scopes = {
        'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/producer.md': '15行完整旧新组合；35—43行完整。',
        'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/use-rules.md': '20—21行完整旧新组合；34—36、42—44、48、54行完整。',
        'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/n2-sources.md': '20行完整旧新及D045组合，来源事实与现行根分层。',
        'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/selections.tsv': 'P载荷嵌入的相关完整行及superseding_choice均读并核原字节；另读776、2954行。',
        'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/forms.tsv': 'P载荷的FORM-000332、451完整表层及去向；定向1224/1388查询无同行结果不当缺项结论。',
        'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01/producer.md': '335、369、389、419、437—439、463—465、531—540、623—625行；633完整组合；26清单中的旧案span按完整载荷读并核字节，非整稿重读。',
        'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01/n2-sources.md': '55行完整旧新组合及来源限度。',
        'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/counter-review.md': '69—77、95—103行完整。',
        'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/item-review.tsv': '1224、1388、2954、3218四条完整行。',
        'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-producer.md': '27—36、48—51行完整。',
        'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-use-decisions.md': '45—56行完整。',
        'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/C-DD-use-review.md': '1—43行完整。',
        'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/C-DD-external-review.md': '1—55行完整及E9第69、71、75行；只读锁定意见，无新外访。',
        'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/C-DD-item-review.md': '210、221、604三项完整意见。',
        'data/nomenclature/batches/attempts/M3-other-20261011-local-final/precise-delta.json': 'D044/045/051/052在P载荷完整原新转录中阅读，程序核对原差分确切值。',
        'data/nomenclature/batches/attempts/M3-counterwalker-20261011-local-final/cy-exact-deltas.json': 'D3、D4完整差分及整行核对预览。',
        'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/shared-root-spans.tsv': '26行在本P逐行精确转录中全读，程序逐行核原清单位置与span；不另称原文件全文展示。',
        'data/nomenclature/items.tsv': '1224/1388完整旧行由P无损转录显示并机械核原表；只新审notes。',
        'data/nomenclature/chinese-origins.tsv': '3495/5515完整旧记录由P无损转录显示并核原表；原日期/receipt/状态保留。',
        'build/zh-critical.txt': '仅全文hash核验；源文实读由同版本段表提供。',
        'build/manifests/paragraphs.jsonl': '实际完整展示段见reading-scope.json；全文机械检索不是全文文学阅读。',
    }
    for name, scope in scopes.items():
        records[name]['actual_read_scope'] = scope
    for name in ['producer.md', 'chinese-successor.json', 'english-span-successor.json', 'handoff-locks.json',
                 'input-locks.json', 'reading-scope.md', 'source-checks.json', 'subject-payload.json',
                 'limited-qa.json', 'verify_delivery.py']:
        path = P / name
        scope = '全文读取。'
        if name in ['source-checks.json', 'subject-payload.json', 'limited-qa.json']:
            scope = '结构、窗口/载荷及机器锁核对，不以元数据替文学阅读。'
        records[path.relative_to(ROOT).as_posix()] = {
            'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path.read_bytes()),
            'bytes': path.stat().st_size, 'actual_read_scope': scope}
    extra = ROOT / 'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/discovered-surfaces.tsv'
    records[extra.relative_to(ROOT).as_posix()] = {
        'path': extra.relative_to(ROOT).as_posix(), 'sha256': sha(extra.read_bytes()), 'bytes': extra.stat().st_size,
        'actual_read_scope': '1388决/脉两表层与1224十三个成员/复称完整行；已有A不重新接受母名。'}
    expected = {
        'handoff-locks.json': 'F7916FC46785E3AB33F806C50C77A0E7619F9D5FCA85EBDA45D3C386B06A37AE',
        'producer.md': '2B3125F865E368015AD6B0F8780E1C3FA516CB38ED4CDCDAFD5B6976A21F50C4',
        'chinese-successor.json': '501CD2879F54079ACE499367927D8DB44E122DBD0C656526D691EA9604A275BD',
        'english-span-successor.json': '54E1B4E62FC1A999ABE19124B48D772FD7F655C46F98F88EA73801071B82E57D',
    }
    for name, digest in expected.items():
        assert sha((P / name).read_bytes()) == digest, name
    out('input-locks.json', {
        'role': 'counter-reviewer', 'task_id': TASK, 'root': ROOT.as_posix(), 'access_date': '2026-10-11',
        'identity_evidence': {'path': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(),
                              'first_line_sha256': sha(event_bytes), 'event': event},
        'reviewed_producer_task_id': upstream['producer_task_id'],
        'reviewed_subject_sha256': sha((P / 'subject-payload.json').read_bytes()),
        'task_expected_P_locks': expected, 'inputs': list(records.values()),
        'workflow_entry': '仅使用用户摘入现行节，没有重读continuation页或历史。',
        'projection': {'sha256': upstream['source_projection'], 'mode': 'inherited-not-recomputed'},
        'external_access': '无；既有外源事实、URL、访问日期、实际层级沿锁定P/C/A。'})

    base = js(P / 'source-checks.json')['windows']
    additions = {815: [(73, 85)], 1701: [(25, 35)], 1767: [(38, 49)], 1768: [(34, 48)],
                 1790: [(28, 40)], 1859: [(10, 44)], 1864: [(48, 55)], 1904: [(33, 40)],
                 1907: [(1, 5)], 1908: [(52, 56)], 1909: [(21, 29)], 1911: [(1, 9)],
                 1913: [(5, 14)], 1920: [(24, 32)], 1921: [(8, 25)], 1924: [(1, 23), (49, 76)],
                 2024: [(1, 6), (35, 42)], 2046: [(1, 8)], 2051: [(57, 68)], 2054: [(1, 53)]}
    windows = {int(k): [tuple(x) for x in v] for k, v in base.items()}
    for key, values in additions.items():
        windows.setdefault(key, []).extend(values)
    window_ids = {f'SU-{u:06d}-P{n:04d}' for u, rs in windows.items() for a, b in rs for n in range(a, b + 1)}
    # The first expression's complete 75 matching paragraphs were displayed in the tool output.
    # The alias query for 速神脉 was separately displayed and read.
    pattern = r'九曲|三相|速神[诀决]|阴阳仙龙|损神之术|速神脉'
    corpus = {}
    hits = {}
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        row = json.loads(line)
        pid = row['paragraph_id']
        if pid in window_ids or re.search(pattern, row['zh_critical']):
            corpus[pid] = row
        if re.search(pattern, row['zh_critical']):
            hits[pid] = re.findall(pattern, row['zh_critical'])
    assert window_ids <= corpus.keys()
    # These are hand-authored literary dispositions keyed to the actual source groups.
    group_opinions = {
        515: ('U1', '支持', '正要自损求逃即被拘回；own指黑衣男子自身，非776伤敌；不写代价已付或逃成。'),
        815: ('U1-对照', '继承且核受事', '姚冰云损神印伤王林，专伤敌元神，与2954自损求逃分开。'),
        848: ('排除', '排本案', '九曲天刀为另一刀术，不纳1224声音成员。'),
        849: ('排除', '排本案', '九曲刀阵为另一术，不纳1224。'),
        1357: ('排除', '排本案', '六相预言内第三相的同字，不是九曲三相。'),
        1502: ('U2', '支持', '水道子本源力量黑白两股成双龙，攻击王林拳且即溃；不由两股计两类Origins。'),
        1517: ('排除', '排本案', '云落大司六相话语，不合1224。'),
        1528: ('L1', '支持', '连道非引其兄所说辨第一相；金天黑地一相，首见不提前给后出全貌。'),
        1701: ('L1', '继承且核声源', '梦中祖语的齐出等待与传承者许诺，不是此时完整异象已发生。'),
        1767: ('L1', '继承且核比拟', '五行金仙土仙凝拟天地，如同九曲三相；只比拟，不记真实施用1224。'),
        1768: ('L1', '继承且核早期说法', 'P40/41为马姓老者传闻银目金身，P44为玄罗第一曲银目；原句原声源保留，后段声序不倒改。'),
        1790: ('L1', '继承且核叙述层', '叙述典故称银目为一曲，不能改成第二相原句或一概降为人物误传；与后段分时保留。'),
        1858: ('L2/U1', '支持', '先得速神决，封修士元神成神脉循环加速施法；身体用途此时为王林推测，不是神识移动。'),
        1859: ('L2/U1', '继承且核施受', '取敌元神按自身胸口，空玄起步第一脉；九人及须更高修为为当场条件，非所有脉固定配方。'),
        1864: ('L2', '继承且核实用', '实运第一脉漩涡以加快施法；不提前判当场瞬移或后期全部身速。'),
        1887: ('排除', '排本案', '九曲数弯是发丝弯曲成经脉的描述，不是九曲三相称名。'),
        1904: ('L2/U1', '继承且核材料', '取元神供修速神决，仍一条神脉；未保住的两空劫元神不计已收材料。'),
        1907: ('L2/U1', '继承且核时序', '压制道魔宗宗主元神抹智后融入，仍待空闲炼成，不能即记新增脉完成。'),
        1908: ('L2/U1', '支持', 'P49魂脉原字，九个五次以下凝第二；P52七个五次以上加一空劫初期凝第三，P53/54身速及材料差别分开。'),
        1909: ('L2', '支持', '身体残影实践、六道自述各按原段；不校成后文五条，不把神脉叫第二元神。'),
        1910: ('L2', '支持', '瞬施九十八神通是王林此时说法，仍明说不能道融于身、法随身动。'),
        1911: ('L2', '继承且核条件', '六脉97残影与本体98及王林战力条件保；其它天尊二十七融体不凭残影任意倍增。'),
        1913: ('L2', '继承且核推测', '第六待开及九金尊条件保；高脉的莫非/难道/或许是王林推想，不新立整套公式。'),
        1920: ('L2', '继承且核声源', '魂铠不足半时辰，魂铠加速神下胜负为王林判断，非永久无敌规则。'),
        1921: ('L2', '继承且核时序', '过去九十八强合与现时九/真身三十六融体分开；定海子的施受及受限能力保，沿文化局部A。'),
        1924: ('L2/U1', '支持', '海子元神被定思绪双目仍动仅该场；王林不能瞬解，禁瞬移时运五脉出第98残影，连本体99。'),
        2006: ('L1', '支持', '非神通法术造成，九曲归古三相归仙；首相金天黑地，风/雷第一第二，传闻不变全知预告。'),
        2007: ('L1', '支持', '云笛/雨/天/地/体/脏依序；银目共有及第二相，局部5/6/8曲各保，第七此时只王林可闻。'),
        2010: ('L2', '支持', '借速神拟模仿古祖一指，五脉99残影及凝第六照本段，不倒校早期计数或说已学全。'),
        2023: ('L1', '支持', '魂血运转起九曲，末为血脉；银目、古祖影与九全未三全并存，不能提前婴啼。'),
        2024: ('L1', '继承且核用法', '九曲与古祖影、旁观惊问、借影感知分别保；奏起不新增独立可任意cast技能或第三相。'),
        2046: ('L1', '继承且核声源', '脑中祖语回响及许诺，不把齐出之日误译已全现。'),
        2051: ('L1', '继承且核用法', '始古皇城九曲之音伴古祖之赐；没有明示三相，不能由九曲补齐三相。'),
        2054: ('L2', '继承且核表层', '速神脉实际运转加快身体，沿speed channels限定，非新独立法门或普通神识。'),
        2056: ('L1', '支持', '古脉苍穹曲为第一风曲复称；九全仍缺第三，相融后吼余音如婴啼才齐；不是新生婴儿。'),
        2057: ('L1', '支持', '九曲与三相各有层次；似曲非曲不增第十曲，传说、现场齐出及后续领悟分别保。'),
    }
    # Nonliteral member, mechanism and immediate-condition uses explicitly examined above.
    member_specs = {
        815: [78, 79, 80], 1502: [32, 36], 1768: [34, 35],
        1858: [41, 42, 45], 1859: [31, 35, 37, 38, 40, 42],
        1908: [50, 51, 52, 53], 1909: [6, 7, 9, 12, 14, 15, 16],
        1910: [17, 48, 49], 1911: [5, 7, 8, 9], 1913: [9, 10],
        1921: [17, 18, 19, 20, 22, 23, 24], 1924: [12, 13, 14, 16, 17, 18, 19, 28, 42, 43, 45, 46, 55],
        2006: [22, 39, 40, 53, 54],
        2007: [2, 3, 4, 5, 6, 7, 8, 9, 13, 14, 15, 16, 20, 21, 22, 24, 25, 26, 35, 36, 37, 41, 42, 43, 44, 45, 46, 51, 52, 53, 54, 55, 56, 57],
        2023: [46, 47, 48, 52, 53], 2056: [39, 44, 45, 46, 51, 52, 53, 55, 58, 59, 60, 62, 63, 64],
        2057: [4, 10, 11]}
    use_ids = set(hits)
    use_ids.update(f'SU-{u:06d}-P{n:04d}' for u, nums in member_specs.items() for n in nums)
    assert use_ids <= corpus.keys()
    with (JOB / 'actual-use-review.tsv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        writer.writerow(['paragraph_id', 'sha256', 'scope', 'navigation_kind', 'c_disposition', 'c_reason'])
        for pid in sorted(use_ids):
            scope, disposition, reason = group_opinions[int(pid[3:9])]
            writer.writerow([pid, sha(corpus[pid]['zh_critical'].encode('utf-8')), scope,
                             '完整段窄式命中' if pid in hits else '成员/机制/条件直接锚', disposition, reason])
    out('reading-scope.json', {
        'task_id': TASK, 'date': '2026-10-11',
        'paragraph_manifest': 'build/manifests/paragraphs.jsonl',
        'manifest_sha256': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
        'producer_321_windows_all_newly_read': base,
        'additional_complete_windows': additions,
        'literal_queries': ['九曲|三相|速神[诀决]|阴阳仙龙|损神之术', '速神脉'],
        'literal_matching_paragraphs': len(hits),
        'literal_exclusions': [pid for pid in sorted(hits) if group_opinions[int(pid[3:9])][0] == '排除'],
        'complete_paragraphs_read': len(corpus), 'complete_window_paragraphs': len(window_ids),
        'use_review_rows': len(use_ids),
        'paragraphs': [{'paragraph_id': pid, 'sha256': sha(row['zh_critical'].encode('utf-8')),
                        'read_basis': '连续源窗' if pid in window_ids else '窄式完整段显示'}
                       for pid, row in sorted(corpus.items())],
        'limits': ['显示到段尾才计实读；最初输出截断的L2已单独完整补读。',
                   '窄式命中不自动计真实术名，表中8个同字排除不代表全书排除重审。',
                   '成员/机制/条件锚含一段多称和非称名条件，不冒充独立对象数。',
                   '原445/206的完整覆盖与未改文学责任继承有效P/C/A；本C未全书重读。']})
    print(json.dumps({'inputs': len(records), 'complete_paragraphs_read': len(corpus),
                      'window_paragraphs': len(window_ids), 'literal_paragraphs': len(hits),
                      'usage_rows': len(use_ids)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
