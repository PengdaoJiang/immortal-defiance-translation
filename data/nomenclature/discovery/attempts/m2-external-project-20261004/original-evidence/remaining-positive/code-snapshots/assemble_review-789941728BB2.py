from pathlib import Path
from collections import Counter
import csv, hashlib, json, re

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p): return p.read_text(encoding='utf-8-sig')
def link(rel): return f'[{rel}]({(ROOT/rel).as_posix()})'
P='build/cli-construction/resume-m2-items-first-screening-20261003-a/job-01/screening.md'
S=read(ROOT/P)
rows=[]
for line in S.splitlines():
    if re.match(r'^\| NOM-\d{6} \|',line):
        cells=[x.strip() for x in line.strip('|').split('|')]
        if re.match(r'R(0[5-9]|1[0-9]|20) /',cells[3]): rows.append(cells)
decisions={}
for line in read(JOB/'review-rows.txt').splitlines():
    n,action,sources,reason=line.split('|',3)
    key='NOM-'+n
    assert key not in decisions
    decisions[key]=(action,sources,reason)
assert len(rows)==len(decisions)==180
assert {r[0] for r in rows}==set(decisions)
projection=json.loads(read(ROOT/'data/nomenclature/discovery/r1-20261004-items-0001-1100-external-screening.dispositions.json'))
assert set(decisions) <= set(projection['dispositions']['reuse'])
assert Counter(x[0] for x in decisions.values())=={'保留':164,'撤挂':14,'转挂':2}
codes={f'ZHOR-{int(x):06}' for v in decisions.values() for x in re.findall(r'Z(\d+)',v[1])}
source_rows={}
for line in S.splitlines():
    if not re.match(r'^\| NOM-\d{6} /',line): continue
    cells=[x.strip() for x in line.strip('|').split('|')]
    m=re.search(r'ZHOR-\d{6}',cells[1])
    if m and m[0] in codes:
        assert m[0] not in source_rows
        source_rows[m[0]]=cells
assert set(source_rows)==codes
owners={x[0].split(' /')[0] for x in source_rows.values()}
origins={}
with (ROOT/'build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv').open(encoding='utf-8-sig') as f:
    origin_rows=list(csv.DictReader(f,delimiter='\t'))
for row in origin_rows:
    if any(v in codes for v in row.values()):
        for v in row.values():
            if v in codes: origins[v]=row
assert codes <= set(origins)

