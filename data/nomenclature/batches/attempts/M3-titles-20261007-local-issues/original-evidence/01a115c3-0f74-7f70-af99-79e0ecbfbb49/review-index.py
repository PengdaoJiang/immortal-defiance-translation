"""Reproduce C's traceability indexes and limited byte/anchor QA; no literary auto-approval."""
from audit import ROOT,JOB,AH,AY,sha
import csv,json,re,collections

group_notes={
'AH01':'支持国级country/rank构式；数字递升、数量/级别及政治转喻分开，不推个人境界。',
'AH02':'支持grade及四种仙阶头；测验/辨认/实际恢复分声源，固定类名不按持者性别另造阶。',
'AH03':'支持spell职类、叶数及祖序；术/战/灵/计划角色分开，非血亲或统一境阶证明。',
'AH04':'支持专业敬称与整体号根；称号不认证宗籍、道德或同指，竞争形依原场。',
'AH05':'支持本地姓衔/席号/关系/市井描述；不由同形合人、不由称呼补血亲或任命。',
'AH06':'支持封号、集合与制度区别；已消费AY的证据缩限及第三少帝后出纠正。',
'AH07':'支持按多义分门派/关系/地点/仪礼/比赛；短形、否认和条件按本地实际语义。',
'AH08':'支持军职与役类的中心词差异；不将现代军阶、性别、数量或亡灵机制移入。',
'AH09':'支持使者词族的派遣/驻扎/军事/授力分工；词典不证明魂授力和完整外交特权。',
'AY01':'支持三分关名、榜、集合和体验界分义；取消与未完成必须保，不能由赛名补事件。',
'AY02':'支持四圣职系、继承候选与觉醒状态分层；不同祖衔/地域职不造血亲或君权宪制。',
'AY03':'支持clan/family/lineage语义分流；同姓异族与帝王等级不由英文自动合并。',
'AY04':'支持集合复数、个人席位、妃号和伴灵角色；不补名册、婚配事实或选择已成功。',
'AY05':'支持称呼按职分/形貌/旧号/学职分流；音译与意译均须保当地披露和声源。',
'AY06':'支持本地职位与从属类别的不同头；职衔非唯一人数、永久资格或自愿关系的保证。',
'AY07':'支持敬祖、个人号根和地域/主仆/道侣关系；继授、分身与旧称不机械同人。',
'AY08':'支持各头的关系/职权/威名边界及原数原声源；天尊系列另受C01协调限制。'
}
tianzun={537,1234,1252,1272,1275,1346,1380,1381,1383,1384,1385,1386,1398,1401,1403,1410,1412,1415,1416,1419,1474,1497,1521,2692}
notes={
86:('C02','须解决509P54/P61/P63、1563P58与0080的姓名分词及上仙/真人头；不擅并86/554。'),
259:('FORM-000275','Grand Elder可留，护派职能在完整form不可删；不把多人改唯一Chief。'),
940:('FORM-000084','Sacred Venerable可留；青龙限定必须在完整form保，不能校回圣皇。'),
1272:('C01;FORM-000038','大天尊派生须协调；仙罡九阳不能删地域或补原形没有的尊；九阳非永远九位。'),
1243:('C01-reason-only','Grand Venerable本身可保；若统一改Great Heavenly系列，原以Grand Celestial解释Grand的一致性理由也须更新，不机械改本头。'),
2732:('AY-final-override','唯一有效式为the Great Emperor\'s envoy／envoy of the Great Emperor of Dianluo；AH旧人名化例句不消费。'),
1131:('third-holder','第三少帝是第三位持号人；老人任少帝反证Young/Crown Prince。'),
1506:('third-holder','第三少帝试炼=the Third Junior Emperor\'s trial，旧第三场札记已被覆盖。'),
2378:('cancelled','862P13新核取消；Six Realms不可当六次已发生轮回。'),
2392:('cross-root','Fupin仅按本地封号次位；与Zhengpin对应不造行政助手，接口不等对王林包接受。'),
2393:('paired-title','两衔共同复数，不能造Zhengfu第三号或和两先锋合并。'),
2301:('local-Chinese-note','持有者摘要须保圣天候而非圣皇；源不改。'),
2302:('local-Chinese-note','持有者摘要须保姚海青而非姚惜雪；源不改。'),
741:('gendered-class','女性固定Immortal Lord类名可保，代词仍女，不新造Lady境阶。'),
2886:('source-form','416P63术咒术可局部按人职承指；新读54–66，不宣布字已校。'),
431:('competing-form','Tianbao/Duobao/Mad Immortal按原表层；上人来源不顺带批准新合并。'),
1862:('enumeration','天一真人与长老史天籁为并列人，不能另号互并。'),
1873:('seat-vs-name','Teng Three是席号；Teng Hai/Hai\'er当地才有，父女关系不写进号。'),
2150:('relation-direction','Hongdie\'s master是红蝶的女性老师，不是Master Hongdie；后推测留疑。'),
1996:('voice','643P52新核Beware of Master；不是Be careful, Master。条件/拒认/假认师承各保。'),
2787:('eligibility','前三成为内门弟子的童子，不能改直接inner disciple。短赛事与主赛同一。'),
2834:('conditions','个人pledged follower与宗族affiliation制度不互套；献道魂只是可选一种。'),
2932:('0079-interface','titled修cultivator，不造新问鼎境；词根只协调0079实际表示。'),
2940:('place-interface','Zhuque Mountain为本稿必要接口，未发现已锁对立值前不臆报冲突。'),
588:('succession-office','vice-marshal须沿原明说继承者非助手；雷帅短称不证明晋正。'),
1960:('source-character','Lord of Ten Thousand Men属候字未决的功能译，不冒侯已确定，不补万人实兵。'),
1961:('register','长并肩王全称可保；首次随口与后次正式册封区别，不改Co-Emperor。'),
1979:('exam-status','Su为城限定，graduate为虚构考试身份，不授予未参考的王林。'),
2640:('register-risk','Space Marshal承八字席标；科幻风险可由语境限，不移入宇航军种。'),
2765:('Sanmo-interface','首仆受命关系可保；Sanmo未释本体不自添散体、游荡机制。'),
695:('source-character','Tianji保天极，不校天级、不认星极宇宙论。'),
2383:('rank-system','内殿四等/一等仅局内说明，不换算地级/二级。'),
3127:('delegated-power','emissary不含魂铠机制；授力及暂时性取源，不能将任职与本体化身等同。'),
767:('count','108集称与新增正副后110保不同场，不统一数字。'),
790:('trial-site','Thread of Sky不补峡谷；杀戮地短称与2062比喻不得混对象。'),
809:('succession','制度succession与人candidate分开；不写a succession或确定heir apparent。'),
862:('gender-office','Sacred Emperor固定职头不推男性资格；一位女候选不是已任女皇史证。'),
2512:('hearsay','三十九魂祖由虚空子传闻/若未猜错限定，Ancestor非血亲始祖。'),
2571:('formation','传说真假/三醒定义/王林正在变化分层，不将进行中写已成火灵。'),
622:('polysemy','royal lineage为古三族传承；王氏皇族祖宅异义，不按子串王族并。'),
888:('count-and-holder','青霖/七彩八妃同形异属；九位保原，consort不保证合法自愿婚姻。'),
2670:('source-number','1652第八自报与1746第七旁白/台词新核，英文不统一序号。'),
3313:('unfulfilled-choice','Spirit Companion未必已选中王林，老者选择失败及巨蟒条件保留。'),
481:('speech-only','immortal beauty本项是许立国恭维；my/sweet限其实际口气，不推广所有仙子。'),
1218:('delayed-wordplay','Hongshanzi衫/杉音同，1511旧号揭示后释字，不提前Blood-Robed Boy。'),
1219:('competing-title','Cold-Robed Boy／Ice Boy／Cold-Robed Adept随衣/冰/子各源形。'),
2857:('literary-calque-limit','Spell King为小说术法语域新造，非专业法王全译；不推专职咒术。'),
2869:('number-as-name','4876不是数量4,876；许立国揭名不提前覆盖编号。'),
3287:('aspirational-sequence','Sovereign Teacher为苏道所述理想称层，不授王林帝师职位。'),
3291:('invitation','Imperial Tutor保拟聘未受职；五旨/九旨分时，不变真实元代帝师制。'),
802:('N2-index','State Preceptor有索引词对支持；Brill403不得声称实读章文。'),
2712:('multiple-deputies','副殿主存在几个，不能消费旧notes固定two deputies。'),
1445:('affiliation','Jidu属始古；随道古团不变族属，继位仪式阶段不抢跑。'),
1426:('event-metonymy','册封大殿仅事件句可ceremony；实际殿宇仍hall，不全局改字。'),
1466:('abstract-Dao-name','Punishment保抽象道号；Lumo本名并存，不改职业The Punisher。'),
3178:('continuity','毁后再出保当前源，不补another/reborn/false解释。'),
3336:('ritual-office','priest指绿魔蝎庙施礼者；祭的是王林肉身，不说老者自献。'),
1332:('source-form','1827/1876青年老祖有限回称Ancestor可支持，异常表层须继续可追，不宣布青牛补丁。'),
1125:('place-vs-person','Great Emperor of Dianluo保地点；在场老者自称少帝，不早认大帝本人。'),
1660:('pair-and-knowledge','Cloud Immortal Couple二人；626读者具名早于998王林识别，单叫王巍时改单数。'),
2985:('surname','Shengong有申公家族书内复姓据；不因撤申公豹文化挂接撤姓界。'),
3160:('homophone-forms','锋/峰/烽同音保Yunfengzi，中文三形仍记录，不编三人或新寓意。'),
927:('gender-and-office','Imperial Venerable可女性；2028原称疑点保，不以头证明王林已登帝。'),
1018:('four-heads','Lord/之尊/至尊/封尊各保；旧主残印与王林同场不合人。'),
1253:('souls-and-voice','Seven-Colored各尊头、省形、色光、改记忆及二魂未合分开，不把戏称女人绑男性。'),
1384:('two-bodies-one-seat','Twin一席可保；1982两女孩融一女子新核，代词随呈现不补早期姐妹。'),
1416:('pronunciation-open','CNS双读与MOE单读已新核；Zi\'en有据而非作者唯一音证，不改子恩。'),
1459:('female-sovereign','Sacred Imperial Ancestor与当地Sacred Empress有2025女性在位史支持，非Empress Consort。'),
1404:('source-form','1949P41冥道宗有连续人身同指；Dark Dao可最小回称，不新建宗也不冒中文改字。'),
2747:('philosophy-limit','Way of Heaven组件有专业用法；不可用荀子哲学抹小说有灵天道或加创世主。')
}
forms={
6:('envoy of the Thunder Immortal Hall','支持机构限定长式；envoy不是另一人物owner。'),
14:('giant mosquito king','支持巨字修体形，幼体仍在名界外，不补成熟雄蚊。'),
15:('mosquito king','支持本地短形；同物类不同王须分开。'),
24:('the Great Emperor / Great Emperor','支持题名/短衔；of Dianluo只在原有全限定，不能早认在场老人。'),
38:('待P补明：仙罡限定＋the Nine Suns','C01与完整表达补明；不得漏地理限定或补原形没有的Venerables。'),
39:('the Nine Suns','支持仅持衔集合；实体太阳仍nine suns。'),
40:('the Grand Celestial Venerables of the Nine Suns','按P现值审；C01阻止双轨安装，集合及one of边界可保。'),
70:('Grand Comprehender','支持大领悟者区别；新读167P29–39，第四是人位而非第四次试炼。'),
84:('待P补明：Azure Dragon＋Sacred Venerable','新读1110P20–37支持统合后圣尊；不得回到Sacred Emperor或删青龙。'),
110:('Ancestor of Luotian','支持同位称衔；之不造另一个祖或姓名Luotian。'),
111:('Luotian\'s Ancestor! Ancestor of Luotian!','支持重复/倒序呼势，不能推广自由倒装造姓名。'),
140:('Alliance Ancestor','支持当地联盟角色；不预加黄玉真名、假仙或昆虚全盟身份。'),
230:('Venerable Nanming of the Wilds','支持弟子报师门加尊头；不拆南姓，省形按源。'),
249:('Sixth Vermilion Bird / the sixth in the Vermilion Bird succession','支持世代序号；不并朱雀子制度，不把自认记忆变实任。'),
250:('High Immortal Daoxu','支持家人夸称，非已达正式上仙品阶。'),
251:('Immortal Daoxu','支持源敬称变化，不无条件换Perfected。'),
260:('Immortal Investiture Contest','支持本届选拔比赛；非封印战术或整场联盟战争。'),
275:('待P补明：Grand Elder＋护派职能','新读260P10–22；四位及各派守护关系不可只剩Grand Elder，非唯一Chief。'),
290:('the Dark Vice-Marshal','支持席标，副帅继承职非助手、非黑甲穿着认证。'),
291:('Thunder Marshal','支持当地简称；不从省副字推出升正帅。'),
297:('the Imperial Venerable of Daogu','支持政治归属，非男性必然、不倒换Gudao。'),
333:('the Thirty-Six Tiangang Immortals','支持原人数的集合，不能当36颗实星。'),
334:('the Thirty-Six Tiangang Immortals','支持倒序同称；授号/获赏/入池三个事件不等同。'),
335:('the Thirty-Six Tiangang Immortals / the Thirty-Six Tiangang','支持本地固定档次；非一般天罡星数。'),
336:('the Seventy-Two Disha Immortals / the Seventy-Two Disha','支持倒序集称；集体受命不保证全员到场。'),
340:('the Thread of Sky, an arena of life-and-death slaughter','支持功能扩称，只在原有长形保；不编真实峡谷。'),
343:('rebirth through the Six Realms','支持原定考法语义，句中必须取消；本C新读862。'),
344:('the Six Realms trial','支持程序短形及取消；不六条道路或已发生的六次转世。'),
345:('a Tiangang Immortal / the Tiangang Immortals','支持当地人称数变化；天罡宗/木/国等排除。'),
347:('the killing ground','支持赛场功能短形；普通别处战场比喻不绑定同场。'),
351:('the war between Luotian and the Alliance','支持两方关系，不造Luotian Alliance一个阵营。'),
409:('the Mad Immortal','支持炼器痴迷旧号；与连道非等疯者不并。'),
417:('Immortal Sovereign','支持1063本地短形；不能覆盖后世所有仙族皇帝。'),
425:('the eight consorts of ancient times','支持原古远限定；八/九及青霖/七彩所属分开。'),
435:('the Water General','支持单个五仙水将短形；洪水＋将词界不收。'),
439:('the advancement contest / same Registered Disciples\' Advancement Contest','支持本地同赛事回指，短原形不另造内门或新人赛。'),
440:('Daoxu','支持真正人号短式；量词道＋虚影不收。'),
441:('Junior Martial Uncle Daoxu','支持师门关系非血亲叔；不拿礼称取代整人身份。'),
443:('Outer-Domain War','支持战争层同一表层，不并收尸清场任务或资格赛。'),
453:('Moyun','支持整体称名；不拆Mo姓，不并后世墨云海。'),
454:('Great Immortal Jimo','支持仪仗夸示，非实授真仙品阶。'),
455:('Hai\'er','支持父亲亲称；首见藤三不提前替此。'),
456:('Teng Hai','支持当代持号者本名；不把历任藤三全叫Teng Hai。'),
463:('resident envoy','支持常驻朱雀星的联盟职能，驻国与秘密驻星不强一编制。'),
503:('Yunfengzi','支持同音竞争形；中文烽保字，不编火号典故。'),
504:('Hongshanzi','支持早称保杉音；衫/杉文字戏在1511才解释，非Redwood物种。'),
516:('Yunfengzi','支持同音峰形；不能自动改回锋或造地名。'),
527:('purple mosquito king','支持该族旧王颜色，不能映成王林淡金王或所有紫蚊。'),
535:('Venerable Duobao','支持竞争称形保音；上人来源本身不批准新并项。')
}

