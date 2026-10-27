"""Assemble this P's explicit literary decisions; no corpus/table/receipt writes."""
import collections
import hashlib
import json
import pathlib
import re

JOB = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path('.')
TASK = '01a129ab-2e6b-7341-8a82-d662ff7a9061'
SOURCE = 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
PARAS = '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07'
AH = 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02'
BS = 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02'
BX = 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02'
CB = 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02'
ZH = 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-01'
ORG = 'data/nomenclature/batches/attempts/M3-organizations-20261007-complete'
TA = 'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final'
ZA = 'data/nomenclature/batches/attempts/M3-organizations-20261007-chinese-final'

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(rel): return (ROOT/rel).read_text(encoding='utf-8-sig')
def obj(rel): return json.loads(read(rel))
def save(name, value):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen; do not regenerate.'
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def file_binding(rel): return {'path':rel,'sha256':sha((ROOT/rel).read_bytes()),'bytes':(ROOT/rel).stat().st_size}

def main():
    assert json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline()) == {'type':'thread.started','thread_id':TASK}
    expected = {z['path']:z['sha256'] for z in obj(TA+'/input-locks.json')['locks']}
    expected.update({TA+'/adjudication.md':'7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6',
                     ORG+'/adjudication.md':'FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16',
                     ORG+'/producer.md':'81072DA9948F150FD00C39D6E11B6745AB5DFF88DFE95E61FFE2C9573A01A372',
                     ORG+'/use-review.md':'29E34003094A4E31973C931D06D82177BEA401913D250ECAE98BE63E5DA8C104',
                     ORG+'/counter-review.md':'C0054B4587C3DF26C602986E707F4FD2937838323C4CAAB1E2A497FA9E7F8C8F',
                     ZH+'/patch-proposals.json':'A2C1A92D266AE8E122209CF6EEC21D72E848E5C9BBAB36BD2EA409BAC0E586AD'})
    expected['AGENTS.md']='BEEA3016B68396553EC7D3CEB39D5FDA505FA161B55B8870304EDF337D9D2D80'
    org_p_handoff='build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/handoff-locks.json'
    org_c_handoff='build/cli-construction/m3-organizations-counter-20261007-bm/job-01/handoff-locks.json'
    expected[org_p_handoff]='9DF851EB73F5F78C2283EFF3BB77B82D920C97F01918EA2AB0A47140073327E8'
    expected[org_c_handoff]='05C195232C1BAC0F301ADFDA49FD6DA206E4EBEA42C77D56D6E0FE44AB0E2BDC'
    # Confirm archive copies against their actual producer/reviewer handoff, not only current bytes.
    def lock_rows(x):
        if isinstance(x,dict):
            if 'path' in x and 'sha256' in x: yield x
            for v in x.values(): yield from lock_rows(v)
        elif isinstance(x,list):
            for v in x: yield from lock_rows(v)
    for manifest in [org_p_handoff,org_c_handoff,TA+'/handoff-locks.json']:
        for row in lock_rows(obj(manifest)):
            basename=pathlib.PurePosixPath(row['path'].replace('\\','/')).name
            archive=(TA if manifest.startswith(TA) else ORG)+'/'+basename
            if archive in {TA+'/interface-dispositions.md',TA+'/item-adjudication.tsv',ORG+'/item-opinions.tsv',ORG+'/group-opinions.md',ORG+'/use-decisions.tsv'}:
                expected[archive]=row['sha256']
    paths = ['AGENTS.md','data/governance/schema.md','build/zh-critical.txt','build/manifests/paragraphs.jsonl',
             'build/manifests/source-units.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json',
             'data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/nomenclature/name-analysis.tsv',
             AY+'/producer.md',AH+'/producer.md',BS+'/counter-review.md',BS+'/item-review.tsv',BS+'/handoff-locks.json',
             BX+'/producer.md',BX+'/precise-delta.json',BX+'/title-inventory.json',BX+'/handoff-locks.json',
             CB+'/counter-review.md',CB+'/handoff-locks.json',TA+'/adjudication.md',TA+'/interface-dispositions.md',
             TA+'/item-adjudication.tsv',TA+'/input-locks.json',TA+'/handoff-locks.json',
             ORG+'/producer.md',ORG+'/use-review.md',ORG+'/use-decisions.tsv',ORG+'/counter-review.md',
             ORG+'/group-opinions.md',ORG+'/item-opinions.tsv',ORG+'/adjudication.md',ZA+'/adjudication.md',
             ZH+'/patch-proposals.json',org_p_handoff,org_c_handoff]
    locks=[]
    for p in paths:
        b=file_binding(p)
        if p in expected:
            assert b['sha256']==expected[p],p
            b['expected_sha256']=expected[p]
        locks.append(b)
    save('input-locks.json',{'producer_task_id':TASK,'locks':locks,
         'identity_evidence':{'path':str((JOB/'stdout.jsonl').relative_to(ROOT)).replace('\\','/'),'selector':'first JSON line; thread.started.thread_id','value':TASK},
         'policy_version_event':{'path':'AGENTS.md','initial_read_sha256':'B4B7989FB8779EFD3008A0B6DFD43093FEB78C8E7F6A5B01F3CF648EC6D4DB8E',
             'subsequent_read_sha256':'BEEA3016B68396553EC7D3CEB39D5FDA505FA161B55B8870304EDF337D9D2D80',
             'finding':'第一次有限QA发现本任务期间AGENTS调度条款变化；新全文已读。10—12活跃helper、上限16、单一最终装配者等调度修订不扩大本job，未改变文学/source锁；保旧政策锁历史，不改上游manifest。'},
         'note':'文件锁定不等于全文阅读。局部阅读范围见reading-scope.md；不继承owner身份，不锁宿主继续增长的日志全文。'})
    ay_lines=read(AY+'/producer.md').splitlines()
    old_head=ay_lines[186]
    bx_op=obj(BX+'/precise-delta.json')['operations'][12]
    assert bx_op['old']==ay_lines[326]
    old_ancestor=bx_op['new']
    new_head='|NOM-001370 道魔宗主|leader of the Daomo School|完整称名the leader of the Daomo School；组织有效链已用the head of the Daomo School、the school head，照其叙述/领属用途承继。正式人前短呼Sect Leader保原字节，不凭School改通用职称。原the Dao-Demon Sect Leader完整串由the leader of the Daomo School接续；题名仅称名片段Leader of the Daomo School。道魔宗宗主与道魔宗主同属本衔，持有人本名不补；1370与1386不并人/职/等级。1906肉身崩溃、其后元神被吞噬炼化按原声源；1911P53须由已裁宗主→老祖窄修承接至1386，未安装前仍锁B571旧字，不据旧表层复活宗主。全部具体用法及未改短形见本job use-dispositions.jsonl与combinations.json；本接续仅P，待独立C及适格A。|'
    new_ancestor="|NOM-001386 道魔宗天尊老祖|Heavenly Venerable Ancestor of the Daomo School|完整双衔只在源完整称名，正文the Heavenly Venerable Ancestor of the Daomo School，领属次序the Daomo School's Heavenly Venerable Ancestor。源短老祖the Ancestor保；原the sect's Ancestor在本对象组织回指中接the school's Ancestor，已有组织叙述the school's patriarch保原用途，不把两者立成不同人。源道魔宗老祖不补天尊，可用the Ancestor of the Daomo School；已裁1900组织叙述patriarch另保。宗主1370与本祖不同人/职；天尊为此人的修为称头，不是全宗职级，Ancestor不证始创或血祖。1911P53候选道魔宗老祖只给短祖衔，依已裁窄修和未来实际source重绑定，不添Heavenly Venerable。1907绿魔宗及1910/1912天族原疑形保编辑限制，见逐锚处分，不暗校中文、不以Daomo主名替其未决成分。组合仅本P接续，未获C/A。|"
    operations=[
        {'item_id':'NOM-001370','source':file_binding(AY+'/producer.md'),'selector':{'line_1_based':187},'old':old_head,'new':new_head,'reason':'旧机构专名接既裁Daomo School；head/leader与通用短呼的原用途保留。'},
        {'item_id':'NOM-001386','source':file_binding(BX+'/precise-delta.json'),'selector':{'json_pointer':'/operations/12/new'},'old':old_ancestor,'new':new_ancestor,'reason':'以已裁Heavenly Venerable为当前有效起点，仅接机构根及相应短式/消费说明，不从AY的Celestial旧行回退。'},
        {'item_id':'NOM-001386','source':file_binding(BX+'/title-inventory.json'),'selector':{'json_pointer':'/12/new_main'},'old':obj(BX+'/title-inventory.json')[12]['new_main'],'new':'Heavenly Venerable Ancestor of the Daomo School','reason':'有效主选镜像的后继；/12/old_main仍是历史定位，禁止覆盖。'}]
    for op in operations:
        op['old_value_sha256']=sha(op['old'].encode())
        op['new_value_sha256']=sha(op['new'].encode())
        op['action']='successor-only; never edit the locked input'
    combos=[
      ('NOM-001370','main','leader of the Dao-Demon Sect','leader of the Daomo School','主选词条；具体定指正文加the。'),
      ('NOM-001370','full definite','the Dao-Demon Sect Leader','the leader of the Daomo School','保leader职义，机构专根完整。'),
      ('NOM-001370','narrative head','the head of the Daomo School','the head of the Daomo School','组织P use-review:273已经如此；明确无改字承继，不冒本P创作。'),
      ('NOM-001370','narrative short','the school head','the school head','同上；本地所指建立后可用。'),
      ('NOM-001370','address','Sect Leader','Sect Leader','AY187与AH268既审通用呼衔；1880P59/60，不把两呼语并一次。'),
      ('NOM-001370','possessive explicit','the Dao-Demon Sect Leader\'s','the Daomo School\'s leader\'s','旧式的规则展开，非伪称旧稿有这一独立字段；核心仍指一个人。'),
      ('NOM-001370','possessive narrative','the Daomo School\'s head\'s','the Daomo School\'s head\'s','已有head路线的属格规则，源元神、身体等位于称名之外；不在本P译这些文化词。'),
      ('NOM-001370','will construction','the will of the Daomo School\'s head','the will of the Daomo School\'s head','组织P use-review:261实字承继；不改为全宗意志。'),
      ('NOM-001370','descendant construction','a direct descendant of the Daomo School\'s head','a direct descendant of the Daomo School\'s head','组织P use-review:293实字承继，1848P34同时有长老任职与亲缘。'),
      ('NOM-001386','main','Heavenly Venerable Ancestor of the Dao-Demon Sect','Heavenly Venerable Ancestor of the Daomo School','BX /operations/12/new为有效旧值，保天尊/老祖双层。'),
      ('NOM-001386','full definite','the Heavenly Venerable Ancestor of the Dao-Demon Sect','the Heavenly Venerable Ancestor of the Daomo School','明确单人，长称不删Heavenly Venerable或Ancestor。'),
      ('NOM-001386','school possessive order','the Dao-Demon Sect\'s Heavenly Venerable Ancestor','the Daomo School\'s Heavenly Venerable Ancestor','句法等价组合，待本次C/A；不是学校整体为天尊。'),
      ('NOM-001386','person possessive','the Dao-Demon Sect\'s Heavenly Venerable Ancestor\'s','the Daomo School\'s Heavenly Venerable Ancestor\'s','所属个人的谓语/物不移给全宗；长双属格也可用of短语重组外围。'),
      ('NOM-001386','ancestor without rank','the Ancestor of the Dao-Demon Sect','the Ancestor of the Daomo School','源道魔宗老祖/道魔宗的老祖不补天尊；1911后继亦如此。'),
      ('NOM-001386','school contextual short','the sect\'s Ancestor','the school\'s Ancestor','只在本对象相应机构回指，非全书sect→school。'),
      ('NOM-001386','bare honorific','the Ancestor','the Ancestor','AY327无改字承继；不反向扩称。'),
      ('NOM-001386','narrative patriarch','the school\'s patriarch','the school\'s patriarch','组织P use-review:263已有的角色叙述，非另设职位或强证男性血祖。'),
      ('NOM-001386','rank plus ancestor short','Heavenly Venerable Ancestor','Heavenly Venerable Ancestor','BX改头后的省机构形不再改字；不把附近泛天尊一律绑此人。')]
    save('combinations.json',{'producer_task_id':TASK,'status':'proposed-successor-awaiting-C-A','source_sha256':SOURCE,
       'note':'old为已锁主选的实字或明确标注的句法规则展开；确切可比较的输入字段仅precise-delta.operations。各组合用途有别，不是互相竞争的新主名。',
       'combinations':[dict(item_id=a,use=b,old=c,new=d,decision='inherit-unchanged' if c==d else 'propose-successor',reason=e) for a,b,c,d,e in combos]})
    ps=[json.loads(s) for s in (JOB/'source-windows.jsonl').open(encoding='utf-8')]
    pat=re.compile(r'道魔宗(?:的|那位)?(?:天尊老祖|天族老祖|天尊老者|宗主|宗族|老祖)|道魔宗主|绿魔宗的天尊老祖|天尊老祖|老祖|宗主|本宗')
    bare_head={'1850:49','1850:63','1853:26','1880:59','1880:60','1881:19','1881:45','1882:4','1900:20','1901:36','1901:39','1901:40'}
    bare_ancestor={'1900:20','1900:22','1900:23','1900:24','1901:29','1903:42','1903:43','1904:57','1905:3','1905:4','1905:8','1905:41','1905:44','1906:33','1909:4'}
    uses=[]
    for p in ps:
        t=p['zh_critical']; u=int(p['source_unit_id'][3:]);n=p['ordinal']; key=f'{u}:{n}'
        for m in pat.finditer(t):
            surface=m.group(); item=None; english=None; rule=''; disposition=''; predecessor=None
            if surface=='绿魔宗的天尊老祖':
                rule='源绿魔宗疑形：继承AY327/231限制；不把绿魔宗裸替Daomo School，不新建另一老祖或组织，也不拟完整英语。';disposition='inherit-bounded-unresolved';item='NOM-001386'
            elif '天族' in surface:
                rule='机构子span道魔宗可绑定既裁Daomo School；天族老祖源形保未决，不伪造天族→天尊补丁、不把完整组合说成已定英语。';disposition='inherit-bounded-unresolved';item='NOM-001386'
            elif key=='1911:53' and surface=='道魔宗宗主':
                english='the Ancestor of the Daomo School';item='NOM-001386';disposition='propose-source-dependent-successor'
                rule='只在已裁PATCH-M3-ORG-ZH-001911-0053被主任务安装并对实际新source重绑定后消费；当前B571表层仍宗主。候选仅道魔宗老祖，不添天尊，不复活1370。'
            elif surface=='道魔宗宗族':
                english='the head of the Daomo School';item='NOM-001370';disposition='inherit-interpretation-and-bind-source-successor'
                rule='组织P/C已支持单人head解释；中文A仅族→主。当前保B571疑字及解释责任，正式新源依PATCH-M3-ORG-ZH-001906-0028安装后重绑定。'
            elif (surface.startswith('道魔') and surface.endswith('宗主')) or surface=='道魔宗主':
                item='NOM-001370';english='the head of the Daomo School';disposition='inherit-organizations-narrative-combination'
                rule='完整单人职衔；组织P use-review:273已给head长式，称谓主选leader作同职不同句法；不改外层指示、时间、侮骂或所有格。'
                if key in {'1906:47','1906:51'}:
                    english='leader of the Daomo School';disposition='propose-ceremonial-combination';rule='本人临终自报/诏书称衔，采用leader；外围老夫/绿魔洲、若汝还存活/若已死等不进入称名span、不预先解释旨意。'
            elif surface.startswith('道魔') and surface.endswith('天尊老者'):
                item='NOM-001386';english='the elderly Heavenly Venerable of the Daomo School';disposition='propose-source-form-sensitive-combination'
                rule='实际老者而非老祖；保elderly描述，Heavenly Venerable修为及所属Daomo School，不偷换成Elder职位或补Ancestor。'
            elif surface.startswith('道魔') and surface.endswith('天尊老祖'):
                item='NOM-001386';english='the Heavenly Venerable Ancestor of the Daomo School';disposition='propose-complete-combination'
                rule='完整双衔；继承人物声源、战力/修为区别、比较/回忆/传闻条件，内部机构和天尊不重复发词。'
                if '那位' in surface:english='that Heavenly Venerable Ancestor of the Daomo School';rule+=' 保原指示that。'
            elif surface.startswith('道魔') and surface.endswith('老祖'):
                item='NOM-001386';english='the Ancestor of the Daomo School';disposition='propose-short-combination'
                rule='源只祖衔，不能把邻句天尊谓语搬进本称名；组织patriarch叙述仍可沿已裁用法。'
            elif surface=='宗主' and key in bare_head:
                item='NOM-001370';english='the school head';disposition='inherit-unchanged-short'
                rule='同场单人职务短称；组织P use-review:273已给the school head，原外层其/他们的与副词保留。'
                if key in {'1880:59','1880:60'}:english='Sect Leader';rule='两次礼呼逐处保AY187 Sect Leader，首次来临不补本名或全机构名。'
                if key=='1850:49':rule='分离式所属：道魔宗在修饰串外层，宗主只发一次the school head；保多年来封闭神识/闭关与张姓老者担忧，不改全句。'
            elif surface in {'老祖','天尊老祖'} and key in bare_ancestor:
                item='NOM-001386';english='the Ancestor' if surface=='老祖' else 'the Heavenly Venerable Ancestor';disposition='inherit-unchanged-short'
                rule='短祖衔继承；不补机构全称，不升级成宗主，不把期待/威胁写成实际到场。'
                if key=='1900:20':english='an Ancestor';rule+=' 原一个的不定指保留，后句才出天尊修为。'
                if key=='1901:29':english='a Heavenly Venerable Ancestor';rule+=' 更有为说者自报有一位，不认证全宗或全体老祖皆天尊。'
                if key=='1906:33':english='Ancestor';rule+=' 宗主呼救未获回应，不能以称呼证明在场。'
            elif surface=='本宗' and key in {'1881:27','1882:20','1884:14'}:
                item='NOM-001370';english='I' if not (key=='1881:27' and m.start()>10) else 'me';disposition='inherit-personal-self-reference'
                rule='以宗主自称回本人；1881第二本宗为宾语me，不把我偷变our school，不把第一人称加全衔。'
            else:
                disposition='exclude-from-two-title-successor'
                rule='本地为其它宗门/一般职位/群称，不改；见完整源段。1902P5三位金尊老祖集合包含宗主但不因此合并1386或改全组称头。'
            entry={'paragraph_id':p['paragraph_id'],'source_line':p['source_line'],'source_sha256':SOURCE,'paragraph_sha256':p['critical_sha256'],
                'span_codepoints_zero_based':[m.start(),m.end()],'old_zh':surface,'item_id':item,'disposition':disposition,'english_naming_fragment':english,
                'reason':rule,'scope':'只命名span；外围谓语、元神/魂神词根、数量、否定、条件及属格关系均不由本记录翻译或覆盖。'}
            if '天族' in surface:entry['organization_subspan']={'span_codepoints_zero_based':[m.start(),m.start()+3],'zh':'道魔宗','english':'Daomo School','status':'inherited organization root only; no completed full-title rendering'}
            if key in {'1911:53','1906:28'}:
                patch=next(q for q in obj(ZH+'/patch-proposals.json')['patches'] if q['source_line']==p['source_line'])
                entry['source_successor_dependency']={'patch_id':patch['patch_id'],'payload':file_binding(ZH+'/patch-proposals.json'),
                    'baseline_sha256':obj(ZH+'/patch-proposals.json')['baseline_sha256'],'expected_current_line':patch['expected'],'candidate_line':patch['replacement'][0],
                    'candidate_paragraph_sha256':sha(patch['replacement'][0].encode()),'adjudication':file_binding(ZA+'/adjudication.md'),
                    'new_whole_source_sha256':None,'installed':False,'note':'候选段哈希不是当前段/全source哈希；不可预签将来生成的整书字节。'}
            uses.append(entry)
    # Headings use their actual pipeline source-unit IDs, never display chapter numbers as IDs.
    h=next(q for q in json.loads((JOB/'source-headings.json').read_text(encoding='utf-8')) if q['source_unit_id']=='SU-001880')
    text=h['heading_critical'];start=text.index('道魔宗主')
    uses.append({'paragraph_id':'SU-001880#heading','source_line':h['source_line_start'],'source_sha256':SOURCE,
       'paragraph_sha256':sha(text.encode()),'source_unit_critical_sha256':h['critical_sha256'],
       'span_codepoints_zero_based':[start,start+4],'old_zh':'道魔宗主','item_id':'NOM-001370',
       'disposition':'propose-heading-name-fragment','english_naming_fragment':'Leader of the Daomo School',
       'reason':'仅题名称名片段；第1889章的编号及叹号不消费，不启动整题翻译。'})
    (JOB/'use-dispositions.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in uses),encoding='utf-8',newline='\n')
    payload={'producer_task_id':TASK,'stage':'M3','status':'completed-P-awaiting-independent-C-and-A',
        'scope':['NOM-001370','NOM-001386'],'formal_input_source_sha256':SOURCE,'paragraphs_sha256':PARAS,
        'organization_root':{'item_id':'NOM-001341','english':'Daomo School','disposition':'inherit-exact-existing-P-C-A; do not reselect','adjudication':file_binding(ORG+'/adjudication.md')},
        'execution':'This is a reviewable successor payload, never instructions to overwrite predecessor files. Main task alone registers or merges after distinct C/A and QA.',
        'operations':operations,'governed_companions':[{**file_binding(str((JOB/n).relative_to(ROOT)).replace('\\','/'))} for n in ['combinations.json','use-dispositions.jsonl']],
        'protected':['Sect Leader generic short','Heavenly Venerable effective head','head/leader same office','patriarch/Ancestor contextual semantics',
                     'no global Sect to School','no Dao-Demon School','no reselecting NOM-001341','no change to source, forms, identities, receipts',
                     'no changes to 道魔血身, 道/魔 pair, 道魔大法, 道魔变 or other technique names','IF01–07 and DP/DT untouched'],
        'source_dependencies_installed':False,'formal_acceptance':False}
    save('precise-delta.json',payload)
    print(json.dumps({'operations':len(operations),'uses':len(uses),'dispositions':dict(collections.Counter(x['disposition'] for x in uses)),
       'subject_sha256':sha((JOB/'precise-delta.json').read_bytes())},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