expected={
'data/nomenclature/discovery/r1-20261004-items-0001-1100-external-screening.successor.md':'55B3D2D23CB60D4058D497D4CDBBFE34E858BABA379369325A8B2837DD019453',
P:'783296CCDA029FCF962363E501BA78A29713B08E3052F692D9E856460CFFB120',
'data/nomenclature/discovery/r1-20261004-items-0001-1100-external-screening.dispositions.json':'222BE9C4A7CB54628B3D37783822B7785591C022C828B241505F658E41EA8E9E',
'build/zh-critical.txt':'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00',
'build/manifests/paragraphs.jsonl':'86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB',
'build/staging/m2-repair-20260828-candidate/nomenclature/items.tsv':'A47C164CD62E64C4E46A5F843E80A66B28F9D628A7A68D76B303B8EA21DB7048',
'build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv':'A90018740A2E475041C18C6D2AC60E1844398900F3E587443DF4CF5829EA9000',
'data/nomenclature/discovery/r1-20261004-middle-r02-r04.adjudication.md':'422C8676C8FCCB70712CE30D72AD2B0B1EF24F890097F1BEC1D3D56EBF129541',
'data/nomenclature/discovery/r1-20261004-middle-r02-r04.counter-review.md':'49F8A441E637EB7DCEE177DCE8A9F9913F41A565F57DFB85B3BDFAFF46AA5DE7',
'data/nomenclature/discovery/r1-20261004-tp-new-three.adjudication.md':'85029D0E86F3030BAFB77F0B64B1F478122CBB49E1DC0E4C30B872E9742DB947',
'data/nomenclature/discovery/r1-20261004-tp-new-three.counter-review.md':'77CA7AB19396FAB51169D5E5E149ED0C7FB9D2946322AA9BC8F94FD3528345F4',
'data/nomenclature/discovery/r1-20261004-tp-001-213-external-screening.counter-review.md':'33B891D29011096E474E802A78E3211CAC81A799DA98EB983CDE48DD59621E1F',
'data/nomenclature/discovery/r1-20261003-hell-beast-two.producer.md':'4A3BDEC47015DCD82438974ACA7CAC23B6ABA5458C9301D2C6DC2CD2DE566B7D',
'data/nomenclature/discovery/r1-20261003-hell-beast-two.counter-review.md':'37503D1579365C9FFCE5D92A2B963F58468B5EEAE5D4FFBDF14F1629A9A24C36',
'data/nomenclature/discovery/r1-20261003-hell-beast-two.adjudication.md':'E7BC2E34A276241AF9DEA23F3C57303F9AFD41EE61E4B27A9A14659D8702D838',
'data/nomenclature/discovery/r1-20261003-realm-culture-five.producer.md':'6FA43A844B108C8F191A465EA14F62D5090B190348F3A3696774DE34A8006FA2',
'data/nomenclature/discovery/r1-20261003-realm-culture-five.counter-review.md':'CB897B8C5F03D2A12D02DD1556E19B80FE1D15067EC29529BDD369C0441EBF37',
'data/nomenclature/discovery/r1-20261003-realm-culture-five.adjudication.md':'63F27E6BACFD4DDB349919FF61F87BA0A99B861360706288DA42D1CFCF353A03',
'data/nomenclature/discovery/r1-20260919-dawn-return-five-rework.producer.md':'3F05E1D1413A353AB240E8BAF79B42B489DE274B57EDAAB931301116C409E15B',
'data/nomenclature/discovery/r1-20260919-dawn-return-five-rework.counter-review.md':'FF5AB1A600C2508D295DE1ABA5C95D0AAA06269C247CB62B3346134246C80E5E',
'data/nomenclature/discovery/r1-20260919-dawn-return-five-rework.adjudication.md':'64167D2B40E75DE434706C9B53D51E3F4262CD81706B947E7E2CFDDF4EB3127A',
'data/nomenclature/discovery/r1-20261004-tp-external-screening.adjudication.md':'6EB57910D4573507DF1331C8DD8BA7911BFA034919BE424C00FCA8993C0E57DF',
'data/nomenclature/discovery/r1-20261003-tp-214-427-external-screening.producer.md':'28911A4FF5334D3FAAD45E8D745E655E22AC3D9AF74A09C53CEF5F2F3B7A1CB2',
'data/nomenclature/discovery/r1-20261004-tp-214-427-external-screening.counter-review.md':'45EE6381A32B9BBB6855D8FE7E8C95587F3D65D82E1F0FCC71B42167BB044A1D',
}
for path,lock in expected.items(): assert sha(ROOT/path)==lock,(path,sha(ROOT/path),lock)
windows={}
for line in read(JOB/'read-windows.jsonl').splitlines():
    x=json.loads(line)
    if x['paragraph_id'] in windows: assert windows[x['paragraph_id']]==x
    windows[x['paragraph_id']]=x
assert all(hashlib.sha256(x['zh_critical'].encode()).hexdigest().upper()==x['critical_sha256'].upper() for x in windows.values())
matched=set()
with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
    for line in f:
        x=json.loads(line)
        if x['paragraph_id'] in windows:
            assert x==windows[x['paragraph_id']]
            matched.add(x['paragraph_id'])
assert matched==set(windows)