def write_tsv(path,fields,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)

if __name__=='__main__':
    inv=json.loads((JOB/'producer-row-inventory.json').read_text(encoding='utf-8'))
    rows=[]
    for r in inv:
        num=int(r['item_id'][4:]); issue,detail=notes.get(num,('',''))
        if num in tianzun and 'C01' not in issue: issue=';'.join(x for x in ['C01',issue] if x)
        effective=r['rendering']
        if num==2732: effective="the Great Emperor's envoy; envoy of the Great Emperor of Dianluo"
        rows.append(dict(item_id=r['item_id'],zh=r['zh'],reviewed_effective_rendering=effective,producer=r['producer'],producer_line=r['line'],shared_review=r['group'],C_opinion='待局部协调' if 'C01' in issue or 'C02' in issue else '支持并保原限度',exception=issue,C_reason=group_notes[r['group']]+' '+detail))
    write_tsv(JOB/'item-review.tsv',list(rows[0]),rows)
    scope=json.loads((AH/'scope-inputs.json').read_text(encoding='utf-8-sig'))
    frows=[]
    for f in scope['forms']:
        e,n=forms[int(f['form_id'][5:])]
        frows.append(dict(form_id=f['form_id'],item_id=f['item_id'],zh_form=f['zh_form'],anchor=f['context_anchor'],P_expression_or_shared_rule=e,C_opinion=n))
    write_tsv(JOB/'form-review.tsv',list(frows[0]),frows)
    assert len(rows)==343 and len({r['item_id'] for r in rows})==343
    assert len(frows)==49 and len(forms)==49
    print('C indexes:',len(rows),'items;',len(frows),'forms;',len(group_notes),'shared groups')
