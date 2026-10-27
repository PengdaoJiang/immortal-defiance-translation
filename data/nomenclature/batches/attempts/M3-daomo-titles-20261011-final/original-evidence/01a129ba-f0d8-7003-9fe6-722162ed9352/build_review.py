"""Package the C's explicit literary opinions; never edits P or source artifacts."""
import collections
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-artifact-counter-daomo-titles-20261011-dy/job-02'
TASK = '01a129ba-f0d8-7003-9fe6-722162ed9352'
PRODUCER = '01a129ab-2e6b-7341-8a82-d662ff7a9061'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def get(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def canon(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')

def write(name, value):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen C; no overwrites'
    assert '/' not in name and '\\' not in name
    assert name not in {'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
    (JOB / name).write_text(value, encoding='utf-8', newline='\n')

def dump(name, value):
    write(name, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

COMBO_NOTES = [
    '支持词条主形；leader对应实际宗主个人，Daomo School为既裁母根。正文冠词依该处句法。',
    '支持完整定指；of School的领属清楚，未把组织名错误拼成Dao-Demon School。',
    '承继原组织P/C/A的head叙述形；不是另设一位head或现代学校headmaster。',
    '承继短叙述形；须同场所属清楚，不能将他宗宗主用此短形绑入1370。',
    '支持两次呼语；通用Sect Leader与专名School能共存，零冠词不因主选有the而改变。',
    '支持作为个人领属构式；双属格较重但关系明确，P已容外围重组，不强迫每句套用。',
    '承继head路线的属格规则能力；不是声称旧P有逐字独立字段。意志或元神属个人。',
    '承继原确切构式；1883凝聚意志、1884被祭祀去除的主体始终是宗主个人。',
    '承继原确切构式；1848P34明确血脉嫡后，另有长老职务，不将任职本身译成血缘。',
    '支持有效Heavenly头及祖衔的组合；不以AY旧Celestial行作当前起点。',
    '支持完整定指的单人双衔；of只限定所属，天尊不修饰全宗。',
    '支持等价所有格次序；在长全称实际需要时用，源短称不可反向扩为此形。',
    '支持个人领属；长双属格可理解，P已允外围of重组；不把属主并到学校。',
    '支持无rank的祖衔；1900P21与1905P50的天尊在谓语，不吞入称名；1911候选亦同。',
    '支持仅本对象机构回指的school替换；不授权全书sect→school。',
    '承继裸祖衔；the是定指正文形，呼语1906P33及不定引入另按P实际记录。',
    '承继组织链的叙述patriarch；不凭此限定全体老祖性别、创宗地位或人人血亲。',
    '承继省机构的双衔；保修为与祖衔，不扩大到同场所有天尊或另造人数。',
]
FIELD_NOTES = [
    '支持完整新行。机构根接已裁1341，head/leader按叙述/宣号用途并存，Sect Leader礼呼保留。1911依独立已裁窄修及未安装条件，不由旧宗主表层复活1370。',
    '支持完整新行。以BX Heavenly有效行接根；Ancestor非全体血祖，长称/短称/老者及四未决分别保留。候选1911只加短祖衔，不添天尊。',
    '支持与有效整行同义的主选镜像。仅/12/new_main接根；历史old_main不修改，不以镜像省略完整规则。',
]

# These contextual opinions were written by C after displaying all 260 records
# against full Chinese paragraphs. The program does not infer identity or taste.
CONTEXT = {
    1848: '旁白已明宗主嫡系后人与长老任职两层；这是到场前的远称，不能把1880视为最早提及。',
    1850: '张姓老者担忧道魔宗宗主得知刘之源死讯后的怒火；禁魔宗赵长老另人，闭关与知情条件保留。',
    1853: '道魔宗张姓长老许诺恳请宗主批准天坑修行；尚未获准，不能把悬赏写成既得资格。',
    1880: '宗主于P58后单人到来；两次宗主礼呼分别保，前文全灭只限边界当时人群。',
    1881: '同一中年宗主跨界、搬山、擒人；所属已明后的短称和个人本宗不变为机构群体。',
    1882: '宗主亲赴蝎庙并与祭祀交易、施术；承诺/手段/欲取利益均按说者，不把个人变全宗主语。',
    1883: '雷霆真身所含意志来自宗主个人，曾受其控制；称名领属不扩大为永久宗产。',
    1884: '祭祀去除宗主意志并试探，王林隐忍；忘记或故意的原不确定性保留。',
    1885: '王林据祭祀让宗主客气而判断危机；保王林认识，不补新职位或在场动作。',
    1889: '王林召出此前宗主凝成而已融入自己意志的真身；回叙因果不造宗主当前所有权。',
    1892: '一百多年前蝎庙回叙，仍指同一宗主；时间和两雷帝珠属于外围叙述。',
    1893: '百年闭关宗主回指明确；幸存门人数量与闭关时期照原文，不由名称改写。',
    1900: '同段体系宗主金尊、四位大尊与离宗天尊老祖分立；龟甲信息来源、引入数量及似欲冲级保留。',
    1901: '护宗者自报、群体惊呼与旧战回忆；天尊老祖尚未在场，宗主擒人是百年前事件。',
    1902: '地域金尊集合与道魔宗具体宗主分别表达，广义老祖不强制等于1386的天尊祖衔。',
    1903: '宗主闭关畏战并盼老祖回援；念及老祖与同场宗主不合人，预期不变已到。',
    1904: '本案海龙归属叙述中的全称和两省称同一老祖；别处青牛/归一头另作排除。',
    1905: '宗主求援、误判圣旨与海龙误认王林分声源；老祖为原主人而非已来，尊衔不改变战力事实。',
    1906: '宗主受击、肉身崩、元神被吞及临终宣旨依时序；老祖呼救不证在场，诏书条件不被截走。',
    1907: '宗主神智被抹、使者咒骂和王林待老祖均依原顺序；死亡回称不造复活。',
    1908: '王林等待天尊老祖，同时炼化另一人的宗主元神；人/职/层次分立。',
    1909: '宗主被搜魂仅得片段与后来老祖实际到场分开；三拳条件是老祖当场允诺。',
    1910: '老祖交手的九/十八/二十七神通和王林借铠战力依源；名字不代授王林固定修为。',
    1911: '受击喷血的老祖、护他的道袍神念及王林三方分立；源描述老者与祖衔不互相改字。',
    1912: '道一招揽、老祖取消旧仇/告知试炼与王林疑问保持各声源；不注销组织或所有在外弟子。',
    1913: '三年后回忆、比较和入法怀疑；老祖旧称不暗添当场交战，宗主元神为既往。',
    1914: '地门人物与道魔旧宗主分开；本案宗主仅作已知强度比较，不复活。',
    1917: '武封态度与当年老祖所说相比；回忆的称名不等老祖在场。',
    1921: '五十年前借铠与如今脱铠的能力比较保时间和条件；未称又实际击败在场老祖。',
    1923: '曾令老祖骇然的天牛术再现；过去比较关系，不改变人物去向或将称号当术名。',
}
EXCLUSIONS = {
    0: '附近宗门的三位相当于老祖身份者，非道魔两职。',
    5: '青牛老祖给出的三个任务，非道魔老祖。',
    7: '没有哪一宗的宗主是泛指制度判断，不能绑为1370特指。',
    8: '没有哪一宗的老祖同为泛指，不能提前把1386写成到场。',
    82: '完整青牛老祖内的祖头，属于大魂门。',
    83: '同段第二次青牛老祖回指，不能因重复漏处或并道魔。',
    84: '归一宗的宗主，源明只有大尊；非道魔宗主。',
    100: '三位金尊老祖集合包含道魔宗主；保三位与集合，不以1386替全组，也不否认1370在内。',
    102: '大魂门崛起者与其老祖的比较，非道魔指代。',
    112: '宗主谈与大魂门青牛老祖的约定，宾语是另一人。',
    114: '归一宗内包括其宗主的群体，非道魔。',
    115: '归一宗宗主对战争目的的认识，非道魔。',
    116: '继续指微笑的归一宗宗主，非道魔。',
    117: '明确青牛老祖的感叹，非道魔。',
    118: '青牛所说当年留下推衍的老祖，不能混作自己或道魔老祖。',
    119: '青牛老祖本人的叙述称谓，与同段被回忆的旧祖仍分开。',
    179: '赠龟甲的大魂门老祖，非等待中的道魔天尊老祖。',
    232: '呼告地门宗主，非道魔。',
    233: '并呼地门老祖，与宗主两职并列而均非本对象。',
    234: '地门老祖为金尊，非道魔天尊老祖。',
    235: '地门宗主未到金尊，非本案宗主。',
    236: '地门训斥弟子的宗主。',
    237: '从地门奔出的同一宗主。',
    238: '地门金尊老祖睁眼，明确他宗。',
    239: '地门金尊老祖感到威压，非道魔。',
    240: '同一地门金尊老祖瞬移。',
    241: '王林眼前地门金尊老祖，与旁边地门宗主分人。',
    242: '来临的地门宗主，不与同段地门老祖或道魔宗主合并。',
    243: '本段看见海龙者是地门金尊老祖；另一个道魔宗主比较span仍纳入。',
    245: '地门金尊老祖行礼，非道魔。',
    246: '地门内飞来的宗主。',
    247: '地门宗主站在自己宗门老祖旁，所属明确非道魔。',
    248: '地门金尊老祖郑天林，非道魔匿名老祖。',
    249: '郑天林松气的个别老祖。',
    250: '留在强宗成为老祖是一般角色类称，不能全部绑1386。',
    251: '地门宗主陪伴，没有说话资格，非本对象。',
    252: '与郑天林同去追王林的地门宗主。',
    253: '追来的地门宗主，第一处。',
    254: '同段第二处地门宗主，各处保留但均排除本案。',
}
OVERRIDES = {
    3: '道魔宗在外层、闭关修饰插入、宗主头在末尾；短形只能发一次，组织限定和不知/如何暴怒不能丢。',
    9: '第一处宗主惊呼；保Sect Leader零冠词，不补本名。',
    10: '第二处参见中的礼呼；与P59分两次，不吞掉参见动作。',
    17: '本宗作将不杀人的主语，I；保说者个人承诺。',
    18: '你对本宗有大用的对象为宗主本人，me；不是our school。',
    34: '宗主承诺亲自全力施术的第一人称，I；外围道魔大法/道魔变不改。',
    69: '宗主表示满意后自己要离去，I；若满意条件仍在外围。',
    88: '一个老祖首次引入，an Ancestor可保不定单数，下一段才在谓语说天尊。',
    89: '短祖衔后另有天尊修为谓语；不反向补完整双衔。',
    90: '这么一个惊人的为外围不定量及修饰；P记录是命名片段，the不可机械黏贴在一个之后，不产新整句。',
    96: '更有天尊老祖是红袍男子自报拥有一位，a保不定；不暗示老祖在场或所有祖都天尊。',
    120: 'span内含那位；that已在完整提案保留，后两短称为同一人，不增人数。',
    135: '原只道魔宗老祖，修为天尊另在谓语；海龙误认王林不是旁白给王林授大天尊。',
    146: '我位于span外，为宗主称自宗祖；不能把我丢掉或把后接天尊修为吞进本称。',
    159: '支持单人head解释及已裁族→主依赖；当前宗族原字、段hash保留，安装后另绑实际源。',
    163: '老祖呼救为Ancestor零冠词；被呼者没有到场，不能写成一次现身。',
    168: '老夫自报职衔用leader可行，老夫和死亡前等在外层；未泄露尚未念出的诏令。',
    170: '诏书呼衔用leader可行；绿魔洲、汝和若活/若死等保留，非命名表重译诏书。',
    178: '完整源形绿魔宗的天尊老祖有界未决；不裸替机构成分，不给另一人物/组织注册。',
    190: '天族原形保留；机构子span可继承Daomo School，但没有完整已解决英文，不冒校天尊。',
    198: '老者为年龄描述，elderly保其表层；同一人不等准许加Ancestor或Elder职。',
    202: '第二处天尊老者继续描述形，惊于天牛认可的认识属该说者。',
    210: '老者描述形可支持；外围大天族异常不在本span，未顺手修掉。',
    211: '神念挡在攻击与老者之间，老者仍同一受护个人，不新增长老职位。',
    214: '候选老祖有独立喷血/身后链；仅在既裁源patch实际安装及重绑定后消费，不把B571宗主当已改。',
    218: '回忆一战的天族源字继续有界未决；机构子span的既裁不等全称已解决。',
    223: '王林怀疑进入方法真假，完整称名不能替该信息作事实担保。',
    224: '另一回忆处天族原字未修，完整英文仍空，不从邻处天尊暗补。',
    244: '同段道魔宗主为海龙强度比较，郑天林为另一人；比较不使旧宗主复活。',
    259: '只题名中的职衔片段；源单元1880/显示章1889不重编号，叹号不被名称处分吞掉。',
}

def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen'
    first = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8').readline())
    assert first == {'type': 'thread.started', 'thread_id': TASK}
    delta = get(P / 'precise-delta.json')
    combinations = get(P / 'combinations.json')['combinations']
    uses = [json.loads(s) for s in (P / 'use-dispositions.jsonl').read_text('utf-8').splitlines()]
    windows = [json.loads(s) for s in (P / 'source-windows.jsonl').read_text('utf-8').splitlines()]
    header = {'counter_task_id': TASK, 'producer_task_id': PRODUCER, 'role': 'counter-reviewer', 'stage': 'M3',
              'status': 'completed', 'context_policy': 'isolated-context', 'formal_acceptance': False,
              'input_sha256': sha((P / 'producer.md').read_bytes()),
              'reviewed_subject_sha256': sha((P / 'precise-delta.json').read_bytes())}
    dump('field-review.json', dict(header, operations=[dict(index_zero_based=i, reviewed_operation=op,
         reviewed_record_sha256=sha(canon(op)), C_disposition='support-P-with-stated-limits', C_reason=FIELD_NOTES[i]) for i, op in enumerate(delta['operations'])]))
    dump('combination-review.json', dict(header, combinations=[dict(index_zero_based=i, reviewed_combination=c,
         reviewed_record_sha256=sha(canon(c)), C_disposition='support-P-with-stated-limits', C_reason=COMBO_NOTES[i]) for i,c in enumerate(combinations)]))
    reviews = []
    for i,u in enumerate(uses):
        unit = int(u['paragraph_id'][3:9])
        status = 'support-P-with-stated-limits'
        if i in EXCLUSIONS:
            status = 'support-exclusion'; note = EXCLUSIONS[i]
        else:
            note = CONTEXT[unit]
            if i in OVERRIDES: note += ' ' + OVERRIDES[i]
            if i in {178,190,218,224}: status = 'support-inherited-bounded-unresolved'
            if i in {159,214}: status = 'support-with-uninstalled-source-dependency'
        reviews.append({'counter_task_id': TASK, 'producer_record_index_zero_based': i,
                        'reviewed_record_sha256': sha(canon(u)), 'reviewed_producer_record': u,
                        'C_disposition': status, 'C_reason': note, 'C_replacement_english': None})
    write('use-review.jsonl', ''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in reviews))
    with (JOB / 'use-review.tsv').open('w', encoding='utf-8', newline='') as out:
        w = csv.writer(out, delimiter='\t', lineterminator='\n')
        w.writerow(['P_index_zero_based','paragraph_id','start','end','source_zh','P_item','P_english_fragment','C_disposition','C_reason','reviewed_record_sha256','counter_task_id'])
        for x in reviews:
            u=x['reviewed_producer_record'];a,b=u['span_codepoints_zero_based']
            w.writerow([x['producer_record_index_zero_based'],u['paragraph_id'],a,b,u['old_zh'],u['item_id'] or '',u['english_naming_fragment'] or '',x['C_disposition'],x['C_reason'],x['reviewed_record_sha256'],TASK])
    # Exact additionally displayed windows, including overlap; dedup only for the count.
    ranges = {1880:[(1,16)],1900:[(1,16)],1901:[(7,10),(26,30)],1905:[(25,41)],1909:[(27,46)]}
    extra = []
    for s in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        p=json.loads(s);n=int(p['source_unit_id'][3:]);i=p['ordinal']
        if n in ranges and any(a<=i<=b for a,b in ranges[n]): extra.append(p)
    write('supplemental-source-windows.jsonl', ''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in extra))
    all_read = {p['paragraph_id']:p for p in windows}
    for p in extra: all_read[p['paragraph_id']]=p
    pids={p['paragraph_id'] for p in windows}
    reg = [dict(paragraph_id=p['paragraph_id'],source_line=p['source_line'],paragraph_sha256=p['critical_sha256'],
                reading_basis='newly-read-by-C', evidence='P/source-windows.jsonl' if p['paragraph_id'] in pids else 'supplemental-source-windows.jsonl')
           for p in sorted(all_read.values(),key=lambda p:p['source_line'])]
    headings=get(P/'source-headings.json')
    dump('source-reading-register.json',dict(header,source_sha256=delta['formal_input_source_sha256'],
         paragraphs_sha256=delta['paragraphs_sha256'],P_window_count=len(windows),supplement_displayed_count=len(extra),
         supplement_new_distinct_count=len(all_read)-len(windows),distinct_paragraph_count=len(reg),paragraphs=reg,
         headings=[dict(source_unit_id=h['source_unit_id'],source_line=h['source_line_start'],source_zh=h['heading_critical'],heading_sha256=h['source_anchor_sha256'],
                        C_disposition='support-title-fragment-only' if h['source_unit_id']=='SU-001880' else 'exclude-organizational-event-heading-no-office-title') for h in headings]))
    dump('recall-review.json',dict(header,pattern=r'(?:道魔宗|绿魔宗).{0,35}(?:宗主|老祖|老者)|(?:宗主|老祖).{0,35}道魔宗',
        meaning='Finite cross-check of separated title/context words against P windows; not proof of absence of all implicit references.',
        extra_hits=[{'paragraph_id':pid,'C_disposition':disp,'C_reason':reason} for pid,disp,reason in [
            ('SU-001901-P0009','exclude-other-person','金袍老者为守宗之人，非仍闭关宗主或尚未到场天尊老祖。'),
            ('SU-001901-P0028','exclude-other-person','金袍老者惊呼，紧接P29红袍男子另提天尊老祖；不能合人。'),
            ('SU-001909-P0041','contextual-coreference-no-new-title','赤发老者已实际到场并问毁宗；普通外貌回指，P45才完整职衔。'),
            ('SU-001909-P0043','contextual-coreference-no-new-title','两次本尊为赤发老者的个人自称；本案未扩到通用本尊的译法，未漏新的机构复合衔。')]]))
    # Lock everything actually used, distinguish checks from literary readings in reading-scope.md.
    paths = {x['path'] for x in get(P/'input-locks.json')['locks']}
    paths.update(x['path'] for x in get(P/'handoff-locks.json')['outputs'])
    paths.add((P/'handoff-locks.json').relative_to(ROOT).as_posix())
    extras = ['docs/editorial/codex-governance.md','仙逆.txt','data/editorial/patches.json',
        'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/producer.md',
        'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01/handoff-locks.json',
        'build/cli-construction/m3-six-ready-counters-20261007-cc/job-05/counter-review.md',
        'build/cli-construction/m3-six-ready-counters-20261007-cc/job-05/handoff-locks.json',
        'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/sources.md',
        'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/source-review.md']
    paths.update(extras)
    locks=[]
    for rel in sorted(paths):
        b=(ROOT/rel).read_bytes();locks.append(dict(path=rel,sha256=sha(b),bytes=len(b)))
    dump('input-locks.json',dict(header,locks=locks,identity_source={'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),
        'selector':'first thread.started.thread_id','value':TASK,'first_event_sha256':sha(canon(first))},
        note='File locks do not claim full literary reading. See reading-scope.md. Growing host logs are not file-hash-locked. No receipt IDs allocated.'))
    print(json.dumps({'C_records':len(reviews),'fields':3,'combinations':18,'P_windows':437,'supplement_displayed':len(extra),
        'supplement_new':len(all_read)-437,'distinct_read_paragraphs':len(reg),'input_locks':len(locks),'C_dispositions':dict(collections.Counter(x['C_disposition'] for x in reviews))},ensure_ascii=False))

if __name__ == '__main__':
    main()