hist=[]
for line in S.splitlines():
    if not line.startswith('| data/nomenclature/batches/'):continue
    cells=[x.strip() for x in line.strip('|').split('|')]
    rel=cells[0].split('<br>')[0]
    p=ROOT/rel;c=ROOT/rel.replace('.producer.json','.counter-review.json');a=ROOT/rel.replace('.producer.json','.adjudication.json')
    pd=json.loads(read(p)); relevant={r['item_id'] for r in pd['item_records']}&owners
    if not relevant:continue
    cd=json.loads(read(c));ad=json.loads(read(a)) if a.exists() else {}
    assert sha(p)==cells[1] and sha(c)==cells[2]
    assert cd['producer_output_sha256'].upper()==sha(p)
    if a.exists():assert sha(a)==cells[3].split('；')[0]
    hist.append((rel,sorted(relevant),sha(p),sha(c),sha(a) if a.exists() else '缺文件',ad.get('review_output_sha256','').upper()==sha(c)))
assert all(not h[-1] for h in hist)

out=[]
def add(s=''): out.append(s+'\n')
add('''# 前段 R05—R20：180 项正向共享挂接独立反审

2026-10-04；M2 中文外源关联；Astra/xhigh。**反审完成，建议限改采用：164 项保留受限关联，14 项撤挂，2 项转挂。待主任务第三裁与受控正式挂接，不是 accepted。**

有效生产者为有限继任任务 `01a102c7-cca7-7d82-a8e1-8585b3d48f5b`。原任务 `01a10260-1247-7a30-9cc4-fac65a1a2392` 的失败／超时状态不改；原完整稿由继任稿按其明确范围消费。本次 C 的真实身份仅由宿主本次 `thread.started` 绑定，本文不猜 UUID，不使用 owner、环境 ID 或继承身份代签。当前产物只构成独立 C 交稿。

已读根 AGENTS，现行入口采用宿主给定摘文。核实原稿逐项索引与 JSON 的任务边界；本次只判断 R05—R20 全部 180 个正向成员的来源支持、本书适用、译前价值及限制。没有复核首 208 项、负向池、退出池或全 PROJECT；本批外源依赖在范围外的旧 owner 只作为证据读取，不计新增受审成员。

## 结论与可落实差分

“保留”含本稿缩限后的原组关联；“转挂”仍保有正向关联，但替换原组去向。故 180 项中 166 项保有本次提出的有界外源联系，14 项撤销这一次不适合的共享挂接。这个分母只描述本次短任务，不是 M2 进度或全部条目状态。“撤挂”不删除条目、不取消 TP／书内解释，也不宣称该项绝无其他上游来源。

1. **撤 14 项。** R05：469 坤晶岩、522 坤木石、755 玄阴鼎；R06：611 第二道封印、761 封纹、776 损神印、807 玄空兵界；R08：483 天意弄人；R09：413 古神祭宝；R15：317 玄星鼎、390 雨鼎、663 雷鼎、784 古神大鼎；R19：426 仙麒兽。理由不是“虚构免查”，而是所挂辞书／类书的具体义项不能解释这些当地用途，或只靠单字、邻义、相邻施术场景推关系。逐项理由见后表，不新增全量追源欠账。
2. **转 2 项。** NOM-000679 福泽玉简：撤 R08 未有确切支持的福泽／造化泛挂，转 R15 的玉简材料与文书背景 `ZHOR-006144`；祖传法术及祥和感仍为内证。NOM-001061 生死本源：撤 R07 轮回／因果泛挂，转 R18 根源义 `ZHOR-002697`；第一道生死虚本源的具体机制不借佛教业报证明。它们仍只在原组表出现一次，合并时改路由，不复制条目。
3. **明确修正 287 的真仿关系。** 可直接消费的句子为：“毒王鼎是孟驼子把药王鼎的仿制品炼成的毒宝；传说真药王鼎长年积草木精华，不能把这一仿制品写成真鼎。以毒攻毒、独解毒源的判断保留原说明者声源。”只用外丹鼎器作药／鼎炼化意象对照，不据此宣告真仿两鼎确实按传统丹房工序使用。
4. **替换宽泛来源接口。** 325 浩然宗补直接“浩然”词目，缩为广阔盛大构件，不确认为孟子养气或儒学宗派；526 菩提补“菩提树”直接命名说明，仍只用树名的觉悟联系；759 幽冥兽、842 幽冥引路用直接“幽冥”双义词目替代鬼域／黄泉邻义通挂；536 魔气改用已裁 RC-S12“魔”多义背景，避免以“魔道”宗教道路定义全部能量。这些是 C 对 P 已提出联系的核证、来源替换和缩限，不能写成旧 P 已访问这些新页或另有旧三任务接受。
5. **携带已闭合的新限界。** 875 沿 W02＋DR5；428、1075 沿 W03；本源与五行的使用沿 MID-A 的有限适用原则。W03 的辞书外证只列大自然化育、福气幸运两义，机缘运数属于当地解释，不虚构词典第三义或全书统一读音。875 的诗句关系不加乡愁、不保证作者直接取源；初创时机及耗力与后续变化分期。
6. **去掉旧模板的过强读法。** 589 保留借鼓可达的表现与自身真正做到之别，不沿旧 C 的“纯威势、不是术名”抹去当地命名；971 受事是绉海，不能沿旧 C 的孙泰误例；1062 为属性本源类概念，多人实例与阶段分开，不能定义成永久独占同一元神雷霆；381 已有十两黄金锚，旧“无充分单位锚”模板不再消费。`ZHOR-002697` 只取辞书并列义项，不沿其“清楚语义发展链”推断历史先后；`ZHOR-006815` 不携带未在本次核准的详细五衰症状次序。
7. **保留作品与成语张力。** 581 的外证确为稀落微暗，当地与不夜之城并置；保留两层，不校字、不强断全城灯灭或辉煌。439—441 只作《论语》句式对照，不保证作者唯一直接出处。965 只留旧 CTP 文字记录中的格言／集字联联系，不升级原刻、作者、最早年代或《兰亭》原句。

## 源版本、实读范围和责任分层

本稿全读 16 组论证、180 成员当地最小义、所用来源记录及相应旧 P/C 论证；有用的已审判断直接继承，新成员应用逐一判断。当前短窗只用于影响挂接的具体问题：真／仿药鼎、祭炼与献祭、鼎用途、禁阵身份、坤／麒构件、树名和幽冥等，不开展章节发现或完整物史。旧候选 notes 的文学含义按继任稿与本稿差分消费，不把本次文学判断代替结构化身份合并审理。
''')
add(f'本次保存并核对当前定本 **{len(windows)} 个不重复段落、{len({x["source_unit_id"] for x in windows.values()})} 个源单元的必要短窗**。所有保存段落与当前 paragraphs 清单逐字段相同，段文 SHA256 复算相同；不冒称逐项重新读全书。完整所读段文在本 job 的 `read-windows.jsonl`，锁 `{sha(JOB/"read-windows.jsonl")}`。逐项判断人工稿 `review-rows.txt` 锁 `{sha(JOB/"review-rows.txt")}`；后表由此机械排版，脚本不决定文学意义。')
units={}
for pid in sorted(windows):
    x=windows[pid];units.setdefault(x['source_unit_id'],[]).append(x['ordinal'])
