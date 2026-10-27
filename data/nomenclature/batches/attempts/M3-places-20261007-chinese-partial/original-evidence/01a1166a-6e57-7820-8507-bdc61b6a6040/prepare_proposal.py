from pathlib import Path
import csv, json, hashlib, datetime

ROOT = Path(r'.')
JOB = Path(r'.\build\cli-construction\m3-places-minimum-chinese-20261007-cs\job-01')
PJOB = ROOT / r'build\cli-construction\m3-places-resume-titles-counter-20261007-bs\job-01'
CJOB = ROOT / r'build\cli-construction\m3-six-ready-counters-20261007-cc\job-06'
WJOB = ROOT / r'build\cli-construction\m3-three-natural-packages-producer-20261007-w\job-02'

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest().upper()

def jread(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def rowat(path, keyfield, key):
    found = []
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f, delimiter='\t')
        for row in rd:
            if row.get(keyfield) == key:
                found.append((rd.line_num, row))
    if len(found) != 1:
        raise RuntimeError(f'{path}: {keyfield}={key} count {len(found)}')
    return found[0]

def dump(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

# Identity comes only from the first host-owned thread.started event.
stdout = JOB / 'stdout.jsonl'
with open(stdout, 'r', encoding='utf-8') as f:
    started = json.loads(f.readline())
if started.get('type') != 'thread.started' or not started.get('thread_id'):
    raise RuntimeError('Missing first thread.started event')
task_id = started['thread_id']
request = jread(JOB / 'request.json')
if (request.get('requested_model'), request.get('requested_effort')) != ('gpt-6-luna', 'max'):
    raise RuntimeError('Invocation model/effort differs from dispatch')

TABLES = {
    'items': ROOT / r'data\nomenclature\items.tsv',
    'forms': ROOT / r'data\nomenclature\forms.tsv',
    'origins': ROOT / r'data\nomenclature\chinese-origins.tsv',
    'dossiers': ROOT / r'data\nomenclature\dossiers.tsv',
}
EXPECTED_HASHES = {
    'items': '79EAC255A448A7C89413F83FFC1D2EAD75B05B4D21AA9602951AA2F04ED317E6',
    'forms': '6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D',
    'origins': '5AF334BC91D8590EECC456420B7B13BAE9634D3C38D40078108DD3C0478ABC21',
    'dossiers': '24F8C439675267F21C81D0469A3DC532AE084E93DBD67902D7EF7B24917AF4C9',
}
for k, p in TABLES.items():
    if sha(p) != EXPECTED_HASHES[k]:
        raise RuntimeError(f'Formal input hash mismatch: {p}')

SPECS = [
 {'key':'successor-01','table':'items','keyfield':'item_id','rowkey':'NOM-001980','field':'notes',
  'new':'本书义：战老鬼所称的“府壁”是洞府相关的漆黑虚无边界层；血色光芒与久卧白发青年在其内可见。SU-001603-P0071写其“存在于界内界外之中”，但该语境不能确定其相对于界内、界外、封界阵或双方阵营的确切拓扑，不据此断言它隔绝两界或构成封界夹层。；构形：府＋壁：洞府相关的边界虚无层专名，而非府宅墙面。；义界：不是普通府邸墙壁、宫殿壁面或所有空间壁垒的泛称。；不确定性：厚度、形成者、穿越方式及血色空间与府壁的结构关系未在初见画面解释。；证据锚：SU-001603-P0071。',
  'why':'撤回由“界内界外之中”推出的确定隔界／夹层拓扑。保留原句措辞、漆黑虚无、血光、白发青年、战老鬼称名和洞府相关边界层；旧说明没有证明其如何与封界阵或阵营边界相接。',
  'uses':['FORM-000241：SU-001578-P0056的“府壁之层”。','NOM-001980：SU-001603-P0071的“府壁”短式。'],
  'evidence':['SU-001578-P0053','SU-001578-P0054','SU-001578-P0055','SU-001578-P0056','SU-001603-P0068','SU-001603-P0069','SU-001603-P0070','SU-001603-P0071','SU-001604-P0001','SU-001604-P0002','SU-001607-P0020','SU-001607-P0021','SU-001607-P0022','SU-001607-P0023','SU-001607-P0024','SU-001607-P0025','SU-001607-P0026'],
  'preserve':['NOM-001980 identity/category/first anchor/all uses','FORM-000241 alias-surface and first anchor','DOS-008004 component-of NOM-001248','all M2 receipts/access metadata']},
 {'key':'successor-02','table':'origins','keyfield':'claim_id','rowkey':'ZHOR-006049','field':'claim_text',
  'new':'原文称此处为“存在于界内界外之中”的府壁相关漆黑虚无；其中可见血色光芒与久卧的白发青年。此锚保留该语境措辞，但不确立其相对于界内、界外、封界阵或双方阵营的具体拓扑。',
  'why':'保留 ZHOR-006049 的窄本书证据，同时将原先作为既定事实写出的“位于两界之间”收束为原句语境；不改声源、locator、来源、访问日期、receipt 或 status。',
  'uses':['仅 SU-001603-P0071 的府壁本书义 claim。'],
  'evidence':['SU-001603-P0071','SU-001578-P0056','SU-001604-P0001','SU-001604-P0002','SU-001607-P0022','SU-001607-P0025','SU-001607-P0026'],
  'preserve':['claim id/item/type/lineage','source and locator','2026-08-28 access date, receipt, supported status','verbatim source excerpt']},
 {'key':'successor-03','table':'dossiers','keyfield':'dossier_id','rowkey':'DOS-008004','field':'notes',
  'new':'final recall producer；中文构形：空间限定[府]＋边界中心[壁]；正文回指战老鬼并明说‘称之为府壁’。；等待独立链。；关系 component-of→NOM-001248 @ SU-001603-P0071：府壁是洞府相关的漆黑虚无边界层；原文“界内界外之中”未确立其相对于界内、界外、封界阵或两大阵营的确切拓扑；空间层与整个洞府界分层治理。；2026-08-28 final receipt-chain relink：producer、counter-review 与 adjudication 的实质判断保存在本批锁定工件；本行只重建治理指针。',
  'why':'只收束该行 component-of 关系所附的拓扑说明；保留既有 component-of→NOM-001248、空间层与完整洞府界分层、receipt 链接文字及 DOS 行状态。引用的 M2 producer/review/adjudication 锁定历史不改。',
  'uses':['NOM-001980 在 SU-001603-P0071 的本书义与 component-of 解释。'],
  'evidence':['SU-001603-P0071','SU-001578-P0056','SU-001607-P0022','SU-001607-P0025','SU-001607-P0026'],
  'preserve':['dossier id/item/stage/batch/path','all receipt IDs and accepted status','component-of NOM-001248','historical M2 files and locks']},
 {'key':'successor-04','table':'forms','keyfield':'form_id','rowkey':'FORM-000241','field':'notes',
  'new':'早出带层级中心语的完整表层；SU-001603-P0071回指战老鬼并以短式府壁直接定名，二者按本行alias-surface关系同指NOM-001980府壁相关的漆黑边界层；这项跨锚称名对应不指定该层相对于界内、界外、封界阵或两大阵营的确切拓扑。',
  'why':'原表层与短式仍按现有 alias-surface 关系对应。改清“同一边界空间”只表示同一受限名物，不把两锚扩成确定内外边界位置。',
  'uses':['SU-001578-P0056 的“府壁之层”。','SU-001603-P0071 的“府壁”。'],
  'evidence':['SU-001578-P0056','SU-001603-P0071'],
  'preserve':['FORM-000241/NOM-001980 identity','alias-surface relation','first source, context anchor and source status']},
 {'key':'successor-05','table':'items','keyfield':'item_id','rowkey':'NOM-000544','field':'notes',
  'new':'本书义：“东海”是天运星之外苍茫星空中的漂浮之海；远望为密集无尽的漂浮之物，可能包括尸骸、法宝等。凌天候约定三个月后与天运子在东海妖灵之门前会合并选定入内之人。；构形：[东]＋[海]。；义界：不泛指所有东方海洋，不是天运星表面的水域或沿岸，也不等同东海妖灵之门本身；门前是约定的会合地标。；不确定性：SU-000500-P0001—P0006支持星外漂浮之海及尸骸、法宝等可能存在；这些物类是否穷尽、海状空间边界和门的精确位置未明。；证据锚：SU-000485-P0078。',
  'why':'旧说明把东海写成天运星东侧水域并保留沿岸语汇。SU-000500标题“东海为何”及P0001—P0006把现场置于天运星外的苍茫星空，并写漂浮之海、吸收奇物及尸骸／法宝可能存在。保留SU-000485-P0078的约会与门前选人；不把海状空间压成星面海岸，也不将可能物类写成穷尽清单。',
  'uses':['NOM-000544 首锚 SU-000485-P0078 的东海妖灵之门前会合承诺。','释义互证 SU-000500 标题与 P0001—P0006。'],
  'evidence':['SU-000485-P0078','SU-000500-P0001','SU-000500-P0002','SU-000500-P0003','SU-000500-P0004','SU-000500-P0005','SU-000500-P0006'],
  'preserve':['NOM-000544 identity/category/owner/first anchor/all uses','ZHOR-006578 narrow claim and access/receipt metadata','DOS-007135 status and receipt links','gate as meeting landmark, not same owner']},
 {'key':'successor-06','table':'items','keyfield':'item_id','rowkey':'NOM-001738','field':'notes',
  'new':'本书义：天运星五颗副星之一；星上几乎尽为大陆，玄渊派构成唯一六级修真国，王林乘传送阵来此出任灵岳国使者并进入当地冲突。；构形：地＋星：在天运星五颗副星以天、地、人、命、运五字为名的命名组中，以“地”字命名的星体；这组名称不证明轨道方向或相对次序。；义界：不是泛指脚下大地或“地球”，而是有传送目的地、修真国和星体外观的专名。；不确定性：首锚SU-000490-P0031以“去地星”称出传送目的地；较早SU-000490-P0005已列出五副星名为天、地、人、命、运，但未给五颗星的方位、轨道位置或相对排序。；证据锚：SU-000490-P0031；名单互证：SU-000490-P0005。',
  'why':'P0005由叙述说明五副星及其命名，P0031是王林直接命令“去地星”并进入传送阵的首锚。前者是名称组，不是方位表；首锚不在同句重列名单。删去“方位体系”及“五名未在该段列全”的扩大说法，不替五颗星补轨道。',
  'uses':['NOM-001738 首锚 SU-000490-P0031 的传送目的地。','先前 SU-000490-P0005 的五字命名说明。'],
  'evidence':['SU-000490-P0005','SU-000490-P0031'],
  'preserve':['NOM-001738 identity/category/first anchor/all uses','ZHOR-005808 narrow claim and source/access/receipt metadata','DOS-007762 status and receipt links','no claim about relative orbital directions/order']},
 {'key':'successor-07','table':'forms','keyfield':'form_id','rowkey':'FORM-000473','field':'notes',
  'new':'只收雨之仙界下方星域的旧名短式，不收昆虚修真宗、昆虚圣女等后出复合称谓中的修饰子串；NOM-000909“昆虚之境”是联盟星域内唯一九级修真国、自成天地的大陆，不是NOM-000835“昆虚星域”的完整称形。',
  'why':'SU-000931-P0021 将昆虚星域置于雨界下并说明其后称联盟；SU-001026-P0016—P0017及P0020将“昆虚之境／我昆虚”用于联盟星域内的九级修真国与自成天地大陆。FORM-000473现parent为NOM-000835昆虚星域，两者不是同一完整称形。',
  'uses':['FORM-000473 于 SU-000931-P0021 的受限短式。','需区分的 NOM-000909：SU-001026-P0016—P0017、P0020。'],
  'evidence':['SU-000931-P0021','SU-001026-P0016','SU-001026-P0017','SU-001026-P0020'],
  'preserve':['FORM-000473 parent NOM-000835','abbreviation type and first/source anchors','NOM-000909 separate active ID/category','no new ID or merger']},
 {'key':'successor-08','table':'forms','keyfield':'form_id','rowkey':'FORM-000474','field':'notes',
  'new':'只收电闪界下方星域的短式，不收河流或召唤动作；“召河七彩界”为现行NOM-001228，现行小说义将其置于NOM-001206召河星域之中，不能据共享子串把它列作NOM-001206的完整称形。',
  'why':'SU-000931-P0021将召河列作电闪界下方的星域；现行NOM-001228说明与SU-001537-P0018明说“困在召河七彩界内”，将七彩界作为所处之内的空间，而非召河星域的完整称形。FORM-000474当前parent NOM-001206保持。',
  'uses':['FORM-000474 于 SU-000931-P0021 的星域短式。','NOM-001228 召河七彩界于 SU-001537-P0018 的命名用法。'],
  'evidence':['SU-000931-P0021','SU-001537-P0018'],
  'preserve':['FORM-000474 parent NOM-001206','abbreviation type and first/source anchors','NOM-001228 separate active ID/category','no new ID or merger']},
]

now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z')
updates = []
for s in SPECS:
    p = TABLES[s['table']]
    line_no, row = rowat(p, s['keyfield'], s['rowkey'])
    old = row[s['field']]
    updates.append({
        'change_key':s['key'], 'path':str(p), 'table_path_repo_relative':str(p.relative_to(ROOT)).replace('\\','/'),
        'whole_file_sha256':sha(p), 'row_key':{s['keyfield']:s['rowkey']}, 'row_line_1based':line_no,
        'field':s['field'], 'old_value_sha256_utf8':hashlib.sha256(old.encode('utf-8')).hexdigest().upper(),
        'old':old, 'new':s['new'], 'rationale':s['why'], 'affected_uses':s['uses'],
        'evidence_ids':s['evidence'], 'preserve':s['preserve'], 'application_status':'proposal-only; no source table changed'
    })
if any(x['field'] not in {'notes','claim_text'} for x in updates):
    raise RuntimeError('Unexpected field outside commissioned notes/claim_text')

PARA = ROOT / r'build\manifests\paragraphs.jsonl'
paragraphs = {}
with open(PARA, 'r', encoding='utf-8') as f:
    for line in f:
        p = json.loads(line)
        paragraphs[p['paragraph_id']] = p
anchor_ids = sorted({a for s in SPECS for a in s['evidence']})
anchor_records = []
for aid in anchor_ids:
    if aid not in paragraphs or paragraphs[aid].get('patch_ids') != []:
        raise RuntimeError(f'Missing anchor or unexpected patch: {aid}')
    p = paragraphs[aid]
    anchor_records.append({'paragraph_id':aid,'source_unit_id':p['source_unit_id'],'ordinal':p['ordinal'],'critical_sha256':p['critical_sha256'].upper(),'patch_ids':[]})
# Bounded anchor assertions and handoff-chain consistency.
source_checks = {
 'SU-000500-P0001':'天运星之外，苍茫星空之中','SU-000500-P0002':'漂浮之海','SU-000500-P0005':'有尸骸，有法宝',
 'SU-000490-P0005':'天、地、人、命、运五字为名','SU-000490-P0031':'去地星',
 'SU-001603-P0071':'存在于界内界外之中','SU-001578-P0056':'府壁之层','SU-001607-P0025':'朱雀星所在',
 'SU-000931-P0021':'这雨之仙界下昆虚星域，最终却是换了名字','SU-001026-P0017':'联盟星域内唯一的九级修真国',
 'SU-001026-P0020':'哪位道友来到我昆虚','SU-001537-P0018':'困在了召河七彩界内'
}
for aid, phrase in source_checks.items():
    if phrase not in paragraphs[aid]['zh_critical']:
        raise RuntimeError(f'Current critical text mismatch at {aid}')
SU = ROOT / r'build\manifests\source-units.jsonl'
source_units = {}
with open(SU, 'r', encoding='utf-8') as f:
    for line in f:
        p = json.loads(line)
        source_units[p['source_unit_id']] = p
if source_units['SU-000500']['heading_critical'] != '第515章 东海为何':
    raise RuntimeError('Unexpected SU-000500 heading')

PLOCK = PJOB / 'handoff-locks.json'
CLOCK = CJOB / 'handoff-locks.json'
p_lock, c_lock = jread(PLOCK), jread(CLOCK)
if p_lock.get('producer_task_id') != '01a115c3-0f75-7fb3-a57e-05db8cc4f29f':
    raise RuntimeError('Unexpected direct P identity')
if c_lock.get('counter_task_id') != '01a11617-3144-7942-ac64-85f15ffa55a8' or c_lock.get('direct_handoff',{}).get('sha256') != sha(PLOCK):
    raise RuntimeError('Direct C lock does not bind the designated P handoff')
if p_lock.get('current_semantic_version',{}).get('critical_sha256') != 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0':
    raise RuntimeError('Wrong B571 source version')
if p_lock.get('current_semantic_version',{}).get('m2_snapshot_sha256') != 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA':
    raise RuntimeError('Wrong D82B snapshot')
if p_lock.get('current_semantic_version',{}).get('captured_chinese_projection_sha256') != 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C':
    raise RuntimeError('Wrong F0CA projection')
A = ROOT / r'data\nomenclature\batches\attempts\M3-places-20261007-local-issues\adjudication.md'
atext = A.read_text(encoding='utf-8-sig')
for token in ['A551B00E733A2741804C91F51090831A5646013CED6EE88FA668358038C53C4A','8ECE5BE217CAE42653CDE1D40714BFE1252FFD7F2B72BC86ED6EB2D65475FBDD','ZHOR6049','DOS8004','FORM241','FORM473/474']:
    if token not in atext:
        raise RuntimeError(f'Assigned root A lacks {token}')

retained = []
for cid, iid, loc, date, receipt in [
 ('ZHOR-006578','NOM-000544','SU-000485-P0078','2026-08-28','RCP-20260828-0523'),
 ('ZHOR-005808','NOM-001738','SU-000490-P0031','2026-08-28','RCP-20260828-0667')]:
    _, r = rowat(TABLES['origins'],'claim_id',cid)
    if (r['item_id'],r['locator'],r['accessed_at'],r['evidence_receipt_id'],r['status']) != (iid,loc,date,receipt,'supported'):
        raise RuntimeError(f'Narrow claim retention failed for {cid}')
    retained.append({'claim_id':cid,'item_id':iid,'locator':loc,'accessed_at':date,'evidence_receipt_id':receipt,'status':'supported','disposition':'retain unchanged; claim remains limited to its recorded first-use evidence'})

base_versions = {'critical_sha256':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','m2_snapshot_sha256':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA','captured_chinese_projection_sha256':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'}
field_doc = {'artifact':'M3 places minimum Chinese local field successors','producer_task_id':task_id,'identity_source':{'path':str(stdout),'event':{'type':'thread.started','thread_id':task_id},'host_file_not_locked_or_modified':True},'created_at_utc':now,'status':'producer proposal; not applied, counter-reviewed, adjudicated, or accepted','language_scope':'Chinese only; no English rendering proposal','base_versions':base_versions,'field_successors':updates,'unchanged_supported_claims':retained,'new_claim_proposals':[],'explicit_non_changes':['No source text/paragraph boundary change.','No item/form/category/owner identity change, merger, retired-object revival or new formal ID.','No external research, English design, existing English edition or platform catalog use.','No change to locked M2 histories, old P/C work, task receipts, or formal tables.']}
dump(JOB / 'field-successors.json', field_doc)

intro = f'''# 地名最小中文局部后继 P

- 生产者：`{task_id}`。身份只取本job宿主 `stdout.jsonl` 首条 `thread.started` 的 `thread_id`；未用 owner 或继承环境ID。
- 状态：完整局部生产建议，等待新的独立C与适格A。未签C、A、accepted或M3通过；文档不自动安装。
- 模式：派单所定GPT-6 Luna/max；仅中文说明，无英语设计、外源研究或章译。
- 基线：B57118A8…、D82BBFAF…、F0CA8E51…，保原访问日期与证据层级。未消费未来源字、化灵草或苍龙修订。
- 只处理根裁定与锁定P/C明确指出的四处意义冲突。其余有效范围沿原锁继承；没有重读369整包、全书历史、M2/N0或外部天体资料。精确old/new及字段hash见下方和 `field-successors.json`。

## 判断及受影响用法

### 府壁：保留原句，撤回超出证据的确定拓扑

SU-001603-P0071确实说“存在于界内界外之中”。本建议不否认这句；它撤回旧notes把该语境进一步定成“横亘两界”“隔绝两界”的模型。SU-001578-P0056由战老鬼称“府壁之层”，并说“一步仙罡，一步此地”；SU-001603-P0071把漆黑虚无、血色光芒和久卧白发青年放在同一描写；SU-001604-P0001—P0002续写血光和无人来临；SU-001607-P0020—P0026写王林醒后在虚无中开出两个去路，其中一处通向朱雀星。有限证据支持“洞府相关的漆黑虚无边界层”及其中有此人，却没有建立该层相对于内外两界、封界阵或阵营边界的完整拓扑。

P建议只收束NOM-001980的notes、现有中文claim ZHOR-006049、DOS-008004附注和FORM-000241附注。FORM-000241仍为NOM-001980的alias-surface；两个表层仍对应同一名物，不改类别或实际称名。DOS-008004的component-of→NOM-001248关系及“空间层与整个洞府界分层治理”保留。

### 东海：星外漂浮之海，不推为星面水域

NOM-000544的SU-000485-P0078保留剑尊凌天候与天运子约定三个月后在东海妖灵之门前会合、选定入内者。SU-000500标题为“东海为何”；P0001将地点置于天运星之外的苍茫星空，P0002—P0004写密集漂浮之海及其吸收奇物，P0005只说尸骸、法宝等“可能存在”，P0006作聚宝盆比喻。因此notes应撤回“天运星东面的海域”和“沿岸势力”，保留星外、海状聚集及可能存在的物类；不将物类说成穷尽清单，也不把门与海域边界定为一个物件。

ZHOR-006578仍是有界首锚claim：它证明该句把“东海”用作地理专名，不承担几何、沿岸或完整构成结论。其source、locator、2026-08-28访问日期、receipt和supported状态不变。DOS-007135与锁定M2 dossier不改；本建议只在active item notes补入P500有限互证，不增加正式claim ID。

### 地星：五字名称组，不是方位图

SU-000490-P0005由叙述说明天运星周围五颗副星以天、地、人、命、运五字为名；SU-000490-P0031则是王林直接命令“去地星”并进入传送阵的首锚。前者确定名称组，首锚确定传送目的地；五字顺序没有给出轨道方位或相对排序。只改NOM-001738 notes内的构形与不确定性：“首锚未列名”只限P0031本句，不能扩大成全段或全书未列。

ZHOR-005808仍保留为P0031的窄证据；DOS-007762当前index说明不变。其M2锁定producer中的旧构形说法作为历史原字节不改，由active item notes的后继收束。

### FORM-000473/474：保留parent，不用共同字串等同完整名

SU-000931-P0021明说昆虚星域旧称与改称联盟的关系，并列雨界下昆虚、电闪界下召河。昆虚之境在SU-001026-P0016—P0017被说成联盟星域内的九级修真国及自成天地大陆，P0020又以“我昆虚”称之；这不是NOM-000835昆虚星域的完整称形。召河七彩界现为NOM-001228；其现行说明将它置于NOM-001206召河星域之中，SU-001537-P0018也说红杉子被困在召河七彩界内。它不是NOM-001206召河星域的完整称形。

只替换FORM-000473/474各自notes字段。parent仍分别为NOM-000835与NOM-001206；不改abbreviation类型、首锚、对象类别或身份，不合并星域与其内部地点。

## 有界保留

ZHOR-006578与ZHOR-005808的source、窄claim、访问日期、receipt和status原样保留。FORM-000241别名关系及FORM-000473/474的parent、首锚原样保留。所有active item/form ID、类别、owner及真实称名用法均不变。旧M2 JSON、其反审／裁定、P/C冻结稿、正式表及task receipts不改。没有提出新claim；若后续适格链认为需要新增claim，候选文件须用proposal key，不预分配正式ID。

## 精确字段old/new

以下值是当前锁定正式表中单一字段的完整候选后继。当前文件未写入。旧文件hash、行号及UTF-8字段hash同时记录在 `field-successors.json`。
'''
parts = [intro]
for u in updates:
    keyfield = next(iter(u['row_key']))
    value = u['row_key'][keyfield]
    parts.append(f"\n### {u['change_key']} — `{u['table_path_repo_relative']}` row `{keyfield}={value}` field `{u['field']}` (line {u['row_line_1based']}; old file SHA256 `{u['whole_file_sha256']}`)\n\nOld value (field SHA256 `{u['old_value_sha256_utf8']}`):\n\n```text\n{u['old']}\n```\n\nProposed successor:\n\n```text\n{u['new']}\n```\n\nReason: {u['rationale']}\n\nAffected uses/context: {'；'.join(u['affected_uses'])}\n\nPreserved: {'；'.join(u['preserve'])}。\n")
parts.append('''
## 实际阅读与继承

本人全文读取根裁定；全文读取直接P的 `producer.md`，定向查看其 `use-review.md` 中府壁近形段；全文读取直接C的 `handoff.md`，只读 `counter-review.md` 指定的府壁、东海／地星及FORM473/474裁定段。M2 dossier只读五个相关对象记录，正式表只读所列目标行。其余369项、55 forms与全部用法判断继承锁定P/C和根A的有效范围，不声称重审整包或全书。

亲读正文锚限于：府壁SU-001578-P0053—P0056、SU-001603-P0068—P0071、SU-001604-P0001—P0002、SU-001607-P0020—P0026；东海SU-000485-P0078及SU-000500标题和P0001—P0006；地星SU-000490-P0005、P0031；表面区分SU-000931-P0021、SU-001026-P0016—P0017/P0020、SU-001537-P0018。以上均以当前段落manifest锁定的critical文本为准；无源文修订。

未查询或使用既有英文小说、平台目录、外部网站或其他外源。未运行新测试套件；只做任务要求的只读锚点、hash、唯一行和字段一致性QA，结果见 `qa.json`。冻结本job字节后即停止，等待不同真实任务完成C，再由适格真实A裁定。
''')
(JOB / 'producer.md').write_text(''.join(parts), encoding='utf-8')

# Explicit reading attribution: hash bindings do not imply full reading.
A = ROOT / r'data\nomenclature\batches\attempts\M3-places-20261007-local-issues\adjudication.md'
C_REVIEW = CJOB / 'counter-review.md'
P_REVIEW = PJOB / 'use-review.md'
read_scope = {
 'producer_task_id':task_id,
 'identity_source':{'path':str(stdout),'event':{'type':'thread.started','thread_id':task_id},'host_file_modified':False},
 'personally_read':[
  {'path':str(ROOT/'AGENTS.md'),'scope':'full'},
  {'path':str(A),'scope':'full assigned root adjudication'},
  {'path':str(PJOB/'producer.md'),'scope':'full direct P'},
  {'path':str(P_REVIEW),'scope':'targeted exact-term lookup found one later 府壁垒 mention at line 261; not a whole-ledger review'},
  {'path':str(PJOB/'handoff-locks.json'),'scope':'direct P identity, semantic version and frozen output binding'},
  {'path':str(CJOB/'handoff.md'),'scope':'full short handoff'},
  {'path':str(C_REVIEW),'scope':'assigned sections only:府壁;东海／地星;FORM473/474; scope limits'},
  {'path':str(CJOB/'handoff-locks.json'),'scope':'direct P link, C identity/status, semantic versions and hash bindings'},
  {'path':str(TABLES['items']),'scope':'target rows only: 544,835,909,1206,1228,1738,1980'},
  {'path':str(TABLES['forms']),'scope':'target rows only: 241,473,474'},
  {'path':str(TABLES['origins']),'scope':'target claims only: ZHOR-005808, ZHOR-006049, ZHOR-006578'},
  {'path':str(TABLES['dossiers']),'scope':'target index rows only: DOS-007135, DOS-007762, DOS-008004'},
  {'path':str(PARA),'scope':'only source_anchor_checks IDs below; full manifest hash is a byte binding, not a claim of full reading'},
  {'path':str(SU),'scope':'SU-000500 heading only'},
  {'path':str(ROOT/r'data\nomenclature\batches\M2-N1-0028.m2-repair-20260828.producer.json'),'scope':'NOM-000544 object only; historical locked file'},
  {'path':str(ROOT/r'data\nomenclature\batches\M2-N1-0087.m2-repair-20260828.producer.json'),'scope':'NOM-001738 object only; historical locked file'},
  {'path':str(ROOT/r'data\nomenclature\batches\M2-N1-0099.m2-repair-20260828.producer.json'),'scope':'NOM-001980 object only; historical locked file'},
  {'path':str(ROOT/r'data\nomenclature\batches\M2-N1-0042.m2-repair-20260828.producer.json'),'scope':'NOM-000835 object only; historical locked file'},
  {'path':str(ROOT/r'data\nomenclature\batches\M2-N1-0061.m2-repair-20260828.producer.json'),'scope':'NOM-001206 object only; historical locked file'}
 ],
 'inherited_without_rereading':['Uncontested effective W→AY→BS literary scope and its voice/condition limits.','All unaffected P/C M3 judgments for 369 active places and 55 forms.','Existing access dates, evidence hierarchy and M2 accepted states except these four assigned local conflicts.'],
 'not_claimed_or_reopened':['No full reread of nine-file package, all 369 items, full use ledger, whole-book history, external M2 evidence or N0.','No hash check is reported as full reading.','No external research, English design, translation, source patch, formal-table write, receipt write or acceptance.'],
 'source_anchor_checks':anchor_records,
 'captured_at_utc':now
}
dump(JOB/'reading-scope.json', read_scope)
# Verify exact old-value captures and unchanged formal inputs; this is read-only QA.
post_hashes = {k:sha(p) for k,p in TABLES.items()}
if post_hashes != EXPECTED_HASHES:
    raise RuntimeError('Formal table changed during proposal generation')
for u in updates:
    keyfield = next(iter(u['row_key']))
    key = u['row_key'][keyfield]
    _, r = rowat(Path(u['path']), keyfield, key)
    if r[u['field']] != u['old']:
        raise RuntimeError(f'Old value mismatch: {u["change_key"]}')

# Retain two correct, narrow source claims without altering date, source or status.
for claim in retained:
    _, r = rowat(TABLES['origins'],'claim_id',claim['claim_id'])
    if r['status'] != 'supported' or r['locator'] != claim['locator'] or r['accessed_at'] != claim['accessed_at'] or r['evidence_receipt_id'] != claim['evidence_receipt_id']:
        raise RuntimeError(f'Claim retention mismatch: {claim["claim_id"]}')
for fid, expected in [('FORM-000241','NOM-001980'),('FORM-000473','NOM-000835'),('FORM-000474','NOM-001206')]:
    _, r = rowat(TABLES['forms'],'form_id',fid)
    if r['item_id'] != expected:
        raise RuntimeError(f'Form parent changed: {fid}')
for iid in ['NOM-000909','NOM-001228']:
    _, r = rowat(TABLES['items'],'item_id',iid)
    if r['kind'] != 'place':
        raise RuntimeError(f'Current distinct place row missing: {iid}')

counter_path = CJOB/'counter-review.md'
c_entry = next((o for o in c_lock.get('outputs',[]) if Path(o.get('path','')).name == 'counter-review.md'),None)
if not c_entry or c_entry.get('sha256') != sha(counter_path):
    raise RuntimeError('C counter-review bytes do not match its handoff lock')

qa = {
 'producer_task_id':task_id,
 'status':'bounded_read_only_QA_passed_for_proposal',
 'captured_at_utc':now,
 'checks':[
  {'check':'identity taken from the first host thread.started event','result':'pass','thread_id':task_id},
  {'check':'direct P hash is bound by the designated C lock; root A names both locks','result':'pass','P_handoff_sha256':sha(PJOB/'handoff-locks.json'),'C_handoff_sha256':sha(CJOB/'handoff-locks.json'),'root_A_sha256':sha(A)},
  {'check':'semantic versions match B571/D82B/F0CA','result':'pass','versions':base_versions},
  {'check':'current formal table hashes match locked inputs before and after proposal generation','result':'pass','hashes':post_hashes},
  {'check':'all proposed target rows are unique and old field captures exact','result':'pass','field_count':len(updates)},
  {'check':'all cited source anchors exist in the current manifest with no patch IDs','result':'pass','anchor_count':len(anchor_records),'paragraph_manifest_sha256':sha(PARA)},
  {'check':'critical phrases match the selected paragraphs','result':'pass','spot_checks':source_checks},
  {'check':'SU-000500 title binds the requested East Sea scene','result':'pass','heading':source_units['SU-000500']['heading_critical']},
  {'check':'form parent IDs remain 835/1206; separate 909/1228 rows remain place records','result':'pass'},
  {'check':'candidate field set is limited to notes/claim_text; no ID/category/owner/source/access/receipt field proposed','result':'pass'},
  {'check':'only job-local proposal artifacts are written','result':'pass'},
 ],
 'retained_narrow_claims':retained,
 'limitations':['Bounded QA only; it does not certify every actual book use or the M3 batch.','No broad search, translation tests, or external research.','The proposal has not been C reviewed, adjudicated, accepted or installed.']
}
dump(JOB/'qa.json',qa)

# Lock all read inputs with explicit reading depth and all job outputs except this manifest.
input_specs = [
 (ROOT/'AGENTS.md','full governing instructions'),(JOB/'prompt.txt','host-maintained assigned prompt; read only'),(JOB/'request.json','host-maintained invocation metadata; identity not taken from it'),
 (A,'full assigned root adjudication'),(PJOB/'producer.md','full direct P producer'),(P_REVIEW,'targeted issue lookup only'),(PJOB/'handoff-locks.json','direct P binding'),
 (counter_path,'assigned C sections only'),(CJOB/'handoff.md','full short handoff'),(CJOB/'handoff-locks.json','direct C binding'),(CJOB/'input-locks.json','hash/scope binding only'),
 (TABLES['items'],'current formal table; targeted rows only'),(TABLES['forms'],'current formal table; targeted rows only'),(TABLES['origins'],'current formal table; target claims only'),(TABLES['dossiers'],'current formal index; target rows only'),
 (ROOT/r'data\nomenclature\batches\M2-N1-0028.m2-repair-20260828.producer.json','locked record; NOM-000544 object only'),
 (ROOT/r'data\nomenclature\batches\M2-N1-0087.m2-repair-20260828.producer.json','locked record; NOM-001738 object only'),
 (ROOT/r'data\nomenclature\batches\M2-N1-0099.m2-repair-20260828.producer.json','locked record; NOM-001980 object only'),
 (ROOT/r'data\nomenclature\batches\M2-N1-0042.m2-repair-20260828.producer.json','locked record; NOM-000835 object only'),
 (ROOT/r'data\nomenclature\batches\M2-N1-0061.m2-repair-20260828.producer.json','locked record; NOM-001206 object only'),
 (ROOT/r'data\editorial\m2-chinese-nomenclature-snapshot.json','hash bound to current M2 snapshot'),(ROOT/r'build\zh-critical.txt','version hash only; not full-text read'),
 (PARA,'current paragraph manifest; bounded anchors only'),(SU,'current source-unit manifest; SU-000500 heading only'),
 (WJOB/r'inputs\place-items.tsv','locked selected subset; hash only'),(WJOB/r'inputs\place-forms.tsv','locked selected subset; hash only'),
 (WJOB/r'inputs\place-chinese-origins.tsv','locked selected subset; hash only'),(WJOB/r'inputs\place-m2-dossiers.tsv','locked selected subset; hash only')
]
inputs = [{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size,'reading_scope':scope} for p,scope in input_specs]

outnames = ['prepare_proposal.py','producer.md','field-successors.json','reading-scope.json','qa.json']
outputs = [{'path':str(JOB/n),'sha256':sha(JOB/n),'bytes':(JOB/n).stat().st_size} for n in outnames]
handoff = {
 'artifact':'M3 places minimum Chinese local successor producer handoff',
 'producer_task_id':task_id,
 'identity_source':{'path':str(stdout),'event':{'type':'thread.started','thread_id':task_id},'host_file_not_locked_or_modified':True},
 'frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),
 'status':'producer-complete-frozen-for-independent-counter-review',
 'conclusion':'bounded-local-Chinese-field-successors-proposed',
 'acceptance':{'counter_review_signed':False,'adjudication_signed':False,'accepted':False,'M3_passed':False},
 'model':{'requested_model':request['requested_model'],'requested_effort':request['requested_effort']},
 'scope':{'issues':['府壁拓扑说明','东海星外漂浮海','地星五字命名组与方位说','FORM-000473/474 parent与完整称形冲突'],'field_successors':len(updates),'new_claims':0,'english_design':False},
 'current_semantic_version':{**base_versions,'future_chinese_changes_consumed':False},
 'upstream_chain':{
  'root_adjudication':{'path':str(A),'sha256':sha(A)},
  'direct_P':{'task_id':p_lock['producer_task_id'],'handoff_lock':str(PJOB/'handoff-locks.json'),'sha256':sha(PJOB/'handoff-locks.json')},
  'direct_C':{'task_id':c_lock['counter_task_id'],'handoff_lock':str(CJOB/'handoff-locks.json'),'sha256':sha(CJOB/'handoff-locks.json'),'counter_review':str(counter_path),'counter_review_sha256':sha(counter_path)}
 },
 'inputs':inputs,'outputs':outputs,'qa_path':str(JOB/'qa.json'),'reading_scope_path':str(JOB/'reading-scope.json'),'field_successors_path':str(JOB/'field-successors.json'),
 'freeze_rule':'Locks only these job-local proposal bytes. No source, formal table, old lock, receipt, host-managed job file, or existing task artifact was written. Independent C and suitable A remain required. This manifest does not self-hash.'
}
dump(JOB/'handoff-locks.json',handoff)
print(json.dumps({'producer_task_id':task_id,'status':handoff['status'],'field_successors':len(updates),'source_anchors':len(anchor_records),'outputs':outputs,'handoff_lock_sha256':sha(JOB/'handoff-locks.json'),'handoff_lock_bytes':(JOB/'handoff-locks.json').stat().st_size},ensure_ascii=False,indent=2))