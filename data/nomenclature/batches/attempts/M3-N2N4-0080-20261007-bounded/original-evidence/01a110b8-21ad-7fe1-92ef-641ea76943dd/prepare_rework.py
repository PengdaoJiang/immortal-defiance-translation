"""Project expressly authored local choices onto already-read, locked packets.
No corpus-wide discovery, identity inference, formal assembly, or source editing.
Run from this job. All literary choices are the explicit tables below.
"""
import json, pathlib, hashlib, csv, re, collections
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent.parent
P=ROOT/'build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-02'
C=ROOT/'build/cli-construction/m3-0080-literary-counter-20261006-ab/job-01'
G1=ROOT/'build/cli-construction/m3-han-uses-continue-20261006-g/job-01'
TASK='01a110b8-21ad-7fe1-92ef-641ea76943dd'
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def out(name,obj): (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def lines(name,rows): (JOB/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
def a(s):
    if s.startswith('SU-'):return s
    x,y=s.split(':');return f'SU-{int(x):06d}-P{int(y):04d}'
def refs(s):return [a(x) for x in s.split()]
PACKETS='focused-a focused-b li-brother-all li-brother-context expanded-known-forms xu-ping qianmei-short-all mei-song-all lv-zihao-all short-discovery zhong-followup ruer-all waner-use-types titles-and-list'.split()
texts={}; evidence={}; packetrows={}
for f in PACKETS:
    rows=jl(C/f'read-packets/{f}.jsonl');packetrows[f]=rows
    for r in rows:
        if 'text' in r:
            k=r['anchor'];assert k not in texts or texts[k]==r['text'];texts[k]=r['text'];evidence.setdefault(k,[]).append(f)
# These eight actual paragraphs were additionally read for the locked FORM-000486 family.
extra=refs('1820:16 1820:17 1820:18 1826:31 1826:32 1849:41 1849:43 1850:31')
for r in jl(ROOT/'build/manifests/paragraphs.jsonl'):
    if r['paragraph_id'] in extra:
        k=r['paragraph_id'];assert k not in texts or texts[k]==r['zh_critical'];texts[k]=r['zh_critical'];evidence.setdefault(k,[]).append('paragraphs.jsonl:explicit-eight-anchors')
D=[]; families={}
def add(family,item,anchor,start,end,en,role='name/title reference',route='local-positive',note=''):
    k=a(anchor); t=texts[k];assert 0<=start<end<=len(t)
    row=dict(delta_id=f'D{len(D)+1:04d}',family=family,item_ids=[f'NOM-{n:06d}' for n in (item if isinstance(item,list) else [item])],anchor=k,span_0_based=[start,end],surface=t[start:end],english=en,role=role,route=route,note=note,paragraph_sha256=hashlib.sha256(t.encode()).hexdigest().upper(),read_evidence=evidence[k])
    D.append(row);return row
def phrase(fam,item,k,zh,en,role='selected complete naming phrase',route='local-positive',note='',occ=0):
    k=a(k); starts=[m.start() for m in re.finditer(re.escape(zh),texts[k])];assert len(starts)>occ,(fam,k,zh,starts)
    return add(fam,item,k,starts[occ],starts[occ]+len(zh),en,role,route,note)
def tokens(fam,item,packet,pattern,default,choices=None,exclude=None,role='shared naming construction',note=''):
    """Only explicit read packet, exact surface pattern and human chosen per-anchor values."""
    choices=choices or {};exclude=exclude or {};count=0;anchors=[]
    for r in packetrows[packet]:
        if 'text' not in r:continue
        k=r['anchor']; matches=list(re.finditer(pattern,r['text']))
        if not matches:continue
        vals=choices.get(k,default)
        if isinstance(vals,str):vals=[vals]*len(matches)
        assert len(vals)==len(matches),(fam,k,len(matches),vals)
        for m,en in zip(matches,vals):
            route=exclude.get(k,'local-positive');add(fam,item,k,m.start(),m.end(),en,role,route,note)
            count+=1
        anchors.append(k)
    families[fam]={'surface_records':count,'paragraphs':len(anchors),'anchors':anchors}
def mapping(raw):
    result={}
    for l in raw.strip().splitlines():
        k,v=l.split('=',1);result[a(k)]=v.split('|')
    return result
def groupmap(spec):
    d={}
    for keys,v in spec:
        for k in refs(keys):assert k not in d;d[k]=v
    return d

# R01. Complete short naming phrases supersede nested inherited name projections.
for k in ['111:27','115:49']:phrase('R01-ZHOU',199,k,'周师姐','Senior Sister Zhou')
phrase('R01-ZHOU',199,'115:47','周紫薇？你说的是周紫虹，周师姐吧？','Zhou Ziwei? You mean Zhou Zihong—Senior Sister Zhou?','spoken mistaken name and correction; one complete span')
for k,zh,en in [('41:34','柳师兄','Senior Brother Liu'),('48:6','柳师兄','Senior Brother Liu'),('48:29','柳风师兄','Senior Brother Liu Feng'),('48:30','柳师兄的水幕',"Senior Brother Liu's water screen"),('56:23','柳风师兄','Senior Brother Liu Feng')]:phrase('R01-LIU',2042,k,zh,en)
phrase('R01-ZHOU-PENG',2064,'44:14','大师兄','the Eldest Senior Brother','leading-disciple title in Li Shan’s inner thought')
phrase('R01-ZHOU-PENG',2064,'56:23','大师兄的修为',"the Eldest Senior Brother's cultivation",'real comparison genitive; consumes 的修为')
phrase('R01-LIU-LIST',85,'56:23','柳眉师姐','Senior Sister Liu Mei','same passage’s third named comparison; no truncation of the parallel list')
phrase('R01-CHEN',2159,'266:40','欢儿',"Huan'er",'parental intimate address')
phrase('R01-CHEN',2159,'266:37','水墨门少门主','young master of the Ink-Wash Order','sect heir title; local root interface to NOM-000395 only')
phrase('R01-LV',451,'318:24','我与吕师弟二人','Junior Brother Lü and I','whole coordination; consumes 我/二人')
phrase('R01-LV',451,'319:11','吕师弟','Junior Brother Lü','vocative')
phrase('R01-YUE',336,'200:51','月月师妹','Junior Sister Yueyue','first, overfamiliar address before correction')
phrase('R01-YUE',336,'200:51','师姐，您老人家现在有时间么？','Senior Sister, might you spare a moment?','second, deferential corrected address; do not repeat first phrase')
for k,zh,en in [('509:54','黄龙上仙','Exalted Immortal Huang Long'),('509:63','黄龙真人','Huang Long the Perfected'),('887:24','黄龙掌门','Sect Leader Huang Long'),('1563:58','黄龙真人','Huang Long the Perfected'),('1564:21','黄龙','Huang Long'),('1564:22','黄龙','Huang Long'),('1564:27','黄龙','Huang Long')]:phrase('R01-HUANG',554,k,zh,en,note='本地称谓接口；不合并NOM-000086，不认定现实黄龙真人或全项目真人/上仙等级。')
luo=[x for x in jl(G1/'use-map.jsonl') if x['item_id']=='NOM-003072' and x['source']['surface']=='第九先祖']
for x in luo:
    s=x['source'];k=s['anchor'];st,en=s['span_0_based'];full=texts[k][en:en+3]=='罗云海'
    row=add('R01-ANCESTOR',3072,k,st,en+3 if full else en,'Ninth Ancestor Luo Yunhai' if full else 'the Ninth Ancestor',note='祖系序位；完整title+name合成一个span，不重复罗云海。')
    row['inherited_candidate_id']=x['candidate_id']

# R02 周佚: absent reference, own helpless self-reference, repeated dying address.
for k in ['1038:2','1782:42','1782:48','1914:58']:phrase('R02-ZHOU',436,k,'周大哥','Brother Zhou','intimate address/name requested by Zhou Yi')
phrase('R02-ZHOU',436,'1096:35','周大哥无能，帮不上你',"Your Brother Zhou is powerless. I can't help you.",'self-reproach; self-appellation followed by first person')
phrase('R02-ZHOU',436,'1106:48','周大哥','Brother Zhou','absent third-person reference')
phrase('R02-ZHOU',436,'1915:57','周佚，周大哥，忘了我','Zhou Yi—Brother Zhou—forget me','repeated dying address; complete naming span')

# R02/R03 李兄. Three explicit other-person exclusions, one absent reference.
lic=mapping('''740:6=Do you mean, Brother Li,
740:10=Thank you, Brother Li
740:23=your
742:55=you|Brother Li
742:57=Brother Li
742:73=you
742:76=Brother Li
743:9=your
743:11=you
743:22=Brother Li
743:38=you
743:45=Brother Li
745:7=Brother Li
745:10=you
745:25=your|you
758:1=Brother Li
759:58=Brother Li
760:58=Brother Li
760:69=Brother Li
761:32=Brother Li
762:7=Brother Li
764:27=you
764:29=Brother Li
764:34=you
764:39=Brother Li
764:54=you
765:22=Brother Li
765:54=Brother Li|you
767:6=Brother Li
767:20=Brother Li
771:7=Brother Li
773:62=Brother Li
844:43=Brother Li
844:49=you
844:51=your
844:52=Brother Li
844:55=Brother Li''')
liex={a(k):'excluded-other-referent-not-NOM-000725' for k in ['212:29','212:32','880:40']}
tokens('R03-LI',725,'li-brother-all','李兄','Brother Li',lic,liex,'Brother Li vocative / you-your addressee / absent third person',note='明确英语构式见共享构式；前两长句条目稍后整span覆写，不能把整句塞进姓名span。')
# Units above at 740:6/10 are replaced by complete phrases below; output removes nested rows.
for k,zh,en in [('740:6','李兄的意思是说','Do you mean, Brother Li,'),('740:10','多谢李兄','Thank you, Brother Li'),('740:23','李兄禁制果然惊人','Your mastery of restrictions is remarkable, Brother Li'),('742:55','在下连累了李兄',"I've dragged you into this, Brother Li"),('742:73','李兄的意思','you mean, Brother Li'),('743:9','还需李兄帮助一二',"I'll need your help, Brother Li"),('743:11','李兄可以先行离去','you can leave first, Brother Li'),('743:38','多亏李兄','thanks to you, Brother Li'),('745:10','李兄寻找就是','Go ahead and look, Brother Li'),('745:25','李兄好意在下心领','I appreciate your kindness, Brother Li'),('745:25','麻烦李兄了','ask for your help'),('764:54','李兄的意思','you mean, Brother Li'),('844:43','多谢李兄','Thank you, Brother Li')]:
    # Exact complete-span selection, never automatic paraphrase by the generator.
    if k!='844:43':phrase('R03-LI-PHRASE',725,k,zh,en)

# R03 倩梅: exact 68 occurrences. Self pronouns deliberately differ from address/name.
qc=mapping('''1150:48=I
1150:50=I
1150:55=I
1151:2=I|my
1151:3=Qianmei
1151:4=me
1151:5=Qianmei
1151:6=me|I
1151:16=me
1151:20=me
1151:21=you
1151:28=you
1151:38=Qianmei
1152:13=my
1152:15=I
1152:17=I
1152:19=I|I|I|my
1152:24=my
1152:26=my
1152:34=I|my
1152:54=me
1152:56=me|I|my
1152:59=I
1152:61=my
1154:15=I
1154:36=I
1154:37=I
1155:1=I
1155:3=me
1155:55=Qianmei
1155:58=you
1155:60=Qianmei
1155:61=Qianmei
1255:17=me|me
1255:19=I|me|I
1255:25=I
1255:31=me|I
1255:36=I|my
1255:38=I
1255:40=me|I|I
1255:41=I|my|I|me|I
1255:44=I|I
1256:8=me|me|I
1283:50=Qianmei
1302:63=Qianmei
1668:24=Qianmei''')
tokens('R03-QIANMEI',969,'qianmei-short-all','(?<!李)倩梅','UNSPECIFIED',qc,role='explicit self-pronoun or intimate name; listed per occurrence',note='I/me/my只在李倩梅自己的话语；第三人称与称呼保Qianmei；修饰关系按共享构式消费的/之，不加姓名所有格。')
for k,zh,en in [('1151:3','倩梅过奖','You flatter me, Qianmei'),('1151:5','倩梅你三个问题','your three questions, Qianmei'),('1155:58','与倩梅相遇','meet you, Qianmei'),('1155:61','倩梅二字，非你可以出口之称','You have no right to call me Qianmei')]:phrase('R03-QIANMEI-PHRASE',969,k,zh,en)
for k,zh,en in [('1151:2','倩梅之惑','my doubts'),('1152:13','为倩梅解惑','clear up my doubts'),('1152:19','倩梅长久之迷惑','my long-standing doubts'),('1152:24','为倩梅解惑','clear up my doubts'),('1152:26','倩梅第一个问题','my first question'),('1152:34','倩梅问的问题','the question I asked'),('1152:56','为倩梅解惑','clear up my doubts'),('1152:59','倩梅身上丹药','the pills I carry'),('1152:61','倩梅第二个问题','my second question'),('1255:19','我倩梅','me'),('1255:36','在倩梅心中','in my heart'),('1255:41','倩梅头发的颜色','the color of my hair')]:phrase('R03-QIANMEI-PHRASE',969,k,zh,en)
for k in ['1155:57','1155:59','1155:61']:phrase('R03-YANG',3194,k,'杨道友','Fellow Cultivator Yang','polite but distancing address, not lover; rebuke remains rebuke')

# R03 short title-family interfaces.
tokens('R03-SONG', [1451,1452], 'mei-song-all','宋尊','Venerable Song',role='short title, no insertion of Tian or Great Heavenly')
phrase('R03-SONG-PHRASE',[1451,1452],'2045:49','宋尊的后人','a descendant of Venerable Song','real genitive relation')
tokens('R03-JIN-DAXIAN',[1026,1407],'expanded-known-forms','金彪大仙','Great Immortal Jinbiao',role='expanded appellation; Jinbiao is a name component, not a surname')
for k in ['1932:55','1933:9']:phrase('R03-JIN-DAXIAN-SELF',[1026,1407],k,'你家金彪大仙','I, your Great Immortal Jinbiao','boastful self, subject takes first-person agreement')
phrase('R03-JIN-SURNAME',[1026,1407],'1934:10','老子姓刘，以后就叫刘金彪','My surname is Liu. From now on, call me Liu Jinbiao','explicit local naming declaration; Jin in Jin Daxian is not a surname')
tokens('R03-XIAOBIAO',1026,'expanded-known-forms','小彪子','Little Biao',role='diminutive nickname; address, third person or quoted unwanted name')
phrase('R03-XIAOBIAO-QUOTE',1026,'1960:65','不要叫我小彪子了',"Stop calling me Little Biao!",'quoted unwanted form; keep objection')
phrase('R03-JIN-PLEA',1026,'1380:17','小彪错了，真的错了','I was wrong, truly wrong','abject first-person plea; no new stable alias')
phrase('R03-JIN-TAUNT',1026,'1380:18','金彪小宝贝','my little darling Jinbiao','Xu mocking/coercive address; not narrator affection')
for k in ['1992:20','1992:21']:
    for m in re.finditer('(?<!刘)金彪',texts[a(k)]):add('R03-JINBARE',1026,k,m.start(),m.end(),'Jinbiao','given-name component; not 金彪子 exact use')
for k in ['1128:49','1130:23','1131:18']:phrase('R03-SONG-UNCLE',3326,k,'宋叔','Uncle Song','first two vocative; last absent third person; no blood relationship inferred')
for k in ['1318:6','1349:12']:phrase('R03-ZHONG',1098,k,'钟是小钟的钟，洪是小洪的洪','Zhong as in Little Zhong, Hong as in Little Hong','comic tautological name explanation, not lexical etymology')

# R02 王平. The sole disputed occurrence is explicitly withdrawn, retaining source text.
pc=groupmap([('674:32 676:37 677:20 680:35 689:34 1578:33','I'),('675:34','me'),('675:37',['me','I'])])
tokens('R02-PING',676,'xu-ping','平儿',"Ping'er",pc,{a('1594:35'):'unresolved-referent-withdraw-NOM-000676-positive-binding'},'parental name / self-pronoun / one unresolved source reading')
phrase('R02-PING-MOTHER',676,'675:25','平儿她娘',"Ping'er's mother",'true relationship genitive; source 她 retained in Chinese, no silent correction')

# R02 周茹: 51 paragraph family, including fear, pleading, identifying predicate and a slip.
rc=groupmap([('345:33 390:43 664:50','me'),('345:58 389:31 389:36 389:43 389:57 390:41 391:10 455:34 455:36 596:44 596:50','I'),('389:34',['I','I','I']),('389:49 389:55',['I','me']),('390:35 1109:26',['I','I']),('454:42','my'),('390:48','I'),('390:61','I'),('1579:23',"little Ru'er")])
# Actual short-form lexemes only; do not match full name 周茹.
for r in packetrows['ruer-all']:
    if 'text' not in r:continue
    k=r['anchor'];ms=list(re.finditer('小茹儿|茹儿',r['text'])); vals=rc.get(k)
    if vals is None:vals=["little Ru'er" if m.group()=='小茹儿' else "Ru'er" for m in ms]
    elif isinstance(vals,str):vals=[vals]*len(ms)
    assert len(ms)==len(vals),(k,len(ms),vals)
    for m,v in zip(ms,vals):add('R02-RU',454,k,m.start(),m.end(),v,'self-pronoun only at explicitly listed speech/inner anchors; otherwise child name')
for k,zh,en in [('345:28','婉……茹儿小姐',"Miss Wan… Miss Ru'er"),('389:35','小茹儿不是怪物，不是',"You're no monster, little Ru'er. No."),('390:48','叔叔，小茹儿在你眼中，难道只是一具让婉儿姐姐苏醒的躯体么',"Uncle, am I only a body for Sister Wan'er to awaken in?"),('390:61','它比小茹儿幸福',"It's luckier than I am"),('1579:23','我是周茹……我是小茹儿',"I'm Zhou Ru… your little Ru'er…")]:phrase('R02-RU-PHRASE',[454,224] if k=='390:48' else 454,k,zh,en)
for ix in [0,1]:phrase('R02-RU-FEAR',454,'389:34','小茹儿是个怪物',"I'm a monster",'frightened child self, not third-person account',occ=ix)
for k in ['389:36','389:43']:phrase('R02-RU-FEAR',454,k,'小茹儿害怕',"I'm scared",'frightened child self')
phrase('R02-RU-POSSESSIVE',454,'454:42','茹儿的修炼进展','my progress in cultivation','true first-person possessive')
phrase('R03-LI-PHRASE',725,'844:51','以李兄的资质','With your talent, Brother Li','second-person possessive, not third-person or comparison')

# R02 婉儿 self-voice; R05 already named Mu Bingmei and following Liu Mei claim remain separate.
for k in ['144:26','393:45']:
    for m in re.finditer('婉儿',texts[a(k)]):add('R02-WAN',[224,226],k,m.start(),m.end(),'I','Li Muwan self-reference; 393 speech emerges through Zhou Ru, not Zhou Ru self')
phrase('R02-WAN-PHRASE',[224,226],'144:26','婉儿此生阵法巅峰之作','the finest formation I have ever made','self possessive, not third-person Wan’er; consumes whole attributive phrase')
for ix,oid in enumerate(['WANER-111','WANER-112']):
    row=phrase('R05-MU',[915,224,226],'1251:4','婉儿妹妹','little sister Wan\'er','Mu Bingmei explicitly named in 1251P1/P3; affectionate reference to Wan’er while addressing Wang Lin; not biological sisterhood',occ=ix)
    row['inherited_occurrence_id']=oid
phrase('R05-MU',[85,676],'1251:5','柳眉','Liu Mei','next-sentence claimed identity and claim to be Wang Ping’s mother; distinct from P1/P3 narratorial Mu Bingmei naming',note='不把母亲自称提升为本段无条件叙述事实；不因它抹去前文木冰眉已具名。')
for k in ['1251:1','1251:3']:phrase('R05-MU',915,k,'木冰眉','Mu Bingmei','already named by narrator here; not an undisclosed speaker')
phrase('R05-MU-CLAIM',[85,676,915],'1251:5','我，就是柳眉，王平的母亲',"I am Liu Mei, Wang Ping's mother",'Mu Bingmei’s own avowal; keep within her speech, do not back-project to P4')

# R02 金彪子: full real nickname family, 15 tokens / 14 paragraphs. Given-only 金彪 stays above.
jbanchors=refs('1214:37 1252:63 1253:7 1253:9 1253:27 1267:47 1380:24 1381:8 1930:47 1932:25 1932:26 1956:32 1974:12 1992:17')
for k in jbanchors:
    for m in re.finditer('金彪子',texts[k]):add('R02-JIN',[1026,1032],k,m.start(),m.end(),'Jinbiaozi','literal nickname unit; self/title phrases override nested unit')
for k,zh,en in [('1214:37','老夫刘金彪！道号金彪子','I am Liu Jinbiao! My cultivation name is Jinbiaozi'),('1252:63','老夫刘金彪，道号金彪子','I am Liu Jinbiao, with the cultivation name Jinbiaozi'),('1253:7','老夫刘金彪，道号金彪子','I am Liu Jinbiao, with the cultivation name Jinbiaozi'),('1253:9','金彪子前辈','Senior Jinbiaozi'),('1253:27','老夫金彪子','I, Jinbiaozi'),('1381:8','金彪子道友的这番言论','your words, Fellow Cultivator Jinbiaozi'),('1956:32','我金彪子','I, Jinbiaozi'),('1974:12','你这小小金彪子','you puny Jinbiaozi')]:phrase('R02-JIN-PHRASE',[1026,1032],k,zh,en)
for m in re.finditer('我金彪子',texts[a('1930:47')]):add('R02-JIN-PHRASE',[1026,1032],'1930:47',m.start(),m.end(),'I, Jinbiaozi','boastful self, not third person')

# Xu's 82 paragraph established family. Every anchor below was read; explicitly assign
# subject/object voice. Retaining the grotesque Grandpa claim is intentional, not kinship.
xusub=refs('419:5 439:24 497:2 715:59 718:44 718:50 795:32 921:49 948:26 948:31 948:34 948:45 1074:57 1180:46 1254:52 1318:35 1318:45 1319:15 1319:17 1332:4 1332:25 1332:29 1380:18 1956:51 1956:53 1956:61 1962:59 1974:12 1974:13 1974:23 1974:31 1992:17 1992:20 1992:21 1992:24 1992:25 1992:33')
xuobj=refs('187:24 385:17 439:26 717:38 948:3 948:16 948:33 948:55 1074:52 1078:16 1095:47 1319:12 1319:31 1319:33 1332:31 1974:24 1992:30')
xulittle=refs('610:5 717:52 718:3 794:27 794:29 850:16 922:3 948:23 948:25 1074:51 1095:56 1254:51 1318:20 1318:23 1318:26 1318:31 1380:22 1974:7 1974:8 1992:32')
xumulti={a('1318:35'):['your Grandpa Xu','I, your Grandpa Xu'],a('1318:45'):['your Grandpa Xu','I, your Grandpa Xu','your Grandpa Xu','I, your Grandpa Xu'],a('1380:18'):["your Grandpa Xu's",'I, your Grandpa Xu','I, Grandpa Xu'],a('1962:59'):['your Grandpa Xu','I, your Grandpa Xu'],a('1992:17'):['I, Grandpa Xu','your Grandpa Xu'],a('1992:33'):['your Grandpa Xu','I, Grandpa Xu']}
littlemulti={a('718:3'):['I, Little Xu','my'],a('794:27'):['my'],a('1074:51'):['me, Little Xu'],a('1095:56'):['I, Little Xu','me, Little Xu'],a('1974:8'):['my']}
xuinner=refs('591:34 795:32 921:49 948:16 948:26 948:31 948:33 948:34 948:45 948:55 1180:46 1318:35 1318:45 1974:12 1974:13 1974:31 1956:32')
for r in packetrows['xu-ping']:
    if 'text' not in r:continue
    k=r['anchor'];pat='(?:你家|他家)?(?:许爷爷我?|许大爷)|我小许子|小许子我?|小徐子我?'
    ms=list(re.finditer(pat,r['text']))
    if not ms:continue
    islittle=['小许子' in m.group() or '小徐子' in m.group() for m in ms]
    if any(islittle):
        assert all(islittle),(k,[m.group() for m in ms])
        if k==a('1556:36'):vs=['Little Xu']*len(ms);role='other character addressing Xu'
        elif k==a('1956:32'):vs=['Little Xu','Little Xu'];role='Liu Jinbiao inwardly referring to / addressing absent Xu'
        else:
            assert k in xulittle,(k,'not explicitly read-assigned Little Xu')
            vs=littlemulti.get(k,['I, Little Xu']*len(ms));role='servile Xu self-reference; exact first-person construction'
    else:
        if k in refs('1319:8 1319:28 1319:29'):vs=['Grandpa Xu']*len(ms);role='followers’ reported adulation, third person'
        elif k==a('1380:17'):vs=['Grandpa Xu']*len(ms);role='Liu Jinbiao pleading to Xu; vocative and second-person appeal'
        elif k==a('591:34'):vs=['I, your Grandpa Xu']*len(ms);role='Xu inward boast; not spoken aloud'
        elif k==a('569:39'):vs=['Your Grandpa Xu']*len(ms);role='interrupted self-appellation; overridden by complete correction phrase'
        else:
            assert k in xusub+xuobj,(k,'not explicitly read-assigned Grandpa Xu')
            vs=xumulti.get(k,['I, your Grandpa Xu' if k in xusub else 'your Grandpa Xu']*len(ms));role='Xu boastful first-person subject' if k in xusub else 'Xu boastful self as object; your Grandpa Xu'
    assert len(ms)==len(vs),(k,[m.group() for m in ms],vs)
    for j,(m,v) in enumerate(zip(ms,vs)):
        if v=='your Grandpa Xu':v='me, your Grandpa Xu'
        if m.group().startswith('他家'):v='me, Grandpa Xu' if k==a('948:16') else 'I, Grandpa Xu'
        if m.group() in ['许爷爷我','许爷爷']:v=v.replace('your Grandpa Xu','Grandpa Xu')
        if k==a('439:26'):v='I, your Grandpa Xu'
        if k==a('948:26'):v='I, your Lord Xu' if j==0 else 'my'
        if k==a('1380:17') and j==1:v='you, Grandpa Xu'
        if k==a('1992:17') and j==0:v='I, your Grandpa Xu'
        add('R02-XU',220,k,m.start(),m.end(),v,role, note=('内语。' if k in xuinner else '喃喃自语，可发声。' if k==a('718:44') else '神念传话。' if k==a('1992:33') else '')+'Little Xu是卑称；Grandpa Xu是狂言，均非真实祖孙。谓语随实际英语主语，姓名span不另加I。')
for k in ['388:34','419:2','569:39','569:47','571:55','584:52']:
    phrase('R03-XU-BROTHER',220,k,'许哥哥','Brother Xu','388 other voice; 419/569 self flirt; 571 inner; 584 imagined counterfactual speech')
for k in ['419:2','569:47','571:55','584:52']:
    phrase('R03-XU-BROTHER-SELF',220,k,'你家许哥哥','I, your Brother Xu','flirtatious self; 571 internal address; 584 wholly counterfactual imagined quotation')
phrase('R03-XU-CORRECTION',220,'569:39','你家许爷爷……恩，许哥哥来了','Your Grandpa Xu… ahem, your Brother Xu is here!','grandiose self corrected to flirtatious self; whole span')
phrase('R03-XU-HU',220,'591:34','你若能成，老子以后不姓许，老子姓虎，叫虎立国',"If you manage it, I'll give up the surname Xu, take Hu, and call myself Hu Liguo!",'conditional mock renaming; not an adopted alias')
phrase('R02-XU-CORRECTION',220,'1318:31','比你家许……呃，比我小许子','than your Xu… er, than me, Little Xu','interrupted boast; do not supply omitted 爷爷')

# R06: human-classified, exhaustive 48 paragraphs / 52 inherited item mappings.
lvroutes={}
for keys,route,reason in [
 ('1132:27','historical-original-NOM-000955','吕烟菲追述师尊的师叔；原主历史叙述。'),
 ('1132:38 1152:55','borrowed-name-interface-NOM-000956','王林当场借用本名；不得将借名行为记成原主在场。'),
 ('1144:29','attributed-title-and-identity-interface-NOM-000956','吕烟菲对当前来人的身份/师叔祖称谓判断。'),
 ('1160:5','character-belief-interface-NOM-000956','吕烟菲内语及设想对当前来人的归属。'),
 ('1177:41 1248:12 1261:44 1274:13 1274:24 1275:21','address-interface-NOM-000956','当场呼名当前借名者；英语保Lü Zihao。'),
 ('1236:19','mixed-historical-record-and-current-attribution','原主封山记录被拿来解释眼前来人；同一表层保双层，不拆成两条净用例。'),
 ('1236:21 1236:22 1236:23 1237:27 1242:12 1246:5 1247:44 1255:31 1255:49','reported-name-or-claim-interface-NOM-000956','人物报告、议论、名声或引用；不升级为原主在场事实。'),
 ('1236:24 1236:52 1237:25 1238:23 1241:47 1247:29 1247:48 1261:45','current-scene-name-interface-NOM-000956','当前场景的借名叙述/人物注意；仍只输出当地名，不提前改王林。'),
 ('1237:7 1237:29 1237:31 1255:29 1276:36','question-interface-NOM-000956','问名、实力或形貌问题；问句不是确认原主身份。'),
 ('1237:8 1237:30 1237:46 1247:45 1275:41','inference-interface-NOM-000956','猜测/估量或人物自信认定，保其声源与确定度。'),
 ('1238:27 1262:16','hypothetical-interface-NOM-000956','条件或反事实判断，不变成已发生事实。'),
 ('1247:43','inscribed-name-interface-NOM-000956','题名文字本身；不把名称替换成本体身份。'),
 ('1274:2 1274:3 1274:4','death-report-interface-NOM-000956','死讯、疑问与转述的层次；不叙述成原主实死。'),
 ('1274:25','recognition-and-accusation-interface-NOM-000956','两次称名分别在认出与指控中；保人物判断。'),
 ('1275:33','second-person-challenge-interface-NOM-000956','你吕子浩是当面挑战，不作第三人称。'),
 ('1499:41','explicit-local-name-equation-interface-NOM-000956','本段原文已明确吕子浩/王林同指，可随本段表述；不得倒填早段。')]:
    for k in refs(keys):assert k not in lvroutes;lvroutes[k]=(route,reason)
lvrows=[x for x in jl(G1/'use-map.jsonl') if x['item_id']=='NOM-000955']
assert len(lvrows)==52 and len({x['source']['anchor'] for x in lvrows})==48
for x in lvrows:
    s=x['source'];k=s['anchor'];route,reason=lvroutes[k];st,en=s['span_0_based']
    row=add('R06-LV',955,k,st,en,'Lü Zihao','historical / borrowed-name / quoted / inferred use as specified',route,reason)
    row['inherited_candidate_id']=x['candidate_id'];row['interface_item_id']='NOM-000956' if route!='historical-original-NOM-000955' else ''
phrase('R06-LV-PHRASE',955,'1275:33','你吕子浩认为自己是什么人','Who do you think you are, Lü Zihao?','second-person challenge','second-person-challenge-interface-NOM-000956')
phrase('R06-LV-GUESS',955,'1237:8','弟子不知晓此人姓名，但猜测，应是吕子浩',"I don't know his name, but I suspect he is Lü Zihao",'character uncertainty retained; respectful disciple answering','inference-interface-NOM-000956')
phrase('R06-LV-TITLE',955,'1144:29','师叔祖吕子浩',"Lü Zihao, my master's martial uncle",'Lü Yanfei’s attributed lineage title; nominal apposition; not actual original person’s presence','attributed-title-and-identity-interface-NOM-000956')

# English role metadata follows the EXPLICIT authored choice, never a semantic guess.
for d in D:
    if d['family']=='R03-LI':
        d['role']='excluded other Li; no 725 identity assigned' if d['route'].startswith('excluded') else 'absent third-person reference' if d['anchor']==a('758:1') else 'vocative; imperative has implicit you' if d['english']=='Brother Li' else 'second-person object/subject' if d['english']=='you' else 'second-person possessive' if d['english']=='your' else 'covered by explicit longer naming phrase'
    if d['family']=='R02-XU':
        if d['english']=='my':d['role']='Xu first-person possessive, not nominal subject'
        elif d['english'].startswith('I,'):d['role']='Xu first-person subject, including an embedded clause; appositive nickname'
        elif d['english'].startswith('me,'):d['role']='Xu self as object/complement; appositive nickname'
        elif d['english']=='you, Grandpa Xu':d['role']='Liu Jinbiao’s appeal to Xu, second-person object'
        elif d['english'].endswith("'s"):d['role']='Xu self-possessive naming phrase'

def finalize():
    # Longest AUTHOR-SELECTED naming spans consume their contained name records.
    # This only removes duplicate output; it neither invents wording nor chooses identity.
    chosen=[];cover=[]
    for d in sorted(D,key=lambda x:(-(x['span_0_based'][1]-x['span_0_based'][0]),-int(x['delta_id'][1:]))):
        found=[x for x in chosen if x['anchor']==d['anchor'] and x['span_0_based'][0]<=d['span_0_based'][0] and x['span_0_based'][1]>=d['span_0_based'][1]]
        if found:
            assert len(found)==1; target=found[0]
            target['item_ids']=sorted(set(target['item_ids']+d['item_ids']))
        else:chosen.append(d.copy());target=chosen[-1]
        cover.append({k:d[k] for k in ['delta_id','family','item_ids','anchor','span_0_based','surface','route']}|{'selected_delta_id':target['delta_id'],'inherited_candidate_id':d.get('inherited_candidate_id','')})
    chosen.sort(key=lambda x:(x['anchor'],x['span_0_based'][0],x['delta_id']))
    for d in chosen:
        assert d['surface']==texts[d['anchor']][slice(*d['span_0_based'])]
        assert d['english'] and 'UNSPECIFIED' not in d['english']
    for prev,cur in zip(chosen,chosen[1:]):
        assert prev['anchor']!=cur['anchor'] or prev['span_0_based'][1]<=cur['span_0_based'][0],('partial overlap requires P decision',prev,cur)
    lines('use-delta.jsonl',chosen)
    lines('coverage-map.jsonl',sorted(cover,key=lambda x:x['delta_id']))
    cr=list(csv.DictReader((C/'item-review.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    impacted={r['item_id']:r['C_cases'] for r in cr if r['C_cases']}
    assert len(impacted)==27
    old=jl(P/'item-decisions.jsonl');new=[]
    for original in old:
        d=json.loads(json.dumps(original));i=d['item_id']
        d['producer_task_id']=TASK;d['producer_model']='GPT-6 Astra/xhigh';d['artifact_status']='bounded-rework P selection; frozen only at handoff; not accepted'
        d['inherited_from']={'path':str((P/'item-decisions.jsonl').relative_to(ROOT)).replace('\\','/'),'sha256':sha(P/'item-decisions.jsonl'),'producer_task_id':original['producer_task_id'],'item_id':i,'scope':'base selection, unchanged six-test reasoning, pronunciation, Chinese limits and unaffected local uses; explicit rework overrides below take precedence'}
        d['source_explanation_revision']='source-notes.md; preserves original access dates and evidentiary ownership'
        if i in impacted:
            ds=[x for x in chosen if i in x['item_ids']]
            assert ds,i
            d['bounded_rework']={'C_cases':impacted[i].split(';'),'selected_delta_ids':[x['delta_id'] for x in ds],'use_delta':'use-delta.jsonl','coverage':'coverage-map.jsonl','precedence':'consume each selected complete span once, including any inherited name span inside it; exact local identity routes override P/g1/g2/i matching rows; all unmatched uses and valid exclusions remain inherited'}
            # Old broad local rules remain traceable in the locked ancestor, not as
            # simultaneous live instructions contradicting this exact overlay.
            d['inherited_local_use_boundary']={'source_field':'local_use_overrides and locked_short_form_decisions in inherited_from','retained':'all unaffected anchors/surfaces and the five basic appellation stems','superseded':'blanket name-only treatment for the R01–R06 explicitly enumerated families and statements contradicted in this row'}
            d['local_use_overrides']=[{'delta_id':x['delta_id'],'anchor':x['anchor'],'span_0_based':x['span_0_based'],'surface':x['surface'],'english':x['english'],'route':x['route']} for x in ds]
            if i in ['NOM-000085','NOM-000224','NOM-000226','NOM-000676','NOM-000915']:
                d['disclosure_boundary']=original.get('disclosure_boundary','')+' 本次R05优先：1251P1/P3已由叙述具名Mu Bingmei，P4由她称little sister Wan\'er，P5才有Liu Mei／Wang Ping之母的自我申明；不把自称提前写入P4。'
            if i=='NOM-000224':
                d['disclosure_boundary']='1251P1/P3木冰眉已具名；P4是她的婉儿妹妹；P5才有柳眉／王平母亲自我申明。1395P60同形少女仍排除于本item。144P26与393P45为李慕婉自述，后者借周茹身体发声。'
                d['six_tests']['false_association']='保持1395少女异主排除；1251木冰眉已具名与后一句自我申明分开；不将借身声源混作周茹本人。'
            if i=='NOM-000676':
                d['disclosure_boundary']+=' 1594P35的平儿保Ping\'er工作表层，撤出王平普通正向绑定，指向不协调未决，不新加王林alias或M1补丁。'
            if i=='NOM-000955':
                d['whole_book_use_binding']['producer_disposition']='52 original mappings are now explicitly rerouted by R06 in coverage-map.jsonl; one historical original occurrence, one mixed historical/current attribution occurrence, and 50 interface occurrences. No blanket positive assignment to original person. Interface 956/Wang Lin is not accepted here.'
                d['disclosure_boundary']+=' 1236P19兼旧记录与眼前解释；1237P8是猜测；当地Lü Zihao不擅换Wang Lin；1499P41仅承本段明言同指。'
            if i=='NOM-001407':
                d['six_tests']['sound']='English honorific plus short appellation component Jin, not a surname. 1934P10 explicitly gives surname Liu. Expanded Jinbiao title is separately bound.'
            if i=='NOM-000554':
                d['n2_sources'].append('P0080-RW-ZHENREN-YALE-20261006')
                d['local_title_source_limit']='source-notes.md: one newly visited primary scholarly English use for perfected persons/zhenren; inherited Chinese title sense only; no identity or hierarchy inference'
            d['decision']='retain base choice; apply explicit bounded R01–R06 literary rework; unaccepted'
        else:
            # Verify that the 253 inherited substantive objects were not rewritten.
            check={k:v for k,v in d.items() if k in original and k not in ['producer_task_id','producer_model','artifact_status']}
            assert check=={k:v for k,v in original.items() if k not in ['producer_task_id','producer_model','artifact_status']}
        new.append(d)
    assert len(new)==280 and len({x['item_id'] for x in new})==280
    assert all(x['producer_selected_english']==y['producer_selected_english'] for x,y in zip(old,new))
    assert 'NOM-000005' not in {x['item_id'] for x in new}
    lines('item-decisions.jsonl',new)
    # Concrete family conservation, not a claim of complete global nomenclature QA.
    expect={'R03-LI':(43,40),'R03-QIANMEI':(68,46),'R03-SONG':(14,12),'R03-JIN-DAXIAN':(11,7),'R03-XIAOBIAO':(7,7),'R02-PING':(44,40)}
    for f,(n,p) in expect.items():assert (families[f]['surface_records'],families[f]['paragraphs'])==(n,p)
    exact={}
    for f in ['R01-ANCESTOR','R03-LI','R03-QIANMEI','R03-SONG','R03-JIN-DAXIAN','R03-XIAOBIAO','R03-JIN-PLEA','R03-JIN-TAUNT','R03-JINBARE','R03-SONG-UNCLE','R03-ZHONG','R03-XU-BROTHER','R03-XU-HU','R02-PING','R02-RU','R02-XU','R02-JIN','R06-LV']:
        ds=[x for x in D if x['family']==f];exact[f]={'records_before_phrase_coalescing':len(ds),'paragraphs':len({x['anchor'] for x in ds}),'routes':dict(collections.Counter(x['route'] for x in ds)),'coverage_ids':[x['delta_id'] for x in ds]}
    assert (exact['R06-LV']['records_before_phrase_coalescing'],exact['R06-LV']['paragraphs'])==(52,48)
    assert (exact['R02-XU']['paragraphs'],exact['R02-JIN']['records_before_phrase_coalescing'],exact['R02-JIN']['paragraphs'])==(82,15,14)
    assert exact['R03-JINBARE']['records_before_phrase_coalescing']==3
    assert sum(v for k,v in exact['R06-LV']['routes'].items() if k.endswith('interface-NOM-000956'))==50
    out('reading-scope.json',{'producer_task_id':TASK,'new_to_this_P_body_paragraphs':len(texts),'new_to_project_reading_claim':False,'new_independent_headings_read':0,'reading_packets':{f:{'records':len(packetrows[f]),'actual_text_records':sum('text' in r for r in packetrows[f]),'path':str((C/f'read-packets/{f}.jsonl').relative_to(ROOT)).replace('\\','/')} for f in PACKETS},'additional_explicit_manifest_anchors':extra,'read_body_anchors':sorted(texts),'inherited':{'old_P_items':280,'basic_choices_retained':280,'no_new_rework_items':253,'bounded_rework_items':27,'g1_candidate_mappings':4700,'g2_candidate_mappings':15418,'waner_supplement_records':245,'C_audit_rows':20363,'C_body_paragraphs_read_by_C_not_this_P':740,'C_headings_read_by_C_not_this_P':6,'i_limit':'i locked outputs only, no helper input lock; root-confirmed bridge inherited, no reconstruction claimed'},'explicit_family_scope':exact,'scope_limit':'read paragraph union is 456, not a new net-use total; heading snippets without text are not counted as actual heading reading; maps include exclusions and overlapping family observations'})
    out('build/validation.json',{'producer_task_id':TASK,'items':280,'same_basic_choices':280,'unaffected_substantive_rows_unchanged':253,'bounded_rework_items':27,'selected_nonoverlapping_delta_records':len(chosen),'coverage_records_including_phrase_observations':len(cover),'every_coverage_record_has_one_selected_delta':all(x['selected_delta_id'] in {y['delta_id'] for y in chosen} for x in cover),'exact_span_assertions':True,'no_overlapping_selected_spans':True,'required_family_counts':expect,'lv_original_mapping_ids':52,'lv_unique_body_paragraphs':48,'lv_route_counts':exact['R06-LV']['routes'],'read_body_paragraphs':len(texts),'formal_pipeline_or_acceptance_run':False,'limit':'deterministic identity/anchor/coverage conservation only, no independent literary review or formal package QA'})
    print(json.dumps({'items':280,'delta':len(chosen),'coverage':len(cover),'read_paragraphs':len(texts),'lv_routes':exact['R06-LV']['routes']},ensure_ascii=False))

if __name__=='__main__':finalize()