def ranges(ns):
    seq=sorted(set(ns));chunks=[];a=b=seq[0]
    for n in seq[1:]:
        if n==b+1:b=n
        else:chunks.append(f'{a}—{b}' if a!=b else str(a));a=b=n
    chunks.append(f'{a}—{b}' if a!=b else str(a));return '、'.join(chunks)
add('\n实读短窗（P 为各单元段序）：'+ '；'.join(f'{u} P{ranges(ns)}' for u,ns in units.items())+'。\n')
add('''**三层责任不混写。** 2026-08-28 旧 N1 P/C 中的有用外证和局部判断可以继承；下附相关批次的 C→P 锁均吻合，但现存旧 A 并未闭合这些 C 字节锁，0048 更缺对应 A 文件。因此旧表中 accepted 字段、路径型旧 role 或散列核验均不被本稿冒作现行有效 P/C/A。本次由有效继任 P、此次独立 C、待主任务 A 对“当下 180 个应用”建立明确链，不修写旧锁，也不要求恢复旧负向／N0 全审。

另携带继任稿的追溯限制：原稿用过的 candidate `dossiers.tsv` 选择器没有当时锁，不能用今天文件的哈希倒填前任版本。本次直接依赖逐批已列、可复核的P/C/A文件及实际所用成员；不声称补齐该历史缺口。

已闭合的新材料按下列对象限域继承，未把其接受范围扩大成当前 180 项已审：

| 键 | 原责任链及本次继承的边界 |
| --- | --- |
| MID-A | 中段 P `01a10261-31d0-70c3-805f-77bd22f6572b` → C `01a102c7-f455-7971-8e89-73c0b0ffaf72` → A `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。本次读裁稿及相关反审范围，继承五行／本源的词族与非通挂界，不把中段 97 项裁定换作本批裁定。 |
| W02／W03 | 新三项 P `01a10286-aac7-7943-9a97-f51c2b2b4fe4`（其原文件虽名 counter-review，W01—03 是新增生产）→独立 C `01a102e1-3571-7d43-94ad-7829482f9f4a`→主任务 A。只继承王湾诗与造化义界，W01 不在本批应用。 |
| HB-S4／S5／S8 | hell-beast-two P `01a1017c-5d26-7e10-ac8f-0258e36a59e8`、C `01a10196-bdc1-7803-9058-ce61c956e268`；A 身份依其宿主 thread.started 绑定，本稿不臆填。分别继承阿修罗整体词、九幽和麒麟背景及裁稿限制。 |
| RC-S12 | realm-culture-five P `01a101b8-681a-7922-87a4-d658a9d2774e` → C `01a1023c-0569-7b00-957e-122b56a8e501` → A `01a1024e-cf81-7001-98ec-877d15d5e395`。仅取已裁“魔”多义，未接受同名现实能量。RC-S1 鬼域／黄泉邻义不足之处由本次直接幽冥词目替代。 |
| DR5 | dawn-return-five 已有返工 P/C/A，角色路径只保历史标识，不冒充当前 canonical task_id。只继承 875 残夜的初创时机／耗力与 881 石像普通石材、活人宗祖、后寄妖识分期；旧诗页未影核限制照存，诗文以 W02 补强。 |
| TP-R09 | 后半 TP P `01a1025c-a733-7d42-ad8b-a837e9ad9da3` → C `01a10280-d88d-7f41-ba04-b62e9a50873d`，整体分流 A `01a102ca-35cb-7e82-af80-d7f31fb58ae7`。沿 R09 对 B13n0079 卷3“天人临终五衰”母题的有限继承，不把小说五关配成经文五症或重审 427 TP。 |

HB／RC 旧链中出现的 AF047 研究快照仍按历史版本保留。本次只继承未因中文订正受影响的外源语义，小说应用以 D758 当前定本和继任稿为准；没有把旧快照换 hash 冒作全文迁移。本批不涉及把 TP 中战星野／炼魂旧字形恢复回当前文本。

## 来源资格与实际访问

下列当次网页核验日均为 **2026-10-04**。正文成功取得 18 页，另有 1 页导航；失败请求单列。其余来源继承锁定 P/C/A 已记核验，不写成今天重新全部打开。教育部辞书支持常用义、成语和它所列的书证，不能据辞书转引声称本人核对过所引古籍原本。中国哲学书电子化计划／维基文库的文本记录亦不自动构成版本学、年代或作者直接借用证明。

| 实际访问页 | 核到的支持与消费界 |
| --- | --- |
| [禁制](https://dict.revised.moe.edu.tw/dictView.jsp?ID=94902&la=0&powerMode=0)；[阵法](https://dict.revised.moe.edu.tw/dictView.jsp?ID=116813&la=0&powerMode=0) | 制止约束／布阵方法；可对照小说构件，不能推成所有封印、符纹或同施术者之术都属该文化接口。 |
| [乾坤](https://dict.revised.moe.edu.tw/dictView.jsp?ID=100995&la=0&powerMode=0)；[九宫](https://dict.revised.moe.edu.tw/dictView.jsp?ID=92061&la=0&powerMode=0) | 乾坤卦名及天地等分义；九宫的九方位、八卦加中央义。不能凭坤字给矿物定源，九宫不取元曲或棋盘义。 |
| [玉简](https://dict.revised.moe.edu.tw/dictView.jsp?ID=163973&la=0&powerMode=0) | 玉质文书及道士所持简板等；玉材、文书／手板背景可用，神识存储、防护、身份权限由小说承担。 |
| [五遁：教育百科所收李丰楙辞书条](https://pedia.cloud.edu.tw/Entry/Detail/?search=%E4%BA%94&title=%E4%BA%94%E9%81%81) | 2000-12《教育大辞书》条，分《淮南子》外物扰心与后世借五物遁形；《五杂俎》由该辞书转引，本次未直读原典。该可读入口替代旧记录个别损坏 URL，不回写旧锁。 |
| [天命](https://dict.revised.moe.edu.tw/dictView.jsp?ID=52846&la=0&powerMode=0)；[灯火阑珊](https://dict.revised.moe.edu.tw/dictView.jsp?ID=44626&la=0&powerMode=0) | 天命按命数／天赋／秩序等选当地义；不能代证天意弄人整式。灯火为稀落微暗，保与小说灯景的张力。 |
| [天尊](https://dict.revised.moe.edu.tw/dictView.jsp?ID=53342&la=0&powerMode=0)；[道果](https://dict.revised.moe.edu.tw/dictView.jsp?ID=43138&la=0&powerMode=0)；[菩提](https://dict.revised.moe.edu.tw/dictView.jsp?ID=26454&la=0&powerMode=0) | 尊号、修行方法及成就、觉悟义分别适用；不证明本书境阶、有形果物、树的超能力。 |
| [丹房鼎器](https://zh.daoinfo.org/wiki/%E4%B8%B9%E6%88%BF%E9%BC%8E%E5%99%A8) | 成功入口页版本号12298；宗教文化二级工具条，列外丹盛药加热器具及瓶罐釜盆等形制。其所引1999／1995辞书并非本次直读；不能把一切鼎都当外丹器具。 |
| **C-浩然**：[浩然简编](https://dict.concised.moe.edu.tw/dictView.jsp?ID=19497&la=0&powerMode=0) | 直接核到广阔盛大及其正气用例；给325的构件提供更窄支持，不取实际儒学宗派归属。 |
| **C-菩提树**：[教育部台湾台语常用词辞典菩提树](https://sutian.moe.edu.tw/zh-hant/su/8963/) | 只取汉文释义中树名与释迦牟尼悟道纪念的联系；不移植台语读音，不凭辞书认定小说树的植物种属。 |
| **C-幽冥**：[幽冥简编](https://dict.concised.moe.edu.tw/dictView.jsp?ID=41212&la=0&powerMode=0)；[幽冥重编](https://dict.revised.moe.edu.tw/dictView.jsp?ID=153531) | 实见昏暗不明／暗昧义与佛教阴间、地狱及饿鬼道义；供名称暗冥联想，不确定小说阴间地图。另访问[幽字简编](https://dict.concised.moe.edu.tw/dictView.jsp?ID=10893&la=0&powerMode=0)仅作进入词目导航，不列新增文化主张。 |
| [撒豆成兵](https://dict.revised.moe.edu.tw/dictView.jsp?ID=143918&la=0&powerMode=0)；[紫气东来](https://dict.revised.moe.edu.tw/dictView.jsp?ID=137512&la=0&powerMode=0) | 前者整式神异法术，后者老子过关传说及祥瑞表达；辞书所引戏曲／旧小说不冒作本次逐本查证。 |

**继承而未重开：** MID-A 已核五行、本源及因果词书的分义；本稿只按其具体适用限界消费。HB-S4 为[阿修罗](https://dict.revised.moe.edu.tw/dictView.jsp?ID=146570&la=0&powerMode=0)，S5 为[九幽](https://dict.revised.moe.edu.tw/dictView.jsp?ID=92146&la=0&powerMode=0)，S8 为[《御定淵鑑𩔖函》卷429固定版](https://zh.wikisource.org/w/index.php?title=御定淵鑑𩔖函_(四庫全書本)/卷429&oldid=782089)〈麟一〉／〈麟五〉；沿2026-10-03已裁的公开文字转录资格，不声称汉晋原本对勘、影印或最早词例，S8正式source_id待主任务沿原合同注册，本稿不造ID。RC-S12 为[魔](https://dict.revised.moe.edu.tw/dictView.jsp?ID=1051&la=0&powerMode=0)，沿2026-10-03核验与裁定。

W02 的[次北固山下固定版1982016](https://zh.wikisource.org/w/index.php?title=次北固山下&oldid=1982016)和W03的[造化](https://dict.revised.moe.edu.tw/dictView.jsp?ID=138695&la=0&powerMode=0)沿2026-10-04新三项独立 C＋A。W02固定转录并非最早诗本或影像核验，另一《江南意》文本不与该诗全篇混同；小说引诗的“生”（SU-000974-P0038）与后用“升”（SU-001230-P0026）分记。本稿未重新打开诗页或重读这两段，继承确切裁链。DR5旧诗页未校对、未影核限制不因采用W02而回写抹除。

**当次失败界：** 丹房鼎器的旧 `index.php?title=丹房鼎器&variant=zh-hans` 入口超时，后来上述 `/wiki/` 成功。CBETA 的 `https://tripitaka.cbeta.org/B13n0079_003`、`https://cbetaonline.dila.edu.tw/zh/B13n0079_003`、`https://tripitaka.cbeta.org/mobile/index.php?index=B13n0079_003` 未取得正文；因此R14只继承旧来源及TP-R09已经独立审过的寿尽／五衰母题，不声称今天重新证成具体症状次序或亲核《俱舍论》。CTP `https://ctext.org/wiki.pl?chapter=411284&if=gb`（965）、`https://ctext.org/text.pl?if=gb&node=18627&show=parallel`（问鼎）、`https://ctext.org/zhuangzi/great-and-most-honoured-master/zh`（庄子）返回403，沿旧锁定转录及辞书支持的有限范围，不把拒访或搜索片段记成成功复核。没有访问《仙逆》英译或小说平台目录。

未在上述成功表中的旧 URL，其访问日仍是原P来源表的日期，通常2026-08-28；不得批量改为2026-10-04。时代、最早出处、典籍原版、作者实际阅读路径不在本稿证成范围。下表使用明确构件／整式、当地形象或意义联系；不存在“同字便通挂”这一接受规则。

## 180 成员逐一去向

表内原组和最小义来自锁定 P 索引，方便对照；原义若与本稿修订冲突，采用最后一栏的明确差分。来源列为本稿保留或撤销的具体关联，不把词族全部来源无差别附给每个对象。“撤”标志该关联不采用。所有编号均保留原稳定 ID，无新编号、合并或重开 N0。
''')
names={5:'阴阳五行、遁术与卦式',6:'禁制与阵法',7:'轮回因果、黄泉修罗与魔',8:'成语、诗句与伦理表达',9:'祭礼香火与石像',10:'单位与计时',11:'孺慕、濡慕与襦慕',12:'意境菩提、天尊道果',13:'残夜',14:'五衰',15:'玉简与丹具',16:'问鼎',17:'撒豆成兵',18:'本源',19:'麒麟',20:'九幽与幽冥'}
groupcounts={}
for g in range(5,21):
    group=[r for r in rows if int(r[3][1:3])==g]
    co=Counter(decisions[r[0]][0] for r in group);groupcounts[g]=co
    add(f'### R{g:02} {names[g]}：{len(group)} 项（保留{co["保留"]}／撤挂{co["撤挂"]}／转挂{co["转挂"]}）\n')
    add('| ID／称名 | 原索引锚及最小义 | 去向及证据 | 本次应用判断、译前价值与限制 |\n| --- | --- | --- | --- |')
    for r in group:
        a,s,reason=decisions[r[0]]
        expanded=re.sub(r'Z(\d+)',lambda m:f'ZHOR-{int(m[1]):06}',s)
        add(f'| {r[0]} {r[1]} | `{r[2]}`；{r[4]} | **{a}**；{expanded} | {reason} |')
    add()
