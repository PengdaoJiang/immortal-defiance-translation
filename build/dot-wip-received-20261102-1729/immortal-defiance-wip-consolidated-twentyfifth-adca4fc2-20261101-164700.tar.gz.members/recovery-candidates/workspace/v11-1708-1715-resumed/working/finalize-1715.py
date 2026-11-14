from pathlib import Path
import json,hashlib,shutil
b=Path(__file__).resolve().parents[1];r=b.parent/'immortal-defiance-translation';d=r/'data/editorial/m5/local-20261101/v11-1708-1715';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest().upper();f=b/'final/SU-001715.json';assert not f.exists();shutil.copyfile(b/'working/selfchecked-SU-001715.json',f);x=json.loads(f.read_text());a=json.loads((b/'candidates/SU-001715.json').read_text());assert [i+1 for i,(o,n) in enumerate(zip(a['segments'],x['segments'])) if o!=n]==[6,13,21,26,44];assert all(a[k]==x[k]for k in a if k!='segments')
for path in ['local-surfaces-05/producer/carriers.jsonl','local-culture-01/producer/objects.jsonl']:
 for l in(d/path).read_text().splitlines():
  c=json.loads(l)
  if c.get('field')=='chapter_title_en': assert x['chapter_title_en']==c['en'];continue
  z=x['segments'][int(c['source_paragraph_id'][-4:])-1];assert z['en']==c['en'] and z.get('notes','')==c['notes']
