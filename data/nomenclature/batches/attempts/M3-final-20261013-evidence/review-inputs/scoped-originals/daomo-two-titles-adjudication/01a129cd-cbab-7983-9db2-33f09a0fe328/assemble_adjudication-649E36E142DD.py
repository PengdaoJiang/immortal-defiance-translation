"""Materialize the A's explicit decisions; no source or formal table transformation."""
from pathlib import Path
import collections
import csv
import hashlib
import json

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT/'build/cli-construction/m3-artifact-counter-daomo-titles-20261011-dy/job-02'
C = ROOT/'build/cli-construction/m3-daomo-counter-residual-title-producer-20261011-ea/job-01'
AID = '01a129cd-cbab-7983-9db2-33f09a0fe328'
PID = '01a129ab-2e6b-7341-8a82-d662ff7a9061'
CID = '01a129ba-f0d8-7003-9fe6-722162ed9352'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def get(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p): return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()]
def canon(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def rel(p): return p.relative_to(ROOT).as_posix()
def lock(p): return {'path':rel(p),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size}
def write(name,x):
    assert not (JOB/'handoff-locks.json').exists(), 'A frozen'
    (JOB/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

# These are the adjudicator's declared dispositions after complete source/P/C reading.
EXCLUSIONS = {
0:'附近宗门三位相当于老祖者属天牛阵方；道魔二职未在此span出现。',
5:'青牛给出的任务，其祖衔有自己的具名限定，不因祖字共享而挂1386。',
7:'没有哪一宗的宗主是泛指判断，不是对本场特定宗主任职的称名。',
8:'与泛宗主并列的老祖同为制度类称，不足以认1386到场。',
82:'青牛老祖明确属大魂门，排除本案。',
83:'本段第二个青牛老祖仍同一他宗人物，重复处单独排除。',
84:'归一宗宗主只有大尊修为，与道魔宗主不是同一职位。',
100:'三位金尊老祖为地域群称，其中包括1370；排除集合头不否认该包含关系，也不把它挂天尊1386。',
102:'大魂门众人与其本门老祖的比较，不是道魔祖衔。',
112:'宗主谈与青牛老祖的约定，谈话者与被提及的他宗对象分开。',
114:'归一宗内修士群体中的宗主，所属直接明示为他宗。',
115:'谈战争目的的归一宗宗主有独立机构限定，排除。',
116:'微笑的归一宗宗主承同一他宗对象，排除。',
117:'抬头感叹者明确是青牛老祖。',
118:'青牛回忆当年留下推衍的旧祖；不是青牛此刻自称，更不是道魔老祖。',
119:'同段另一祖头嵌在青牛老祖具名中，与他回忆的旧祖不同。',
179:'龟甲赠者为大魂门老祖，与王林正在等候的道魔老祖不同。',
232:'王林呼告的是地门宗主。',
233:'同声并呼地门老祖，与地门宗主分职，两者均排本案。',
234:'地门老祖为金尊，机构与道魔天尊老祖均不同。',
235:'同段地门宗主未达金尊；不能挂1370。',
236:'训斥亲传弟子的地门宗主，明确他宗人物。',
237:'受威压而从地门飞出的宗主，承前一他宗对象。',
238:'睁眼的地门金尊老祖，非1386。',
239:'惊呼天尊的是地门金尊老祖，天尊是其感受而非本span人物的固定衔。',
240:'瞬移去地门外的金尊老祖仍属地门。',
241:'王林眼前先出现的地门金尊老祖，不同于后来的地门宗主。',
242:'同段急速来临的地门宗主，与两个道魔对象均不合。',
243:'此span为正在看海龙的地门金尊老祖；同段244道魔宗主另行纳入。',
245:'见海龙行礼的地门老祖，未因金尊等级与旧宗主相似而合人。',
246:'从地门飞来的宗主有本地所属，不套道魔短形。',
247:'地门宗主站在其老祖旁，所属关系把祖头限定在地门。',
248:'郑天林明确具名为地门金尊老祖，非道魔匿名天尊老祖。',
249:'松气的金尊老祖是郑天林，属地门。',
250:'天尊留强宗成为真正的老祖是一般角色概述，不给1386登记全体实例。',
251:'没有说话资格的陪伴者是地门宗主。',
252:'与郑天林同行追王林的是地门宗主。',
253:'追来的地门宗主第一次称名，机构明示而排除。',
254:'同段第二个地门宗主重复称名，继续排除而不丢词次。'
}
UNRESOLVED = {178,190,218,224}
DEPENDENT = {159,214}
SCENES = {
1848:'嫡系血亲与长老任职并列；此为宗主到场前的远称，血缘不转成全宗血族。',
1850:'张姓老者对刘之源死亡后宗主怒火的担忧承道魔所属；同场赵长老来自禁魔宗，不能混指。',
1853:'张姓长老仅承诺恳请宗主批准奖励；保持尚未获准的条件。',
1880:'宗主在传送阵以一人到来后获礼呼；不能倒改本单元早先战场人群全灭的限域。',
1881:'同一宗主跨界、搬山和擒人；完整职衔与个人动作相接，短称不改为组织集体。',
1882:'蝎庙交易中宗主亲自施术；未来赏赐及独留一宗为交易话语，不是已合并全部宗门。',
1883:'雷霆真身中的意志是宗主个人，控制与欲取舍皆属此人，不能将领属写成永久宗产。',
1884:'宗主离去、祭祀去意志并试探与王林忍耐分步；原忘记还是故意的未知不能被名字解决。',
1885:'王林由祭祀令宗主客气而判断风险，保人物认识，不给祭祀增官阶。',
1889:'重现的雷霆真身已经融王林意志；宗主称名只回指原凝聚动作，不保永久所有权。',
1892:'蝎庙为百余年前的回叙，宗主称名不意味着在当前现场施术。',
1893:'百年闭关的同一宗主与存留门人数分开表述，不由称名改人数或闭关时段。',
1900:'金尊宗主、四大尊及离宗天尊老祖分立；龟甲来路、一个引入及似欲冲级均依原叙述。',
1901:'护宗者和旁观者谈旧战、宗主擒人及祖衔靠山；不把离宗祖师强写在场。',
1902:'地域金尊群体可含1370，却与1386不是同一集合；具体宗主单数独立保留。',
1903:'闭关宗主畏战且盼老祖回援，两人不能合并；预计赶来不等实际已到。',
1904:'海龙原归这位天尊老祖；全称及省称连续指同一人，不能加总词次为人物数。',
1905:'海龙错认、宗主盼祖来援及误判圣旨分声源；不由职头认证王林已具大天尊根本修为。',
1906:'受拳、肉身崩、元神被吞及宣旨依原时序；等待或呼救不证老祖已到，皇命条件保外围。',
1907:'宗主神智被抹后的回称与王林待老祖是不同对象；诅咒或元神指称不构成宗主复活。',
1908:'王林等待天尊老祖的同时炼化宗主元神，二人及两种力量层次分立。',
1909:'搜魂只有片段；赤发老者后来真正到场并给三拳条件，不倒提前到远指处。',
1910:'祖师三拳含不同神通数、王林借铠战力与对方评估分开；名称不能代写永久根本修为。',
1911:'被击喷血者、道袍所护者为老祖；道一神念与王林各为另一动作人，不能混位。',
1912:'道一招揽、老祖解旧仇和告知试炼、王林存疑分声源；再无牵挂不等注销组织或外地门人。',
1913:'三年后比较和入法疑问为回想／推测，宗主元神仍是既往；不新增祖师在场战斗。',
1914:'本案宗主在海龙强度比较中被远提；同场地门宗主和郑天林各自独立。',
1917:'武封态度与当年老祖说法作对照，旧衔保留而不制造祖师现身。',
1921:'五十年前借铠与如今脱铠的能力比较有时间和条件，不能改成又一场实际击败老祖。',
1923:'当年使老祖骇然的术再次使用，称名是过去修饰关系，不能误合为术名。'
}
FORMS = {
'inherit-organizations-narrative-combination':'接受原head完整叙述形；外围指示、属格、数量和时态仍按句，不能逐字替换整句。',
'inherit-unchanged-short':'接受原短形及当地指代，不向短称补机构或等级；表列冠词受实际呼语／数量／属格句法约束。',
'inherit-personal-self-reference':'接受个人第一人称，不使组织成为此动作的说者。',
'propose-short-combination':'接受无天尊的祖衔完整所属；即使邻句已有天尊修为也不吞入称名。',
'propose-complete-combination':'接受完整双衔及Daomo School；同一span内部宗名与尊头只发一次，人物单数保留。',
'propose-ceremonial-combination':'接受leader宣号／诏令称衔片段，外围敬辞和条件不由表列形式覆盖。',
'propose-source-form-sensitive-combination':'接受elderly描述形；原字为老者，不能因同指补Ancestor或授Elder职位。',
'propose-heading-name-fragment':'接受题名称名片段，源序号1880与显示1889各保原位，不翻全题或吞叹号。'
}
SPECIAL = {
1:'血脉联系明确，接受既裁direct descendant构式；兼任长老不是血缘本身。',
3:'机构名在闭关修饰串前，宗主在后；head只发一次，组织所属及多年来／不知条件仍须表达。',
9:'第一处宗主惊呼，Sect Leader零冠词成立。',
10:'第二处参见中的礼呼单列，Sect Leader不吞参见动作。',
17:'本宗为不会杀你的承诺主体，I正确。',18:'对本宗有大用的对象为本人，me正确。',
34:'施道魔大法的承诺主体是宗主本人，I正确；邻接术名保持原接口。',
69:'宗主本人要离去，I正确；若满意仍是外围条件。',
88:'一个老祖首次引入用an；下段才另谓天尊，不能提前加等级。',
89:'后接天尊修为为谓语，祖衔不补Heavenly Venerable。',
90:'这么一个惊人的在span外；the为名形参考而非可同一个连贴的成句。',
96:'更有一位为红袍男子自报，a保不定单数且不保证祖师已在场。',
120:'那位在原span内，that已保；不把后两短称算另外两人。',
135:'原祖衔后另有只是天尊的比较，不能因海龙错觉补大天尊或使王林变真大天尊。',
146:'我在span外表宗主称自宗，天尊修为在后；两端都不应被无rank称名吞掉。',
159:'采用既裁单人head解释并继承族→主patch。B571仍宗族；候选新字须实际安装后重绑，不创建新整书hash。',
163:'Ancestor为宗主绝望呼救的零冠词礼呼，被呼者尚未实际出现。',
168:'老夫在外层、自报leader片段成立，不能借表格提前交代未宣的诏令。',
170:'诏书直指该宗主，leader片段可行；绿魔洲及若汝还存活／若已死条件原保。',
178:'表层绿魔宗原保，不给完整英语或裸替机构根，不注册另一组织／祖师。',
190:'天族老祖未获修字；仅道魔宗子span承Daomo School，完整译法保持空。',
198:'原老者是年龄外貌描述，elderly准确保表层，非第三职位。',
202:'对天牛认可的惊讶属此老者本人，仍用elderly描述形。',
210:'该span老者保描述；外围大天族不纳入本次校字或全文英语采用。',
211:'神念挡在攻击与老者之间，两动作人分明；接受描述形不添祖职词。',
214:'本场喷血及神念身后位置正面锁定老祖。仅消费已裁宗主→老祖候选及其安装后重绑条件；不添Heavenly。',
218:'回忆一战的天族原字继续未决；机构子span已知不使全称自动完成。',
223:'王林对进入方法真假存疑；完整职衔不是A对所述方法真实性的保证。',
224:'第二个回忆处天族原字继续未决，不据邻段天尊自动修订。',
244:'前一个祖头属地门，当前道魔宗主只作旧战力比较；须按span分纳排。',
259:'采用Leader of the Daomo School名称片段；不启动章节翻译。'
}
FIELD_REASONS = [
'采用P操作0完整后继。1370的leader主形接已裁母根，head为同职叙述形，Sect Leader短呼保持；1911原疑不被复活说兜底，消费已裁窄修及未安装条件。',
'采用P操作1完整后继。以BX有效Heavenly行接根，双衔落同一人，祖衔短称不反补等级；保四未决及1911短祖候选。',
'采用P操作2主选镜像。与完整行一致，仅new_main变为准确新主形；old_main历史定位不改，不以镜像替代全部用法限制。'
]
COMB_REASONS = [
'采用leader词条主形：掌事个人与所属School分明，具体正文冠词随原句。',
'采用完整定指of构式；用同一已裁组织根，不造另一组织或职级。',
'继承head长叙述形及原责任，与leader同职不另设人。',
'继承school head短叙述形，须当场已知所属，不跨他宗绑定。',
'继承Sect Leader礼呼；两次惊呼／参见保零冠词，不改School Leader。',
'采用明确个人领属构式。双属格较重但语义可解析，P已允外围重组；不强迫句句长串。',
'继承head路线属格能力；这是句法展开，不谎称旧稿另有独立同字字段。',
'继承will完整构式。被灌入且被移除的是宗主个人意志，不是全宗公意。',
'继承direct descendant完整构式。1848血脉直证，任长老为并列身份，不可互代。',
'采用Heavenly Venerable Ancestor主形：等级敬号加祖衔后接所属，不回Celestial旧值。',
'采用单数完整定指双衔，Heavenly不修饰全体组织；长称的层次收益支持其长度。',
'采用组织所有格等价次序，所领属的是一位持衔者；源短称不强行展开。',
'采用再接个人所有格的能力，保身体／气息等属于个人；P已容外围of重组。',
'采用无rank的祖衔所属形，邻句天尊修为不移入本短名；1911候选同限。',
'采用仅本对象机构回指的school短式，禁止据此全书替换sect。',
'继承裸祖衔；the为普通定指形，呼语及不定引入按实际索引处理。',
'继承组织已裁patriarch叙述形；不扩大为全体祖号规范、父系事实或创宗证明。',
'继承省机构的双衔词干，数字／冠词随源；附近泛天尊不全部挂本对象。'
]

def main():
    assert not (JOB/'handoff-locks.json').exists(), 'A frozen'
    events=[]
    for role,folder,expected in [('producer',P,PID),('counter-reviewer',C,CID),('adjudicator',JOB,AID)]:
        with (folder/'stdout.jsonl').open('rb') as f: line=f.readline().rstrip(b'\r\n')
        event=json.loads(line)
        assert event=={'type':'thread.started','thread_id':expected}
        events.append({'role':role,'task_id':expected,'path':rel(folder/'stdout.jsonl'),'selector':'first thread.started.thread_id','first_event_sha256':sha(line),'event':event})
    assert len({x['task_id'] for x in events})==3
    write('identity.json',{'events':events,'note':'Only the first runtime event is locked; host logs grow and are never rewritten.'})
    locks={}
    for folder in (P,C):
        for name,key in [('input-locks.json','locks'),('handoff-locks.json','outputs')]:
            manifest=get(folder/name)
            for x in manifest[key]:
                observed=lock(ROOT/x['path'])
                assert all(observed[k]==x[k] for k in ('path','sha256','bytes'))
                if 'expected_sha256' in x: assert x['expected_sha256']==observed['sha256']
                if x['path'] in locks: assert locks[x['path']]==observed
                locks[x['path']]=observed
            x=lock(folder/name); locks[x['path']]=x
    for name in ['docs/editorial/codex-governance.md','data/governance/schema.md','AGENTS.md']:
        x=lock(ROOT/name);locks[x['path']]=x
    meta={'adjudicator_task_id':AID,'producer_task_id':PID,'counter_task_id':CID,'role':'adjudicator','stage':'M3','context_policy':'full-context',
          'input_sha256':sha((C/'counter-review.md').read_bytes()),'reviewed_subject_sha256':sha((P/'precise-delta.json').read_bytes()),
          'formal_receipt_written':False,'formal_project_acceptance':False}
    write('input-locks.json',{**meta,'locks':sorted(locks.values(),key=lambda x:x['path']),
          'note':'Exact direct P/C outputs and declared dependencies. Hash locking is not a claim of reading every file in full.'})
    ops=get(P/'precise-delta.json')['operations']; cf=get(C/'field-review.json')['operations']
    write('field-adjudication.json',{**meta,'operations':[
        {'index_zero_based':i,'reviewed_operation':op,'P_record_sha256':sha(canon(op)),
         'C_record':cf[i],'C_record_sha256':sha(canon(cf[i])),'A_disposition':'adopt-exact-P-with-stated-limits','A_reason':FIELD_REASONS[i]}
        for i,op in enumerate(ops)]})
    combos=get(P/'combinations.json')['combinations']; cc=get(C/'combination-review.json')['combinations']
    write('combination-adjudication.json',{**meta,'combinations':[
        {'index_zero_based':i,'reviewed_combination':co,'P_record_sha256':sha(canon(co)),
         'C_record':cc[i],'C_record_sha256':sha(canon(cc[i])),'A_disposition':'adopt-exact-P-with-stated-limits','A_reason':COMB_REASONS[i]}
        for i,co in enumerate(combos)]})
    pu=rows(P/'use-dispositions.jsonl'); cu=rows(C/'use-review.jsonl'); out=[]
    assert len(pu)==len(cu)==260 and len(EXCLUSIONS)==39
    for i,p in enumerate(pu):
        assert cu[i]['reviewed_producer_record']==p
        unit=int(p['paragraph_id'][3:9])
        if i in EXCLUSIONS:
            disposition='exclude-from-two-titles'; reason=EXCLUSIONS[i]
        elif i in UNRESOLVED:
            disposition='retain-inherited-bounded-unresolved';reason=SPECIAL[i]
        elif i in DEPENDENT:
            disposition='adopt-with-uninstalled-source-dependency';reason=SPECIAL[i]
        else:
            disposition='adopt-exact-P-use-with-stated-limits'
            reason=SCENES[unit]+' '+FORMS[p['disposition']]
            if i in SPECIAL:reason+=' '+SPECIAL[i]
        out.append({'adjudicator_task_id':AID,'P_index_zero_based':i,'P_record_sha256':sha(canon(p)),
                    'P_record':p,'C_index_zero_based':cu[i]['producer_record_index_zero_based'],
                    'C_record_sha256':sha(canon(cu[i])),'C_disposition':cu[i]['C_disposition'],'C_reason':cu[i]['C_reason'],
                    'A_disposition':disposition,'A_reason':reason,'A_replacement_english':None,
                    'reasoning_ref':'adjudication.md','upstream_P_path':rel(P/'use-dispositions.jsonl'),'upstream_C_path':rel(C/'use-review.jsonl')})
    (JOB/'use-adjudication.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in out),encoding='utf-8',newline='\n')
    headers=['P_index_zero_based','paragraph_id','span_start','span_end','old_zh','item_id','P_english','P_disposition','C_disposition','A_disposition','A_reason','P_record_sha256','C_record_sha256']
    with (JOB/'use-adjudication.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=headers,delimiter='\t',lineterminator='\n');w.writeheader()
        for x in out:
            p=x['P_record']; a,b=p['span_codepoints_zero_based']
            w.writerow({'P_index_zero_based':x['P_index_zero_based'],'paragraph_id':p['paragraph_id'],'span_start':a,'span_end':b,'old_zh':p['old_zh'],
                        'item_id':p['item_id'],'P_english':p['english_naming_fragment'],'P_disposition':p['disposition'],
                        **{k:x[k] for k in ['C_disposition','A_disposition','A_reason','P_record_sha256','C_record_sha256']}})
    ps={}; origins=collections.defaultdict(list)
    for path in [P/'source-windows.jsonl',C/'supplemental-source-windows.jsonl']:
        for q in rows(path):
            pid=q['paragraph_id']
            if pid in ps: assert ps[pid]['zh_critical']==q['zh_critical']
            ps[pid]=q;origins[pid].append(rel(path))
    reg=[]
    for n,(pid,p) in enumerate(sorted(ps.items())):
        reg.append({'display_index_zero_based':n,'paragraph_id':pid,'source_line':p['source_line'],
                    'paragraph_sha256':p['critical_sha256'],'reading_basis':'newly-displayed-and-read-by-this-A',
                    'evidence_files':origins[pid]})
    hs=get(P/'source-headings.json')
    headings=[{'source_unit_id':h['source_unit_id'],'source_zh':h['heading_critical'],'heading_sha256':sha(h['heading_critical'].encode()),
               'A_disposition':'adopt-P-heading-name-fragment-only' if h['source_unit_id']=='SU-001880' else 'exclude-event-heading-without-office-title'} for h in hs]
    write('source-reading-register.json',{**meta,'distinct_paragraph_count':len(reg),'unicode_character_count':sum(len(p['zh_critical']) for p in ps.values()),
          'display_batches_half_open':[[0,85],[85,170],[170,260],[260,350],[350,435],[435,506]],'paragraphs':reg,'headings':headings})
    recall=get(C/'recall-review.json')
    rr=[]
    for i,x in enumerate(recall['extra_hits']):
        rr.append({'reviewed_C_record':x,'C_record_sha256':sha(canon(x)),'A_disposition':
                   'exclude-other-person' if i<2 else 'contextual-coreference-no-additional-title',
                   'A_reason':(['金袍老者是守宗者，与宗主／待来的祖师不同。','红袍男子随后另提天尊老祖，金袍老者不能合入两职。',
                                '到场链已建立赤发老者；此处外貌回指，不再新增完整职衔。','本尊为老祖的个人自称，此范围不扩为普通代词全表。'][i])})
    write('recall-adjudication.json',{**meta,'pattern':recall['pattern'],'extra_hits':rr,'limit':'Finite pattern recall only, not proof that no implicit references exist.'})
    partitions={key:[x['P_index_zero_based'] for x in out if x['A_disposition']==key] for key in dict.fromkeys(x['A_disposition'] for x in out)}
    write('acceptance-index.json',{**meta,'adjudication_status':'accepted','status_scope':'Exact locked IF10 literary payload and all stated limits only; not a formal registry or PROJECT acceptance.',
        'scope':['NOM-001370','NOM-001386'],'interface':'IF10 only','field_indexes_zero_based':[0,1,2],'combination_indexes_zero_based':list(range(18)),
        'use_partitions_zero_based':partitions,'counts':{k:len(v) for k,v in partitions.items()},
        'source_dependencies_installed':False,'future_whole_source_sha256':None,'new_english_authored_by_A':False,
        'main_forms':{'NOM-001370':combos[0]['new'],'NOM-001386':combos[9]['new']},
        'index_files':['field-adjudication.json','combination-adjudication.json','use-adjudication.jsonl','use-adjudication.tsv'],
        'out_of_scope':['Other IFs','211 organizations full package','343 titles full package','DN new 37','EA other old carriers','2021 source revision','M4/TP5','pilot/full translation'],
        'registration_boundary':'Main task alone archives exact bytes with original identities and checks applicable registry links; no new child for an old C, no receipt ID or future subject allocated here.'})
    matches=[line for line in (ROOT/'data/governance/task-receipts.tsv').read_text(encoding='utf-8-sig').splitlines() if any(t in line for t in [PID,CID,AID])]
    write('registry-scope-observation.json',{'queried_task_ids':[PID,CID,AID],'matching_rows':matches,
          'note':'Read-only scoped observation during assembly; not a registry lock or whole-registry audit. Main task preserves existing topology at actual registration.'})
    print(json.dumps({'identity':AID,'fields':3,'combinations':18,'use_counts':{k:len(v) for k,v in partitions.items()},'paragraphs':len(reg),'input_locks':len(locks)},ensure_ascii=False))

if __name__=='__main__': main()
