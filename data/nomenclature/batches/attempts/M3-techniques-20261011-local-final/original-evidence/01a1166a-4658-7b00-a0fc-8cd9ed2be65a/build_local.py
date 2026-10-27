"""Job-local evidence/delta assembly and bounded read-only QA; no root mutation.

This does not replace novel_pipeline or produce formal nomenclature tables.
Human-authored choices below are the local P payload, not algorithmic judgments.
Run 'prepare', 'check', then 'freeze'. A frozen job refuses all regeneration.
"""
from pathlib import Path
import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
REL = JOB.relative_to(ROOT).as_posix()
BZ = 'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03'
BL = 'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01'
CG = 'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01'
CK = 'build/cli-construction/m3-counterwalker-bead-interface-20261007-ck/job-01'
A = 'data/nomenclature/batches/attempts/M3-techniques-20261007-local-issues/adjudication.md'
TASK = '01a1166a-4658-7b00-a0fc-8cd9ed2be65a'
BIND = {
    'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
    'data/editorial/m2-chinese-nomenclature-snapshot.json': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
}
PROJECTION = 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
HANDOFFS = {
    BZ: 'A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3',
    CG: '8762E78C55E28278455D6D80978D7A603681E58974AA798CDE7FC1DA06D1383A',
    CK: '65C4C9EB85CA59B0423A9C7F5D66B7F856E7DF59B923D1433A0D9911CD9986CE',
}
RANGES = {
    119: [(20,24)], 371: [(5,14)], 374: [(9,13)], 551: [(11,16)],
    735: [(13,25)], 740: [(1,15)], 795: [(37,50)], 823: [(18,26)],
    1069: [(37,57)], 1070: [(1,8)], 1071: [(61,63)], 1072: [(5,11)],
    1073: [(1,8)], 1252: [(25,42)], 1262: [(14,18)], 1306: [(13,17)],
    1409: [(20,51)], 1455: [(9,16)], 1474: [(1,7)], 1512: [(8,31)],
    1527: [(38,50)], 1534: [(13,20)], 1572: [(18,24)], 1867: [(1,18),(37,52)],
}
R5 = [
    (232, 'the system of Five-Phase Passage Arts', 'one of the Five-Phase Passage Arts', ['SU-000119-P0022','SU-000119-P0023','SU-000119-P0024'], '真法、末支及伪土遁关系沿源；不补五员。'),
    (576, 'the Nine Cultivations of the Giant Spirit system', 'the first six stages / the last three stages', ['SU-000551-P0013','SU-000551-P0014'], '九层炼体，六层授人，不九修士。'),
    (726, 'the system of Four Great Restriction Arts', 'one of the four arts / the four arts', ['SU-000735-P0015','SU-000735-P0019'], '李元分层声源；非本书全部禁制。'),
    (921, 'the system of Nine Mysterious Transformations of the Vermilion Bird', 'the first transformation / the transformations', ['SU-001071-P0063','SU-001072-P0007','SU-001072-P0009'], '威力增长与觉醒、九封、外形变身不互换。'),
    (1223, 'the Three Seals of the Immortal Ancestor system', 'the first seal / the three seals', ['SU-001527-P0040','SU-001527-P0041','SU-001527-P0043','SU-001527-P0047','SU-001527-P0050'], '疯子记忆与传授权限的摇摆，第三印忘词，不补全传。'),
    (1361, 'the system of Three Transformations of the Seven Hues', 'the First/Second/Third Transformation of the Seven Hues', ['SU-001867-P0044','SU-001867-P0046','SU-001867-P0049','SU-001867-P0052'], '黑白灰实际渐变与魂铠限制；九枪是反事实自估。'),
    (1613, 'the Six Ways and Three Levels system', 'the six arts / the Three-Level Arts', ['SU-001262-P0016','SU-001306-P0015','SU-001306-P0017','SU-001572-P0023'], '各人物辨认／贬评；非九平级，不补未知三重成员。'),
    (1629, 'the system of Three Arts of the Heavenly Gate', 'the three arts / the Star Gate art', ['SU-001455-P0011','SU-001455-P0012','SU-001455-P0014'], '轻吟；当场星门，非三门齐出，非必通行。'),
    (1685, 'the Nine Annihilations of Heaven-Breaking system', 'the first annihilation / the Heaven, Earth, and Life Annihilations', ['SU-001409-P0026','SU-001409-P0034','SU-001409-P0042','SU-001409-P0049'], '九步一程聚势，平声与末掌；具体呼令CR-R1。'),
    (1723, 'the Three Soul-Banner Methods system', 'the three methods / one of the three methods', ['SU-000371-P0007','SU-000371-P0008','SU-000371-P0009','SU-000374-P0011'], '上位三法及各支法分层，活魂／死魂、源别不丢。'),
    (2666, 'the set of Seven Rupture Formulas', 'one formula / the remaining formula', ['SU-000795-P0039','SU-000795-P0040','SU-000795-P0043','SU-000795-P0047','SU-000795-P0049'], '七符七诀七机会源明一对一，实际第六次屈服，不七层。'),
    (2905, 'the system of Eight Methods of Immortal Restriction', 'the Fourth Method / the Third Method', ['SU-000740-P0004'], '第四环境为李元当场判断；第三蜃幻只继承bl183旧读，不冒本次重读。'),
    (3011, 'the system of Nine Supreme Dao Arts of the Immortals', 'the seventh art / the nine arts', ['SU-001534-P0015','SU-001534-P0016'], '疯子论哥哥及拒传，不能移为王林掌握。'),
    (3134, 'the system of Three Seal Formulas of Heaven, Earth, and Spirit', 'the first seal formula / the three formulas', ['SU-001069-P0038','SU-001069-P0040','SU-001069-P0042','SU-001069-P0050','SU-001069-P0052'], '天地灵题序、灵地天施展层序；四宗变体不十二同级。天式沿旧P，不冒此窗口新读。'),
]
R5_FORMS = [92,93,94,95,155,540,541]
FORM_IDS = [77,118,131,507] + R5_FORMS
NOMS = [x[0] for x in R5] + [743,1643,3172]
NINE = [
    ('一灭天','First Annihilation—Heaven!',27),
    ('二灭地','Second Annihilation—Earth!',29),
    ('三灭生','Third Annihilation—Life!',31),
    ('四灭葬亡','Fourth Annihilation—Burial and Death',42),
    ('五灭时光','Fifth Annihilation—Time',42),
    ('六灭虚无','Sixth Annihilation—the Void',42),
    ('七灭洪荒','Seventh Annihilation—the Primordial Wilds',42),
    ('八灭轮回','Eighth Annihilation—Reincarnation',42),
    ('九灭……破天','Ninth Annihilation… Break Heaven!',42),
]
NINE_LAST = 'Fourth Annihilation—Burial and Death; Fifth Annihilation—Time; Sixth Annihilation—the Void; Seventh Annihilation—the Primordial Wilds; Eighth Annihilation—Reincarnation… Ninth Annihilation… Break Heaven!'
NINE_ALL = 'Nine Annihilations of Void-Breaking—Nine Steps Annihilate Heaven!'
R6_CALL = 'Scatter Beans into Soldiers; Soul, Return to Your Place; Heaven and Earth Without Limit; I Receive the Soul and Uphold Heaven!'
R2_PREFIX = "As a descendant of the Fengmie Clan, I offer up my vitality and invoke my clan's art: seal "
R2_OBJECTS = ['all the primal power throughout this man\'s body', 'all the vitality throughout this man\'s body', 'this man\'s bodily strength']


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def filehash(p):
    return sha(p.read_bytes())


