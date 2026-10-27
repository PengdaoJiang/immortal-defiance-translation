"""只组装本人已作出的中文提案并核锚；不向根目录写入、不作文学裁定。"""
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
if (JOB / 'handoff-locks.json').exists():
    raise SystemExit('本job已冻结；禁止改写。')
def digest(b):
    return hashlib.sha256(b).hexdigest().upper()
def dump(name, obj):
    (JOB / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', 'utf-8')
def tsv(name, rows, fields):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fields, delimiter='\t', lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    (JOB / name).write_text(buf.getvalue(), 'utf-8')

locks = json.loads((JOB / 'input-locks.json').read_text('utf-8'))
for name in ['AGENTS.md', 'data/governance/schema.md', 'data/nomenclature/schema.md', 'data/nomenclature/items.tsv', 'data/nomenclature/name-analysis.tsv', 'data/nomenclature/chinese-origins.tsv', 'data/nomenclature/manifest.json', 'data/editorial/issues.tsv', 'scripts/novel_pipeline.py', 'project.json', 'build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/build/candidate-root/nomenclature/input-dispositions.json', 'build/cli-construction/m3-reviewed-representation-20261007-n/job-01/items.json', 'build/cli-construction/m3-reviewed-representation-20261007-n/job-03/item-decisions.jsonl']:
    locks[name] = digest((ROOT / name).read_bytes())
for name, expected in locks.items():
    assert digest((ROOT / name).read_bytes()) == expected, name
dump('input-locks.json', locks)
identity_line = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
identity = json.loads(identity_line)
assert identity['type'] == 'thread.started'
dump('identity.json', {'source': '本job stdout.jsonl首条thread.started；未取owner或环境ID', 'record': identity, 'line_sha256_without_line_ending': digest(identity_line)})

paragraphs = [json.loads(l) for l in (ROOT / 'build/manifests/paragraphs.jsonl').read_text('utf-8').splitlines()]
byid = {p['paragraph_id']: p for p in paragraphs}
baseline = (ROOT / '仙逆.txt').read_text('utf-8').splitlines()
ledger = json.loads((ROOT / 'data/editorial/patches.json').read_text('utf-8'))
# seq, SU, paragraph, exact local old/new (None = retain), reason.
choices = [
    (1,450,18,'前锋','乾风','同句乾风衣服崩溃后胸口图案显现；只修同一受击者。'),
    (2,506,2,None,None,'保留王林回忆用名涂司；拓森的涂司魔念关系有当地内证，无法排除宽称。'),
    (3,526,51,'叱虎','虎咆','紧承十三与虎咆跟随入城；无换人动作，不将叱虎带入现场。'),
    (4,550,50,'虎咆','十三','带出的昏迷者是十三；虎咆尚未寻获，次SU分别交代两人。'),
    (5,1102,56,'青霖','青霜','连续与周佚对话的是青霜；父亲稍后才出现。'),
    (6,1103,1,'青霖','青霜','她的痛楚接青霜与周佚的对话；青霖另于P9-P12出现。'),
    (7,1103,26,'随着青霜的声音','随着青霖的声音','发令者为已融入王林的青霖；被命令融入的青霜姓名保留。'),
    (8,1127,9,'青霜','青霖','造化明确回指1103P28青霖所赠力量和空涅战斗经验。'),
    (9,1131,22,'青霜','青霖','苏醒仙帝收徒明确回指1103P17及1106P13-P15。'),
    (10,1142,23,'虚空子','钱贵钟','十九剑在钱贵钟身外形成并贯穿其身；虚空子为夹击他的死魂。'),
    (11,1448,54,'塔珈','贝罗','问鼎天劫的三族话语回指582P34-P58古妖，594P34-P41及616P32明确其名为贝罗。'),
    (12,1664,52,'直奔烨寞。','直奔烨寞之子。','双手生死印同攻撕扯王林的烨寞之子；父之虚影此前已经瓦解。'),
    (13,1678,9,'水道子','红杉子','1677P42四人上行，1678P4红杉子与南云子前进，P10清水独不受压。'),
    (14,1739,25,'青霜','青霖','王林同轮思索中四人名单前后均青霖、贪狼、木冰眉、散灵上人。'),
    (15,2028,19,'皇尊','国师','2026P53明确国师取魂、令皇尊融合；阵中老者连续由2029P9指为道古国师。'),
]
patches, anchors, issues = [], [], []
for seq,su,ordinal,old,new,reason in choices:
    pid=f'SU-{su:06}-P{ordinal:04}'
    p=byid[pid]; original=baseline[p['source_line']-1]
    assert original == p['zh_diplomatic'] == p['zh_critical']
    assert not p['patch_ids']
    existing=[x for x in ledger['patches'] if x.get('source_line') == p['source_line']]
    assert not existing
    assert sum(x['source_line']==p['source_line'] for x in paragraphs)==1
    after=original
    patch_id=None; edit=None
    if old is not None:
        assert original.count(old)==1,(pid,old)
        start=original.index(old);end=start+len(old)
        # Strip shared prefix/suffix only to report the exact changed characters.
        a,b=old,new
        while a and b and a[0]==b[0]: start+=1;a=a[1:];b=b[1:]
        while a and b and a[-1]==b[-1]: end-=1;a=a[:-1];b=b[:-1]
        after=original[:start]+b+original[end:]
        edit={'old':a,'new':b,'old_start_0based':start,'old_end_exclusive':end,'new_start_0based':start,'new_end_exclusive':start+len(b),'old_start_1based':start+1,'old_end_inclusive_1based':end,'baseline_utf8_byte_start':len(original[:start].encode('utf-8')),'baseline_utf8_byte_end_exclusive':len(original[:end].encode('utf-8'))}
        patch_id=f'PATCH-M3-PERSONS-ZH-20261007-BT-{seq:02}'
        issue_id=f'ISSUE-M3-PERSONS-ZH-20261007-BT-{seq:02}'
        patches.append({'patch_id':patch_id,'issue_id':issue_id,'status':'proposed','kind':'replace_line','source_line':p['source_line'],'expected':original,'replacement':[after],'reason':reason})
        issues.append({'issue_id':issue_id,'severity':'high','category':'text','status':'open','source_location':f"{p['source_line']};{pid}",'observed':old,'proposal':new,'confidence':'high' if seq!=11 else 'medium-high','evidence_or_next_action':f'producer.md 第{seq:02}点及source-evidence.jsonl；待独立中文C/A','notes':'仅P提案；未安装；无既有同行补丁。'})
    anchors.append({'point':seq,'paragraph_id':pid,'source_line':p['source_line'],'disposition':'局部纠正提案' if old is not None else '源字保留；宽称或误记成因有界未决','patch_id':patch_id,'baseline_full_line':original,'current_critical_full_line':p['zh_critical'],'proposed_full_line':after,'baseline_line_sha256_utf8_without_eol':digest(original.encode('utf-8')),'current_critical_paragraph_sha256':p['critical_sha256'],'proposed_line_sha256_utf8_without_eol':digest(after.encode('utf-8')),'edit':edit,'existing_line_patches':existing,'current_paragraph_patch_ids':p['patch_ids'],'composite_source_line':False})
doc={k:v for k,v in ledger.items() if k!='patches'}
doc['policy']='仅本job中文P提案；只在独立C/A及主任务受控安装后才能进入正式账；本文件不含也不替换既有补丁。'
doc['patches']=patches
dump('patches.proposed.json',doc)
dump('patch-anchors.json',{'baseline_sha256':locks['仙逆.txt'],'current_critical_sha256':locks['build/zh-critical.txt'],'position_convention':'Python Unicode码点，完整基线行含两个全角缩进；0-based半开区间；空old表示该边界插入；行哈希UTF-8不含换行','points':anchors})
issue_fields=next(csv.reader((ROOT/'data/editorial/issues.tsv').open(encoding='utf-8'),delimiter='\t'))
tsv('issues.proposed.tsv',issues,issue_fields)

names=list(csv.DictReader((ROOT/'data/nomenclature/name-analysis.tsv').open(encoding='utf-8'),delimiter='\t'))
items=list(csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8'),delimiter='\t'))
origins=list(csv.DictReader((ROOT/'data/nomenclature/chinese-origins.tsv').open(encoding='utf-8'),delimiter='\t'))
name_old=[x for x in names if x['item_id'] in {'NOM-003087','NOM-003250'}]
assert len(name_old)==2
# Proposed new IDs are free in the locked input, not reservations in the root ledger.
new_names=[]
for old in name_old:
    row=dict(old); row.update(status='proposed',review_receipt_id='',pinyin_form='',recommended_strategy='')
    if old['item_id']=='NOM-003087':
        row.update(name_analysis_id='NAME-001297',relationship_scope='王林将融入石像的云妖残识祭炼为自己的第二分身；云妖残识的来历与贝罗吞噬九妖的关系不等于分身属主为贝罗。',disclosure_constraint='SU-000987章题只呈第二分身；随搜忆得知云妖残识来历，到SU-000988-P0015才由王林提出成为我的第二分身，P0018-P0027落实祭炼与主次控制。不得在章题或此前用名中抢先说明尚未叙出的属主与制作。',notes='中文后继提案，拟承接NAME-000804而保留其历史字节；与ZHOR-005071和当前条目本书义挂接。直接锚SU-000987-P0048—P0056、SU-000988-P0001—P0032。序数保留，不新增独立人名，不改其他分身归属。待本稿独立中文C/A，未获审裁前不可当作reviewed或approved行。')
    else:
        row.update(name_analysis_id='NAME-001298',allusion_or_resonance='“小”表亲昵、年幼，“兰”为呼名核心；同段有紫兰花意象，但原文未说明取名缘由，不立命名因果。',relationship_scope='司墨子的记忆中，自称司马墨的兄长呼妹妹为小兰；虎子是另一个村中男孩、后来成婚对象，不是SU-001413-P0029正在睡觉的说话男童。白绢女影由司墨子认作妹妹。',disclosure_constraint='SU-001413-P0024—P0029已给妹妹与哥哥称呼；兄长姓名随P0046自报才明示。记忆为梦道场景中所见；SU-001414-P0072—P0073对女影此前话语究竟由法术还是她自身而来未作确定。不得据呼名提前保证女影已复活、所有梦道内容均为客观纪实，亦不得回删明示兄妹关系。',notes='中文后继提案，拟承接NAME-000832而保留其历史字节；挂接ZHOR-005266与当前条目本书义。直接锚SU-001413-P0024—P0048、SU-001414-P0022—P0045、P0056—P0074。沿亲昵称呼结构，不拆成已证姓—名，不将兰花名称或别处同表层人物自动归入。待本稿独立中文C/A，未获审裁前不可当作reviewed或approved行。')
    assert all(x['name_analysis_id']!=row['name_analysis_id'] for x in names)
    new_names.append(row)
tsv('name-successors.proposed.tsv',new_names,list(names[0]))
changes=[]
for old,new in zip(name_old,new_names):
    changes.append({'file':'data/nomenclature/name-analysis.tsv','key':old['name_analysis_id'],'old_row':old,'after_acceptance_lifecycle_only':{'status':'superseded'},'preserve_substantive_text_and_original_receipt':True,'proposed_successor_row':new,'activation':'独立中文C/A后由主任务安装，实际receipt由真实链绑定；当前空receipt不是审裁。ID只核锁定输入空闲，并发冲突由主任务重新分配且重锁。'})
    item=next(x for x in items if x['item_id']==old['item_id'])
    note=item['notes']
    if old['item_id']=='NOM-003087':
        before='不确定性：高：章题先立别称，正文以贝罗与云妖融合关系证成；分身所指连续。'
        after='不确定性：章题先立别称；SU-000988-P0015提出归王林，P0018—P0027完成祭炼与主次控制；云妖与贝罗的先前关系不等于第二分身属主为贝罗。'
    else:
        before='不确定性：中：男童当面呼唤且女孩在场，人物成立；篇幅极短，是否映照王林真实旧识没有说明。'
        after='不确定性：兄妹关系及兄长自报司马墨有明文；记忆在梦道场景展开，白绢女影此次开口是法术还是她自身，SU-001414-P0072—P0073仍未确定。'
    assert note.count(before)==1
    changes.append({'file':'data/nomenclature/items.tsv','key':item['item_id'],'field':'notes','old':note,'new':note.replace(before,after),'scope':'只更新与后继中文义冲突的旧不确定性子句，其余字段不变。'})
dump('nomenclature-successors.proposed.json',{'status':'producer-proposed；未安装','source_date':'2026-10-07','formal_current_claims':[x for x in origins if x['item_id'] in {'NOM-003087','NOM-003250'}],'changes':changes,'claim_policy':'继承ZHOR-005071、ZHOR-005266的现行本书义，不改其旧字节或旧receipt；NAME后继补足结构层，不建立外源结论。','source_patch_dependency':'这两条后继使用的987/988/1413/1414锚均不在本轮14处修字中；不依赖未来四字/化灵草/苍龙等。'})

evidence={}
for path in sorted(JOB.glob('window-*.json'))+sorted((JOB/'evidence').glob('*.json')):
    for p in json.loads(path.read_text('utf-8')):
        assert p==byid[p['paragraph_id']]
        evidence[p['paragraph_id']]=p
(JOB/'source-evidence.jsonl').write_text(''.join(json.dumps(evidence[k],ensure_ascii=False)+'\n' for k in sorted(evidence)), 'utf-8')
lines=['# 逐锚完整基线／当前字面／提案载荷','', '所有全文行保留全角缩进；以下哈希为UTF-8行文不含CRLF。序号为本P点号，SU为稳定顺序，不是声明章号。精确位置另见patch-anchors.json。','']
for a in anchors:
    lines += [f"## {a['point']:02} {a['paragraph_id']}",'',f"source_line: {a['source_line']}；{a['disposition']}。",'',f"旧行哈希：`{a['baseline_line_sha256_utf8_without_eol']}`",f"新行哈希：`{a['proposed_line_sha256_utf8_without_eol']}`",'', '基线完整行（亦为当前critical完整段）：','```text',a['baseline_full_line'],'```']
    if a['edit'] is not None:
        lines += ['', '提案完整行：','```text',a['proposed_full_line'],'```','',f"实际差异：`{json.dumps(a['edit'],ensure_ascii=False)}`。"]
    lines += ['', '同一基线行没有既有补丁，没有复合段锚；无已应用全局补丁作用在该段。','']
(JOB/'source-anchors.md').write_text('\n'.join(lines)+'\n','utf-8')
payload_names=['patches.proposed.json','patch-anchors.json','issues.proposed.tsv','name-successors.proposed.tsv','nomenclature-successors.proposed.json']
dump('payload-manifest.json',{'status':'本job提案载荷集合，非正式表或已接受stage投影','files':[{'path':n,'sha256':digest((JOB/n).read_bytes())} for n in payload_names]})
print(json.dumps({'task_id':identity['thread_id'],'patch_count':len(patches),'points':len(anchors),'source_evidence_paragraphs':len(evidence),'subject_sha256':digest((JOB/'payload-manifest.json').read_bytes())},ensure_ascii=False))