add('''## 受审文件锁

所有路径相对仓库根；下面是本次实核字节锁。继承文件只读相关范围和已声明材料，不把列出哈希写成重审其全部对象。

| 文件 | SHA256 |
| --- | --- |''')
for rel,lock in expected.items():add(f'| {link(rel)} | `{lock}` |')
add('''
## 所用旧来源定位索引

以下只投影锁定原 P 的 owner、claim、URL／source_id、定位及原访问日，便于主任务直接挂接；是否采用以及采用到什么范围，以本稿逐项表为准。来源索引并不恢复旧claim中过强的年代链、全部同形整并、症状细目或已经撤销的挂接。新补的C词目以及W／HB／RC等见上节，不虚设正式源号。

| claim | 原来源 owner／分组 | 原来源、定位及访问日 |
| --- | --- | --- |''')
for code in sorted(source_rows):
    x=source_rows[code];add(f'| {code} | {x[0]} | {x[2]} |')
add(f'\n共 {len(source_rows)} 个旧claim定位、{len(owners)} 个来源owner；不等于{len(owners)}个本批条目或本次新增研究。\n')
add('''## 旧批次锁的有限继承核对

这些批次仅取上列来源owner的相关P论证／C意见；本次逐项新应用见180项表。所列C→P全部匹配；所列A未闭合相应C字节锁（0048缺文件）。A锁仅用于保留真实历史，**不能作为本批既有接受凭据**。原稿索引漏列在0027中的535来源owner，本次已实读该批535对应P/C，未据索引遗漏排除它。

| 旧批次（均位于data/nomenclature/batches/）／相关来源owner | P SHA256 | C SHA256 | 历史A SHA256／状态 |
| --- | --- | --- | --- |''')
for rel,who,ps,cs,as_,closed in hist:
    add(f'| {Path(rel).name}；'+ '、'.join(who)+f' | `{ps}` | `{cs}` | `{as_}`'+('；C锁不匹配' if as_!='缺文件' else '')+' |')