def read(path):
    return (ROOT/path).read_text(encoding='utf-8-sig')


def getjson(path):
    return json.loads(read(path))


def write(name, data):
    p = JOB/name
    assert p.parent == JOB and name not in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def identity():
    line = (JOB/'stdout.jsonl').open('rb').readline().rstrip(b'\r\n')
    event = json.loads(line)
    assert event == {'type':'thread.started','thread_id':TASK}
    return {'path':REL+'/stdout.jsonl','selector':'first line, excluding CR/LF only','sha256':sha(line),'event':event}


def verify_upstream():
    checks=[]
    for path,expected in BIND.items():
        actual=filehash(ROOT/path); assert actual==expected,(path,actual)
        checks.append({'path':path,'sha256':actual,'matches':True})
    snap=getjson('data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snap['chinese_projection_sha256']==PROJECTION
    for base,expected in HANDOFFS.items():
        path=base+'/handoff-locks.json'; assert filehash(ROOT/path)==expected,path
        h=getjson(path); assert h['frozen'] is True
        for output in h['outputs']:
            assert filehash(ROOT/output['path'])==output['sha256'],output['path']
        checks.append({'path':path,'sha256':expected,'output_locks_verified':len(h['outputs']),'literary_reading':'Only declared input-manifest scope; hashing is not reading.'})
    assert filehash(ROOT/BL/'producer.md')=='81529D7AA4A5B6E9F7928485E5697B39F1DAE17F2A0788B5AA1EE4BA5E921685'
    return checks


def source_rows():
    found=[]
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        for line in f:
            p=json.loads(line); u=int(p['source_unit_id'][3:]); n=p['ordinal']
            if any(lo<=n<=hi for lo,hi in RANGES.get(u,[])):
                assert sha(p['zh_critical'].encode('utf-8'))==p['critical_sha256']
                found.append({k:p[k] for k in ['paragraph_id','source_unit_id','ordinal','source_line','zh_critical','critical_sha256','patch_ids']})
    expected=sum(hi-lo+1 for spans in RANGES.values() for lo,hi in spans)
    assert len(found)==expected,(len(found),expected)
    return found


def field_value(file,key,field):
    rows=list(csv.DictReader(io.StringIO(read(file)),delimiter='\t'))
    keyfield=next(iter(rows[0]))
    matching=[r for r in rows if r[keyfield]==key]; assert len(matching)==1,(file,key)
    return matching[0][field]


def make_delta(did,file,old,new,reason,refs,field=None,key=None):
    text=read(file)
    if field:
        lines=text.splitlines(); names=lines[0].split('\t'); idx=names.index(field)
        candidates=[(i,s) for i,s in enumerate(lines,1) if s.split('\t')[0]==key]
        assert len(candidates)==1
        lineno,line=candidates[0]; vals=line.split('\t'); assert vals[idx]==old
        newvals=vals.copy(); newvals[idx]=new; after_line='\t'.join(newvals)
    else:
        assert text.count(old)==1,(did,'not unique')
        start=text.index(old); lineno=text[:start].count('\n')+1
        line=text.splitlines()[lineno-1]; assert old in line and '\n' not in old
        after_line=line.replace(old,new,1)
    return {'delta_id':did,'operation':'successor-overlay-only-do-not-edit-input',
        'input_path':file,'input_sha256':filehash(ROOT/file),'line':lineno,
        'selector':{'key':key,'field':field} if field else {'exact_fragment_in_line':True},
        'before_line':line,'old':old,'new':new,'after_line':after_line,
        'rationale':reason,'local_rule_refs':refs}


def build_payload(rows):
    byid={x['paragraph_id']:x for x in rows}
    ds=[]
    def fd(did,file,key,field,new,reason,refs):
        old=field_value(file,key,field)
        ds.append(make_delta(did,file,old,new,reason,refs,field,key))
    def fragment(did,file,old,new,reason,refs):
        ds.append(make_delta(did,file,old,new,reason,refs))
    for n,system,member,anchors,limit in R5:
        key=f'NOM-{n:06}'; old=field_value(BZ+'/selections.tsv',key,'choice_and_use')
        add=' 体系标题／复数成员／施用次数依局部后继CR-R5；主名不变。'
        if n==1685: add+=' 九子呼令、后六合句及破空合呼依CR-R1，平声及聚势末掌保。'
        fd(f'R5-N{n}',BZ+'/selections.tsv',key,'choice_and_use',old+add,'共享例外在现有说明字段逐行联结，不新添字段。',['CR-R5']+(['CR-R1'] if n==1685 else []))
    for n in R5_FORMS:
        key=f'FORM-{n:06}'; old=field_value(BZ+'/forms.tsv',key,'consumption')
        suffix=' 整套题名／真实成员／次数依局部后继CR-R5，不据复数中心补齐未现成员。'
        if n==540: suffix+=' 此表层Art为单数中心；内嵌Transformations不使Art变复数。'
        fd(f'R5-F{n}',BZ+'/forms.tsv',key,'consumption',old+suffix,'已有form仅附联共享语法例外。',['CR-R5'])
    old=field_value(BZ+'/forms.tsv','FORM-000131','consumption')
    fd('R1-F131',BZ+'/forms.tsv','FORM-000131','consumption',old+' 完整合呼为“'+NINE_ALL+'”；九子呼令见CR-R1，体系／子式／次数见CR-R5。','破空现形不校为破天；补完整合呼。',['CR-R1','CR-R5'])
    old=field_value(BZ+'/selections.tsv','NOM-003172','choice_and_use')
    fd('R2-N3172',BZ+'/selections.tsv','NOM-003172','choice_and_use',old+' 1512P15—17三条完整呼令依局部后继CR-R2，分别保全身元力、全身生机、肉身之力及施者祭出生机；不可截为Seal him。','上位法名不变，完整实际呼令有明确落点。',['CR-R2'])
    old=field_value(BZ+'/forms.tsv','FORM-000507','consumption')
    fd('R2-F507',BZ+'/forms.tsv','FORM-000507','consumption',old+' 法系／过程保Fengmie Clan sealing；1512三个具体封印用three Fengmie Clan seals / the three seals；完整低语呼令见CR-R2。','过程与具体实例分别消费，不新建族法。',['CR-R2'])
    for did,file,key,field,a,b in [
        ('R4-F77',BZ+'/forms.tsv','FORM-000077','consumption','823第五序列中的闭神','823五步序列中第四步闭神'),
        ('R4-N1643',BZ+'/selections.tsv','NOM-001643','choice_and_use','第二外围封命','第三外围封命'),
        ('R4-F118',BZ+'/forms.tsv','FORM-000118','consumption','不026Earth-Splitting Art','不NOM-000065 Earth-Splitting Art')]:
        old=field_value(file,key,field); assert old.count(a)==1
        fd(did,file,key,field,old.replace(a,b),'仅修确切说明／引用，保主名、表层、归属和源。',['CR-R4'])
    old=field_value(BZ+'/selections.tsv','NOM-000743','choice_and_use')
    fd('R6-N743',BZ+'/selections.tsv','NOM-000743','choice_and_use',old+' 1252P34完整口诀依局部后继CR-R6；容纳〔魂〕／奉天分受事，单魂归位融合照邻文，不把本次当普通撒兵。','明确既有未决用法落点，不改主名。',['CR-R6'])
    old_m=next(x for x in read(BZ+'/producer.md').splitlines() if x.startswith('- M（修法体系）'))
    new_m=old_m.replace('声音让末尾Method或Way承节拍，长名后可this method','声音仅在全名确有Method或Way尾词时让其承节拍，其余按实际名词中心；长名后可this method')
    new_m=new_m.replace('形态全名固定单数、修炼次数用attempts/stages，不复数复制传承','形态按局部后继CR-R5分整套体系题名、复数成员及施用次数：明确system/set承整体单数，真实成员按arts/methods/seals/stages/transformations等计数，施用用uses/attempts等；stages只指实际层次，不作施用次数，不复数复制传承')
    assert new_m!=old_m
    fragment('R5-M-profile',BZ+'/producer.md',old_m,new_m,'限定标题数与真实成员数，并消除stages当次数及虚补尾词。',['CR-R5'])
    fragment('R1-bl305',BL+'/producer.md',
        '破天九灭／破空九灭1409 **Nine Annihilations of Heaven-Breaking / Nine Annihilations of Void-Breaking**暂表层不同，九步灭天 **Nine Steps Annihilate Heaven**按实际几步需邻文；',
        '破天九灭／破空九灭1409沿bz明确主选保 **Nine Annihilations of Heaven-Breaking / Nine Annihilations of Void-Breaking**；本局部P的CR-R1已给九个子呼令、P42后六合句及P49合呼 **'+NINE_ALL+'**，九步聚势及平静声态照1409P26—49，不再留下“几步待核”；',
        '只补九灭实际呼令消费，不覆盖同一行后续香火／一叶术。',['CR-R1'])
    fragment('R2-bl331',BL+'/producer.md',
        '封灭族封印1512三份封各力量使失漂浮，source“封命族”呼语不自动新族／新术，中文受控forms先核；',
        '封灭族封印1512三封分别封全身元力、全身生机、肉身之力；P15—17完整低语呼令按本局部P的CR-R2，保施者后人身份、祭出自身生机、调用族术与末令。source“封命族”呼语不自动新族／新术，中文表层不校改；',
        '补完整呼令的精确后继，保持同一行其余术与旧表层事实。',['CR-R2'])
    fragment('R6-bl273',BL+'/producer.md',
        '撒豆成兵口诀暂 **Scatter Beans into Soldiers; Souls, Return to Your Places; Heaven and Earth Without Limit, Receive and Uphold Heaven!**需邻文容纳奉天句法核，口诀是此时少有说出非全书每次需诵。',
        '撒豆成兵1252P34口诀在本局部P明确为 **'+R6_CALL+'**；CR-R6将容纳的当地施者明为I即王林、受事明为单魂，奉天另有宾语Heaven并保抽象意象，压缩及损失详本局部P；魂归融合过程与仿佛元神归位照邻文，口诀是此时少有说出非全书每次需诵。',
        '消除有待核的具体句法，不触同一行逆行历史暂案和其他术。',['CR-R6'])
    old=next(x for x in read(BZ+'/use-rules.md').splitlines() if x.startswith('2. 命令式名'))
    new=old+'\n\n局部后继CR-R1（1409九灭）、CR-R2（1512三封）、CR-R6（1252撒豆口诀）已有完整呼令，按 '+REL+'/producer.md 及同锁usage-map.json消费；CR-R5为14个复数中心体系及其相关forms的共享例外。本联结只覆盖这些实际用法，不将邻文译成章译或改其它根。'
    fragment('local-call-routing',BZ+'/use-rules.md',old,new,'使完整呼令及共享语法在旧共同消费入口有可见指向。',['CR-R1','CR-R2','CR-R5','CR-R6'])
    calls=[]
    for n,(zh,en,p) in enumerate(NINE,1):
        calls.append({'component':n,'zh':zh,'english':en,'anchor':f'SU-001409-P{p:04}','unit':'navigation component, not necessarily a separate utterance'})
    utterances=[]
    for n in range(3):
        zh,en,p=NINE[n]; utterances.append({'use_id':f'R1-U{n+1}','anchor':f'SU-001409-P{p:04}','zh_quote':zh+'！','english':en})
    utterances.extend([
        {'use_id':'R1-U4','anchor':'SU-001409-P0042','zh_quote':'四灭葬亡、五灭时光，六灭虚无，七灭洪荒，八灭轮回……九灭……破天！','english':NINE_LAST},
        {'use_id':'R1-U5','anchor':'SU-001409-P0049','zh_quote':'破空九灭，九步灭天！','english':NINE_ALL}])
    three=[]
    for i,obj in enumerate(R2_OBJECTS,15):
        anchor=f'SU-001512-P{i:04}'
        quote=byid[anchor]['zh_critical'].strip().strip('“”')
        three.append({'use_id':f'R2-U{i-14}','anchor':anchor,'zh_quote':quote,'english':R2_PREFIX+obj+'! Seal!',
            'speaker':'该句对应的一位紫袍封灭族后人；不补姓名','recipient':'王林','cost':'该施者自身生机；非王林代付',
            'voice_timing':'三人急速低语，三道声音／封印同时出现；表行不排成三次轮唱','effect_boundary':'具体受封、衰老及古神体力变化见1512P25—29；不推王林当场死或咒代价独自致施者死亡'})
    grammar=[]
    for n,system,member,anchors,limit in R5:
        key=f'NOM-{n:06}'
        grammar.append({'item_id':key,'english_main_unchanged':field_value(BZ+'/selections.tsv',key,'english_main'),
            'system_phrase':system,'member_phrase':member,'direct_recheck_anchors':anchors,'limits':limit,
            'coverage':'All true uses already judged in locked bz→bl effective P; this local rule changes only grammar layer, not their identity/status/conditions. These direct anchors are bounded checks, not the full-use census.'})
    usage={'producer_task_id':TASK,'status':'new-P-proposal-not-accepted','rule_document':REL+'/producer.md',
        'R1':{'item_id':'NOM-001685','form_id':'FORM-000131','components':calls,'utterances':utterances,
            'narrative_member_reference':{'anchor':'SU-001409-P0034','zh':'灭天灭地灭生三术','english':'the Heaven, Earth, and Life Annihilations'},
            'conditions':'平声，原停顿；九步后聚影于末掌；虚像／真假不由名实化；第四无复活承诺，第七无洪灾；成员非九次独立指击。'},
        'R2':{'item_id':'NOM-003172','utterances':three,'form_id':'FORM-000507','instance_english':'three Fengmie Clan seals / the three seals'},
        'R4':{'anchors':['SU-000823-P0020','SU-000823-P0023','SU-000823-P0024','SU-001474-P0002','SU-001474-P0003','SU-001474-P0004','SU-001572-P0020'],'delta_ids':['R4-F77','R4-N1643','R4-F118']},
        'R5':{'shared_rule':'CR-R5','items':grammar,'linked_forms':[f'FORM-{n:06}' for n in R5_FORMS+[131]],'all_use_authority':'Effective locked P retains all actual source judgments; no automatic positive treatment of raw matches.'},
        'R6':{'item_id':'NOM-000743','utterances':[{'use_id':'R6-U1','anchor':'SU-001252-P0034','zh_quote':'撒豆成兵，魂魄归位，天地无极，容纳奉天！','english':R6_CALL}],
            'syntax':'〔吾〕容纳〔天运子之魂〕／奉天；I明指发话者王林；Receive the Soul与Uphold Heaven各自宾语，同受I支配。末句为施者宣言，不把第二分句Soul呼语主语贯穿成魂接纳另一魂，宣言不认证成功。',
            'conditions':'当地单魂融入王林；好似元神归位的比况不升级永久实体；先显魂再穿入、同向坐下、融合，照P33—40；不把心神内稍后的低吼前移给咒语。',
            'compression_loss':'明补I及Soul牺牲尾句四字未明主宾语的开放度；仅本处有效。进入／融合过程留给邻文；Heaven仍抽象奉天意象，无吞纳天体、天命或皇诏新断。'},
        'R3_inherited_interface':{'path':CK+'/handoff-locks.json','sha256':HANDOFFS[CK],'accepted':False,'new_review':'Dispatched to cq/job-01 per host; no cq content consumed or C result claimed.','own_deltas':False},
        'unchanged_interfaces':['鬼魂幻人cp另链','元神文化包另链','源字/化灵草/苍龙未安装','其余有效bz/bl命名及声源条件'],
        'not_chapter_translation':True,'no_new_registered_ids':True}
    delta={'producer_task_id':TASK,'status':'new-P-proposal-not-accepted','rule_document':REL+'/producer.md','application':'Exact successor representation only. Input bytes remain immutable; main task installs only after real new C and eligible A.',
        'deltas':ds,'R3_composition':{'inherited_exact_deltas':CK+'/exact-deltas.json','sha256':filehash(ROOT/CK/'exact-deltas.json'),'accepted':False},
        'historical_records_untouched':[CG+'/counter-review.md',CG+'/item-review.tsv',CG+'/form-review.tsv',CG+'/surface-review.tsv'],
        'formal_fields_created':False}
    return delta,usage


def prepare():
    upstream=verify_upstream(); ident=identity(); rows=source_rows()
    ds,usage=build_payload(rows)
    scopes={
        'AGENTS.md':'Full direct reading.', 'data/governance/schema.md':'Full direct reading.',
        A:'Full direct reading of the dispatched current root A only.',
        'build/zh-critical.txt':'Hash binding only; actual critical paragraph reading through locked generated manifest.',
        'build/manifests/paragraphs.jsonl':'Direct reading only of enumerated windows; extraction/parse is not full-book reading.',
        'data/editorial/m2-chinese-nomenclature-snapshot.json':'Exact file hash and source/projection binding fields; existing M2 conclusions inherited.',
        'data/nomenclature/items.tsv':'Mechanical current-input protection only.',
        'data/nomenclature/forms.tsv':'Mechanical current-input protection only.',
        BZ+'/producer.md':'Full direct reading.',BZ+'/use-rules.md':'Full direct reading.',
        BZ+'/n2-sources.md':'Full direct reading of local inherited source record; no new external access.',
        BZ+'/resume-input-locks.json':'Full manifest read/parse, not its entire inherited literary corpus.',
        BZ+'/selections.tsv':'Direct reading of 17 target rows and NOM-000065 locator; whole-file hash/parse only elsewhere.',
        BZ+'/forms.tsv':'Direct reading of 11 target form rows; whole-file hash/parse only elsewhere.',
        BZ+'/discovered-surfaces.tsv':'Targeted locating search and direct reading of 闭念 row; no whole-table literary reading claimed.',
        BL+'/producer.md':'Direct relevant lines: 39,79,99,143,147,181,183,239,265–280,299–310,317,331,337,411,463,479,501,505,519,523,535,538,555,560–570,571; only bounded/re-displayed complete lines relied on. Other full-reading judgments inherited from locked bz→bl.',
        BL+'/n2-sources.md':'Full direct local record reading; original author/access date and full-text/index/failed tiers retained. No external pages newly visited.',
        CG+'/counter-review.md':'Full direct reading, including all R1–R6 and stated limits; not C of this new P.',
        CG+'/item-review.tsv':'Direct reading of 17 target rows; other rows inherited only.',
        CG+'/form-review.tsv':'Direct reading of 11 target rows; other rows inherited only.',
        CG+'/surface-review.tsv':'Direct reading of 闭念 row only.',
        CK+'/producer.md':'Full direct reading; R3 only inherited as pending new P interface.',
        CK+'/exact-deltas.json':'Full direct reading/parse of six deltas; byte-disjoint composition checked, no new R3 proposal.',
    }
    for base in HANDOFFS: scopes[base+'/handoff-locks.json']='Full handoff read/parse; every listed output hash checked, not all listed content read.'
    inputs=[{'path':p,'sha256':filehash(ROOT/p),'read_scope':v} for p,v in scopes.items()]
    manifest={'producer_task_id':TASK,'stage':'M3','created_at':datetime.now(timezone.utc).isoformat(),'inputs':inputs,
        'identity':ident,'host_entry':'Used supplied 当前执行入口 verbatim; continuation history not re-read.',
        'host_dispatch':{'path':REL+'/prompt.txt','sha256':filehash(JOB/'prompt.txt'),'read_scope':'Host supplied dispatch content; never rewritten.'},
        'source_binding':BIND,'chinese_projection_inherited':PROJECTION,'upstream_lock_checks':upstream,
        'direct_source_windows':{f'SU-{k:06}':v for k,v in RANGES.items()},'direct_source_count':len(rows),
        'not_all_direct_rows_support_findings':'1867P1–18 and some adjacent context were locating/scene context only; 1867P37–52 support R5.',
        'inherited_full_use_scope':'Valid undisputed bz→bl literary reasoning and real-use mappings, attributed to original tasks; no re-reading claim and no all-exclusions certification.',
        'external_access':{'new':False,'original_dates':'2026-10-07 preserved as in bl/bz n2-sources; does not relabel visits as current task','tiers':'Original direct-text / index / unsuccessful tiers unchanged'},
        'runtime_metadata_limit':'cg first-line identity digests are not whole-log hashes. Its host request backfill discrepancy is preserved as root-A historical metadata, not repaired. This job locks only its first identity line, never mutable whole stdout/request.',
        'excluded_in_flight':'No cq/cp/cultural in-flight text consumed.'}
    write('identity-evidence.json',ident); write('input-manifest.json',manifest)
    write('source-evidence.json',{'producer_task_id':TASK,'source_binding':BIND,'read_scope':'Only enumerated directly read windows; source excerpts, not translation.','paragraphs':rows})
    write('exact-deltas.json',ds); write('usage-map.json',usage)
    print(json.dumps({'prepared':True,'paragraphs':len(rows),'deltas':len(ds['deltas']),'identity':TASK},ensure_ascii=False))


def check():
    upstream=verify_upstream(); assert identity()==json.loads((JOB/'identity-evidence.json').read_text(encoding='utf-8'))
    manifest=json.loads((JOB/'input-manifest.json').read_text(encoding='utf-8'))
    for f in manifest['inputs']: assert filehash(ROOT/f['path'])==f['sha256'],f['path']
    assert filehash(JOB/'prompt.txt')==manifest['host_dispatch']['sha256']
    rows=source_rows(); ev=json.loads((JOB/'source-evidence.json').read_text(encoding='utf-8')); assert rows==ev['paragraphs']
    expected_ds,expected_usage=build_payload(rows)
    ds=json.loads((JOB/'exact-deltas.json').read_text(encoding='utf-8')); usage=json.loads((JOB/'usage-map.json').read_text(encoding='utf-8'))
    assert ds==expected_ds and usage==expected_usage
    before={}; after={}; positions={}; checks=[]
    for d in ds['deltas']:
        file=d['input_path']; text=read(file); lineno=d['line']; line=text.splitlines()[lineno-1]
        assert line==d['before_line']
        if 'field' in d['selector']:
            selector=d['selector']; names=text.splitlines()[0].split('\t'); index=names.index(selector['field'])
            a=line.split('\t'); b=d['after_line'].split('\t')
            assert len(a)==len(b) and all(x==y for i,(x,y) in enumerate(zip(a,b)) if i!=index)
            assert a[index]==d['old'] and b[index]==d['new']
        else:
            assert line.count(d['old'])==1 and line.replace(d['old'],d['new'],1)==d['after_line']
        assert text.count(d['before_line'])==1
        start=text.index(d['before_line']); end=start+len(d['before_line'])
        assert all(end<=lo or start>=hi for lo,hi in positions.setdefault(file,[])),('overlap',d['delta_id'])
        positions[file].append((start,end)); before[file]=text
        after.setdefault(file,text); assert after[file].count(d['before_line'])==1
        after[file]=after[file].replace(d['before_line'],d['after_line'],1)
        checks.append({'delta_id':d['delta_id'],'exact_field_or_fragment':True,'untouched_other_fields':True})
    # Existing CK delta old/new spans must survive this overlay without conflict.
    ck=getjson(CK+'/exact-deltas.json'); overlap_files=[]
    for d in ck['deltas']:
        file=d['input_path']
        if file not in after: continue
        assert after[file].count(d['before'])==1,('ck conflict',d['delta_id'])
        left=after[file].replace(d['before'],d['after'],1)
        right=read(file).replace(d['before'],d['after'],1)
        for own in [x for x in ds['deltas'] if x['input_path']==file]:
            # CK can alter a different line in this file; none of our before lines may be consumed.
            assert right.count(own['before_line'])==1
            right=right.replace(own['before_line'],own['after_line'],1)
        assert left==right
        overlap_files.append({'ck_delta':d['delta_id'],'path':file,'commutes':True})
    byid={r['paragraph_id']:r for r in rows}
    allcalls=usage['R1']['utterances']+usage['R2']['utterances']+usage['R6']['utterances']
    producer=(JOB/'producer.md').read_text(encoding='utf-8')
    for call in allcalls:
        assert call['zh_quote'] in byid[call['anchor']]['zh_critical'],call['use_id']
        assert call['english'] in producer,call['use_id']
    for component in usage['R1']['components']:
        assert component['zh'] in byid[component['anchor']]['zh_critical']
        assert component['english'] in producer
    for row in usage['R5']['items']:
        assert row['system_phrase'] in producer and row['member_phrase'] in producer,row['item_id']
        for a in row['direct_recheck_anchors']: assert a in byid
    assert len(usage['R5']['items'])==14
    assert len(usage['R1']['components'])==9 and len(usage['R1']['utterances'])==5
    assert len(usage['R2']['utterances'])==3 and len(usage['R6']['utterances'])==1
    assert {d['selector'].get('field') for d in ds['deltas'] if 'field' in d['selector']}=={'choice_and_use','consumption'}
    for file,oldtext in before.items(): assert read(file)==oldtext
    output={'producer_task_id':TASK,'status':'bounded-mechanical-checks-pass','checked_at':datetime.now(timezone.utc).isoformat(),
        'inputs_rehashed':len(manifest['inputs']),'upstream_lock_checks':upstream,
        'identity_first_line_only':True,'critical_paragraphs_checked':len(rows),'exact_deltas_checked':checks,
        'ck_composition_check':overlap_files,'R3_new_P_status':'unaccepted interface; no new C result claimed',
        'covered_payload_counts':{'R1_components':9,'R1_actual_utterances':5,'R2_full_utterances':3,'R4_exact_fields':3,'R5_items':14,'R5_linked_forms_including_131':8,'R6_full_formula':1},
        'input_unchanged_through_job_generation':True,'all_calls_present_in_source_and_readable_dossier':True,
        'new_formal_ids_or_columns':False,'formal_subject_or_receipts_signed':False,
        'limitations':['Read-only checks against existing generated critical text; no root pipeline write or formal installation.','Hashes/coverage are mechanical, not independent bilingual review or acceptance.','No claim of re-reading all 445 items, full book, old all-exclusions or external websites.','Chinese projection verified only as the field in the hash-locked M2 snapshot, not recomputed.','cg mutable runtime metadata is not a frozen literary payload; old locks remain unchanged.']}
    write('qa-report.json',output)
    print(json.dumps({'QA':'PASS','deltas':len(checks),'paragraphs':len(rows),'ck_commuting_deltas':len(overlap_files)},ensure_ascii=False))


def freeze():
    check()
    names=['producer.md','exact-deltas.json','usage-map.json','source-evidence.json','input-manifest.json','identity-evidence.json','qa-report.json','build_local.py']
    outputs=[{'path':REL+'/'+name,'sha256':filehash(JOB/name),'bytes':(JOB/name).stat().st_size} for name in names]
    h={'artifact_type':'bounded-literary-producer-handoff','producer_task_id':TASK,'role':'producer','stage':'M3','status':'completed','frozen':True,'accepted':False,
        'frozen_at':datetime.now(timezone.utc).isoformat(),'path_base':ROOT.as_posix(),'identity_evidence':identity(),
        'canonical_input_manifest':next(x for x in outputs if x['path'].endswith('/input-manifest.json')),
        'source_binding':BIND,'chinese_projection_inherited':PROJECTION,
        'scope':{'repairs':['R1','R2','R4','R5','R6'],'R3':'ck frozen new P inherited as unaccepted interface; no new C consumed','item_ids':[f'NOM-{n:06}' for n in sorted(set(NOMS+[1590,1658]))],
            'change_limit':'17 selection-choice fields, 11 form-consumption fields, one shared M profile and three local old-P fragments plus one routing paragraph; no names changed, no new formal fields.'},
        'root_adjudication_input':{'path':A,'sha256':filehash(ROOT/A)},
        'parent_literary_chain':{'direct_P':{'path':BZ+'/handoff-locks.json','sha256':HANDOFFS[BZ]},'old_C':{'path':CG+'/handoff-locks.json','sha256':HANDOFFS[CG]},'R3_interface':{'path':CK+'/handoff-locks.json','sha256':HANDOFFS[CK],'accepted':False}},
        'outputs':outputs,'effective_order':['Only the exact CR successor fields/fragments and usage-map calls','CK R3 interface only, still unaccepted and independently governed','All undisputed locked bz→bl choices/actual-use reasoning with original attribution'],
        'formal_subject_signed':False,'formal_receipt_written':False,
        'required_next':'New real distinct independent bilingual C of these exact bytes; eligible A reads the locked new chain and records explicit disposition. Main task alone installs and runs formal M3 QA.',
        'stop':'Frozen. No further editing by this helper. No M4/TP5, chapter/pilot/full translation, publishing or push.',
        'self_hash':'Not embedded; reported after writing actual handoff bytes.'}
    write('handoff-locks.json',h)
    print(json.dumps({'frozen':True,'producer_task_id':TASK,'handoff_sha256':filehash(JOB/'handoff-locks.json'),'outputs':len(outputs)},ensure_ascii=False))


if __name__=='__main__':
    assert JOB==Path('./build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-01').resolve()
    assert not (JOB/'handoff-locks.json').exists(),'Frozen job: no regeneration or changes permitted.'
    mode=sys.argv[1] if len(sys.argv)>1 else 'check'
    {'prepare':prepare,'check':check,'freeze':freeze}[mode]()