assert [i+1 for i,s in enumerate(x['segments'])if 'notes'in s]==[28,36]
assert f.read_bytes()==(b/'working/qa-units/SU-001715.json').read_bytes();q=b/'qa-1715-reception.json';shutil.copyfile(b/'qa-complete432.json',q)
chain=['local-surfaces-05/producer/1715-P28-P36-P.md','local-surfaces-05/producer/carriers.jsonl','local-surfaces-05/counter-review/1715-P28-P36-C.md','local-surfaces-05/adjudication/1715-P28-P36-A.md','local-culture-01/producer/1715-deer-hunt-P.md','local-culture-01/producer/objects.jsonl','local-culture-01/counter-review/1715-deer-hunt-C.md','local-culture-01/adjudication/1715-deer-hunt-A.md'];locks='\n'.join(f'- {p}: {(d/p).stat().st_size} B/{H(d/p)}'for p in chain)
s=f'''# SU-001715《逐鹿的资格！！》完整 M5 draft 生产说明

真实原P /root/resume_1315_1322_drafts，2026-11-01 UTC；显示第1725章，Qualified to Join the Hunt!，完整54段。拟正式 data/editorial/m5/local-20261101/v11-1708-1715/production-SU-001715.md。root唯一formal安装/receipt/Git；本章两个局部链的5对象接受不是整54全章accepted，其他49段及本职差分仍原作者责任。1713不得因同批QA或本章ready连放。

## 源、最终组合与有效全读

native14:14:53实际生成的current critical为准：global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0，unit68DB7F002BD05D20857476CA3DAD7E641978AACCA9E99731AB7BB46A8CCDDB7C。源历史 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD、source-units-8E0A7047DCB2.jsonl 8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。heading/unit patch空不推全章无patch：P13实际PATCH-GLOBAL-0120化做→化作，规则15:17实际读，本次当前generated已化作。四正文局部与题头无patch，中文原面不改。

15:33:35全部54源真实读，15:37:03全英文成；15:41:51全部逐段源英核，15:42:23独立连续英文54段全读。独立是本人另轮读法，不假不同审者。原selected工作稿被当作held而非ready，原完整读责沿用，不因今天新A到而重复全文。

15:57:33本人实际全文读两个正式C、两个正式A所有正文、注态、竞争与限定；以下逐项消费，不只读表格。最终 final/SU-001715.json {f.stat().st_size} B/{H(f)}，全字节同15:42:48既有效selfchecked/native输入，未为A另改句。已机械逐字段与2源面carrier及3文化object核同。P28/P36各整必注保，P53/P54文学无注在native缺notes键，题头没有新增伪段号/读者注。章级notes只指本生产说明，非文学脚注。

原candidates/SU-001715.json18866B/C9FFBB5AD508AB810EBDD8BB335AEA5F28A648E1DC8D5E8096879FE676D1E003留存；最终只5个未冻非joint en字段变化：P6万物/苍穹并列去beneath的空间从属；P13大袖动作去另造force实体，并在连续读清理swept/sweeping重复；P21删its防本源人格化有自己的insight；P26 a→an冠词；P44otherhalf→otherpart免未证等分。其他49段、所有注/题/源ID/status/章级notes等原字节保，5处不冒局部A签核。首次JSON前原工作英文三处PrimordialSpirit曾误入，已按实际current221恢复originalspirit，未冻结、不假造原锁，更未污染已装1711。

## 两条真实独立链及完整锁

C均 /root/review_1715_local_joints；A均 /root/adjudicate_1715_local_joints；本人P与二者三身份互异，两scope各自完整输出、互不代签。root明报各本人formal cmp冻结，现原P实读准确字节。相对本批：
{locks}

文化研究 data/research/m5/local-20261101/1715-deer-hunt-P-sources.md1885B/CB0C8E73D42C662C8621086472CADA780FAF292D0E379AAB4FB2B90C5359F484，P实访问15:34–35；C/A各自独立开原站的责任不合并为P新访问。其他历史研究仍各真实责任。

## P28：局部失算读法准，不是源字已校

原完整EN188B/9A8AF7901AD3410E37B90E8EEA13AD46FF9949A63C14D05C2C7A955F4BFAC435，mandatory注201B/0255D4E028FE737F8B482273B76FDBC1B22D9D1A215C973D5E46D9D579EA5E3A，源37953DB25775DC1C74DE535417404D9FBCE8348EB954B9419D88DC8943FC1E4D。原联合全准，无后继。

算出了第二次字面算得结果的正向可能真实存在，不能译成失算后回头宣源就是算错。独立C/A的核心支持是同句“但却最终”从算天/地/万古收回王林，紧邻P29两个没有算到且终不明白，P30–31疑问/迷茫展开；不仅用恐惧神色猜错字。worked out a second outcome保算出所得但需补未名outcome且和接着不理解相争；secondreckoning悬置却造一个较完整概念；beenoutwitted则强添W主动作智胜施事。当前miscalculated保T主体与反讽，带失败解释成本，A实际权衡接受。

P29两项未料到支持本地失算内容，并没有证明唯一计数公式/全书历史第二败；不把天/地两算当计数。此限制是有效终裁，不能今后用这段作详考某次失败已定第二次的索引。整注明确源无miscalculated明词，followingthetwofailures仅证据定位不是文献算账，secondreckoning为译者概括非术语。正文先有依据才可准，注不救无据改写，必须与原整句一起留。

完整英文前半seemed保一样，His terror未逐字重复眼中，少一点可见部位镜头而不变情绪主体；schemedthroughcountlessages把岁月读为延续跨度，减弱万古本身也被算计的拟人受事。A承认这些差额，不把时间修炼术凭空加回。withWangLin保对手处境而非断他已死/全生涯皆失败。作者消费这种有成本接受，不宣传逐词无损。

## P36：同次崩裂连续准，蹦跳竞争仍保

原完整EN377B/4115B00AF05F38BFF195EC3E73FCD2042DD6A645D52EE0769A1F27D32B4C50C6，mandatory注204B/DB458D7938294083BB55248D9D5F65A7D1D8BF9540C5D49331421EC7CD6BD6AB，源12B326B243B939F8CFF026460355BBD94F4C3AAF9F8CDDE9B59E57C1BC9A6E8F。原联合全准，无r2。

肉身蹦实际在源，jump/bounce并非玄幻中不可能；本地P33魂消散、P34融合破坏/身体轰然崩溃/血肉四散/2999魂爆出，P35–37惊呼与散雾展开，为as the body burst apart承同次事件提供明确支点。不是蹦崩同音自动校对，也不是现实身体不能跳而排除。若完整bodyjumped需在已瓦解之后无证补重成立体再起跳，若fragmentsbouncing又补未明施事碎片；当前不选这些而有字面蹦跳损失。as容伴随回述，不强制P36话完才第一次爆体，更不另造第二次重建爆裂。

整注给原肉身蹦、jump释义、当前bodyburst解释、P34连续依据、不改蹦为崩。末“不改”仅中文状态，不许冒英文也逐词承蹦。A接受完整注对实际损失的公开，不认证作者笔误或唯一原字。不能删注单装EN，也不能换成source typo corrected。

引语知记忆→三命做不到→死千次也不亡→方法/身份质问递进保。What did you do比明确问手段稍宽，却由前两句做到的疑问仍承达成方法，不新增另一事件；续段开引号不换W发话。次次相邻重复在a thousand times保千数收束，A没有足够证据强制表演口吃；中文没改。2999不凑三千，九十多不变准确99完成；化雾主体为散魂，不把身体变雾，所有吞过众生仍全体。Three-Life Art沿既准根，本局部不重定术或魂教义。

## 逐鹿题头/P53/P54：三完整空注对象准且互相依赖

题27B/ABBDD11DF580396DDE8F9C54D38CE12744B3CA7E98AFB9680BAAC6D78AC644B6；P53 EN139B/DB9742CF5F9D1037DB511D2B329736F030E72622C265E276F36B6BFBD367988D，源D3351E0F90C9E8D7FB4241D73236B1F0DF2D911345A332A8B7537D4245F7805F；P54 EN33B/8BC34A0164FBD9EEA9BDF5993157CD3FDE9CFE0302E84E01A71933946B8A909F，源CD32F6A55C8DFF7795E1D8FF674733E9D49A1DB9916FFE745C61B42C8165B859。三notes都是0B明确文学无注，hashE3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855；native正文缺键等值，不塞null。

MOE《重編國語辭典修訂本》逐鹿条 https://dict.revised.moe.edu.tw/dictView.jsp?ID=118254&la=0&powerMode=0 实读L29–32支持猎鹿作争夺政权传统喻、词条列史记出处；本P/C/A证据层级各止该辞典，不冒另读史记全文/最早用例或作者直接借韩信情节。小说P54自己将鹿指第三魂，传统背景与本地所指必须分层；不能把帝位/秦/中原/皇权合法性贴成第三魂的制度。

题QualifiedtoJointheHunt保能力资格，不是deserving道德应得或right正当权利；Join不添授证者/正式竞赛规程。标题形容词宣告稍硬、一个感叹号替中文双叹保基本宣告，不拿它作平淡摘要。标题省鹿是文化识别损失，但末两段回收deer，非孤立标题文化自足；不能以后只摘题便用本A说无损。APlaceintheHunt真竞争较轻快却像已分席位，TheHuntforSupremacy加未揭最高权力目标；并非所有替案错误，而此局部不必返修。

P53withnetherbeast是实力支撑，nolongergearedanyone的强断实为叙述者（实际正文为no longer feared anyone，本文无改稿），范围in thisAbodeWorld不扩界外/不死/无伤；Onlynow/truly保至此才真正具备，不把新资格说已胜。huntfordeer短暂让人想到实鹿且hunt含搜捕猎杀可能，A实际承认而接受由下段立即重指魂的化解；没有写kill/slay，不许由本准推出第三魂必杀。compete for the prize直达竞争却丢鹿回扣；chase the deer有力但像见猎物已追近景，本场还是参争资格。不是英语天然无歧义而免文化判断。

P54And that deer was the third soul直指定义、不改猜测，And只衔揭示非因果新论；thethirdsoul保源那/第三既有叙事目标，不擅指定人物身份。was是叙事时态，不说该同一后来已取消；deer不补stag雄性。末一短句才揭目标，题不前置第三魂。

无注为独立A真实文学选择：普通英语读者不会因此获得同等传统政治/典源识别，这个损失保留。但正文已足给新参争能力/具体目标，添争帝位史记注会引本场不需政治支线且需再否认硬映射，破最后揭示节奏。内部研究存档并不等于读者已读文化信息；当前三空注不是漏注，也非全书逐鹿从此一律无注许可。不同缺自释场景须自己真实判断。

## 其余正文有效本职承担与准根

完整54原双核不重复。开章蓝光碎雾/口即消接1714，W持半盘出现使T先不可置信再恐惧，盘无气息普通外观与所指恐惧两层保。P5T自称99/P10W质疑/P12T即便未完全醒也有气息是不同声口承诺，不为避免逻辑张力篡改成真正已全醒。P6天道一体/万物苍穹呼令保并列片语而不写特定新神通名；P7欲吞和P8意外崩散不替源补失败原因。P13actualpatch化作承afterimage，蓝梦袖扫而P16被击退，与上章蓝光碎雾不是固定战力排名；九/十zhang数与前后逼近次序保。

P18让道消/P25让神散/P32让魂逝三短呼令保Dao/spirit/soul不同；P20先道悟消，P21左眼火/右眼雷/眉心杀生死因果真假/瞳孔血丝禁制分处全保，P22七Origin合称，P23桶水比喻不是新法器。P26/27元神灭散肉身如凡人，P33才魂消；既源三千融合与2999残余照源留，不自行算术添3001或将无法分离删去来修逻辑。P29–30T心想为何仍能控制不当作者替他解答。P35–38法则由我定的狂怒是人物话，不认证宇宙真实全部起源。

P39W说主人，P40先古神星点消旋涡现、右手抬时光飞出才P41netherbeast；先名后披露关系的顺序不颠倒。P42人少使兽害怕程度降低仍呆滞犹豫，不改无敌勇敢；P43对它是否另一团的震疑，P44叙述说明Liandaofei神识自爆分离、久失联、99觉醒为找回这另一part，不擅两份均半。P45半盘先被投入口，P46众魂逃2999方向、P47兽长久迷茫到无情才P48W命吞；P49真吸魂，不把P48尚将完整提早为永恒能力已经全成。P50重凝修士avatar、暂不返仙界、请清水师兄别外出及将需帮忙均保未说明目的；P51疲倦抱拳离去、P52兽昔吞Liandaofei同无情，与P53转强叙述衔接，不加W此刻无疲劳/永远无敌。

既根完整读责和准确原件见正式production-shared-inputs.md17247B/D18532AE6C0A4DE81905A2FC4B603222364638F8A6989C101865BF6BF8FA86D1及已正式1711/1714说明，未把这些导航当原P/C/A替身。特别CULTURE25/NOM221原作者15:43:09实际完整currentP/C/A再核，P-CU-index27/P-CU-producer30/C-DD27及原有效U4/fullA0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3：running original spirit而非TERM词头大写；旧primordial/primal/essencespirit不可自由混用。P25神省称spirit因P26马上元神且魂到P32才另说，源短形/当地无歧义的旧许可适用，不把元神与魂全同化。

currentSPECIES29/NOM759nether beast两词小写，旧producer-inherited273/C38/全A0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163和currentPABF978416DFB7437D24FFDD558CAC5FCDE2CCC5D5A735AEB60D9D3322F8902BA/C075E52C8D4C69802E9A17C3A20EE564223F5D7FB514A665C2436A9B1402B6087/A3CBE25BA5BE93CBF831334B6912045769D6CAC559289F252AED653529F4DA9D3完整责任沿本人1510正式production-current-forms-02.md4989B/1FD903BB8335173B68732F0555D70D9AC064B2E1696A56FD45156FEB08D6D068。不复活NetherworldBeast/连写netherbeast、幽冥不强地狱，胆怯到无情不是换族根。

Liandaofei/PERSONS80 NOM1227全名whole/无已证姓氏分拆，current完整及旧L150/C87/全A3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1本人真实读；不从连云诀姓连倒灌。Seven-Colored Immortal Venerable在P12魂/P38三hun七po是T否定王林属于七彩魂系，按TITLES87 NOM1253与当前魂/整人条件，不能合PERSONS79 Seven-ColoredDaoist全体。三魂七魄只本处明言用，其他2999普通souls不全拆十份。

the HeavenlyDao当前CU已明确撤Heaven'sDao，physicalportion/whole/主人声口在本处均适用，但“主人”是W所称且随后兽揭关系，不新增外部Creator人格神。SevenOrigins中restriction Origin现ABIL33独立根、truthandillusion按OTHER93实际Origin接口，不以旧散文truth/falsity把受控根乱换。Three-LifeArt TECH124完整现P/C/A与旧适用边1711说明保，P36T断该术不能做此事是人物理解，不推全书三命术失效。AbodeWorld/ImmortalRealm/称呼SeniorBrotherQingshui等同现owner普通构式，未因透明或拼音而免真实需要审的接口。

## Native QA、无待返修与正式接收

原native session50457于15:43:19实际exit0：8稿432段valid=true、全部coverage完整/英语非空/标题有译、errors[]/warnings[]。本54final与该input原bytes同，故真实结果继承，不重跑为造新时间。报告拟正式technical/{q.name}：{q.stat().st_size}B/{H(q)}；同全批报告但不让当时1713held被机械通过解除。validation_only授权false是本候选未正式写项目，不篡改为true假接收。

本章两条文学链均准且无返修/待外证，完整54现ready。root原字节放本说明与报告后本人cmp冻结，root标准接真实exit0后本人末cmp；此前不宣已装。章说明不覆盖旧共享15:43当时held记录，也不把当前A倒填成原写作时已准。1713仍独立按其后继链接，不等待一起，也不新开下一range。
'''
s=s.replace('nolongergearedanyone的强断实为叙述者（实际正文为no longer feared anyone，本文无改稿）','no longer feared anyone的强断实为叙述者')
p=b/'production-SU-001715.md';p.write_text(s)
for p in [f,p,q]:print(p,len(p.read_bytes()),H(p))