add('''
## 交付边界

建议主任务按本稿逐项差分裁定并装配：164保留、14撤挂、2转挂；保留所有条件句、声源、身份和来源资格。机械核查确认180项唯一且与R05—R20集合相等，16组计数与任务相符，所有引用旧claim均存在，当前短窗及输入锁一致。这些检查保证链接和覆盖，不替代上述文学判断，也不是全库QA或M2通过。

本次负向池查漏数为0，因为短任务没有授权该范围；撤销14个正向提案不能记成负向全审。没有未说明的强出处结论；不采的关联和失败访问均已限定，不因仍可能找到次要来源制造新宗教史／人物器物史任务。未改正式表、收据、gate、baseline、patch、他人稿或宿主文件；无英文候选、无派生任务。冻稿后只交主任务A，不自行accepted或进入M3。
''')
(JOB/'counter-review.md').write_text(''.join(out),encoding='utf-8',newline='\n')
print(json.dumps({'members':len(rows),'decisions':dict(Counter(v[0] for v in decisions.values())),'groups':{f'R{k:02}':dict(v) for k,v in groupcounts.items()},'source_claims':len(source_rows),'source_owners':len(owners),'historical_batches':len(hist),'current_paragraphs':len(windows),'current_units':len(units),'input_locks':len(expected),'report_bytes':(JOB/'counter-review.md').stat().st_size},ensure_ascii=False))
