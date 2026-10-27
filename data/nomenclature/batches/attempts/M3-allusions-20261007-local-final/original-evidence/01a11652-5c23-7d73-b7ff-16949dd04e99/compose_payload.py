"""Reproducible local editorial overlay; never writes input or formal tables."""
from pathlib import Path
import json
from prepare_inputs import JOB, ROOT, P, TP, sha, record, write

TASK='01a11652-5c23-7d73-b7ff-16949dd04e99'
assert not (JOB/'handoff-locks.json').exists(), 'frozen'
edits=[]
sources={f:(P/f).read_bytes().decode('utf-8') for f in ['literary-production.md','usage-decisions.md','n2-evidence.md']}

def line(f,needle):
    rows=[r for r in sources[f].splitlines() if needle in r]
    assert len(rows)==1,(f,needle,len(rows))
    return rows[0]

def edit(f,needle,new,issue,anchors=(),base=P,kind='package-replacement'):
    path=base/f
    raw=path.read_bytes(); text=raw.decode('utf-8')
    rows=[r for r in text.splitlines() if needle in r]
    assert len(rows)==1,(f,needle,len(rows))
    old=rows[0]
    assert text.count(old)==1
    start=text.index(old); byte_start=len(text[:start].encode('utf-8'))
    assert old!=new
    edits.append({'change_id':f'CN-{len(edits)+1:03}','issue':issue,'kind':kind,
        'source_path':path.relative_to(ROOT).as_posix(),'source_sha256':sha(raw),
        'locator':{'line_1based':text[:start].count('\n')+1,'byte_start_0based':byte_start,'byte_end_exclusive':byte_start+len(old.encode('utf-8')),'old_occurrences':1},
        'old':old,'new':new,'anchors':list(anchors)})

f='literary-production.md'
edit(f,'| NOM-000681 |',"| NOM-000681 | 一生不要修道 → Never to Cultivate the Way | 义：父亲决定不让儿子走修道之路，一生的决绝由Never承担；位：674题，正文是王林向孙泰谈睡着的儿子；声：NEVER／CULTIVATE／WAY，去掉重复的All Your Life；形：无受话者的不定式题名，正文保I/he/him关系；域：低声而坚定的保护意愿；误：不是对儿子的当面命令，不是所有人的规则，不保证王平永不涉超凡。 |",'R1',['SU-000674#heading','SU-000674-P0056','SU-000674-P0064','SU-000674-P0066'])
edit(f,'| NOM-001149 |',"| NOM-001149 | 湖心藏月 → The Moon Hidden in the Lake's Heart | 义：明月仿佛深藏湖内，湖心与隐藏同时保留；位：1389静景题，天幕／湖心未分；声：MOON／HIDDEN／LAKE'S HEART，末拍向内收；形：省略系词的题名，不指定藏月施事；域：宁静、迷离；误：正文保似与或，不断言唯科学倒影、实际摄月法术或钓者身份。 |",'R4',['SU-001389#heading','SU-001389-P0053','SU-001389-P0054'])
edit(f,'| NOM-001363 |',"| NOM-001363 | 残夜变 → A Change in Waning Night | 义：既有残夜之术在当地修为与魂铠助力下获得新体悟；位：1868题；声：CHANGE／WANING NIGHT，保与术名及海日句的同根回响；形：Waning Night接bz/job-03冻结P的875主选，替换本包旧临时构件Night's End；域：悟变；误：不另建“残夜变”招式，不把后出的信念体悟提前写入初创；本接口选择待新C/A，不接受相邻整包。 |",'R6',['SU-001868#heading','SU-001868-P0047','SU-001868-P0051','SU-001869-P0015'])
edit(f,'| NOM-001457 |',line(f,'| NOM-001457 |').replace('位：十一联题和人物怒气','位：2013—2023十一联题（1）—（11）和人物怒气，末题不是Conclusion'),'R3',[f'SU-{n:06}#heading' for n in range(2013,2024)])
edit(f,'| NOM-001637 |',line(f,'| NOM-001637 |').replace('位：王林逐项讲解','位：王林解释修仙／修真／修道／修魂四路后列五项，未逐释君亲师'),'R7',['SU-001471-P0024'])
edit(f,'| NOM-002009 |',line(f,'| NOM-002009 |').replace('义：实体魂损与惊骇分义','义：实体魂损、受力几乎魂散与普通惊骇分义；1344P8“魂飞破散”暂作当前表层局部用法，不暗校字或分正式form').replace('不将存活者译死','不将存活者译死，亦不因存活就删858的受力几乎魂散；1344虽死魂散仍有残怨气'),'R5',['SU-000858-P0001','SU-001344-P0008'])
edit(f,'| NOM-003032 |',line(f,'| NOM-003032 |').replace('位：王林听后揣名','位：932黄牛小童唱、933王林回味揣名；拟题只在933P14出现'),'R2',['SU-000932-P0057','SU-000933-P0014'])
edit(f,'| NOM-003283 |',line(f,'| NOM-003283 |').replace('位：悟流月的诗化句','位：1230P26心海／王平记忆中悟流月的诗化句，本项仅当地升形；九处生形属875／FORM-000011').replace('不是招式全名','waning night与875 Waning Night同根，rises是本地升；不是招式全名'),'R6',['SU-001230-P0020','SU-001230-P0026','SU-001230-P0027'])
old=line(f,'跨包已冻结接口只消费')
new=old.replace('跨包已冻结接口只消费','原稿此前的跨包已冻结接口只消费').replace('Cang Incense、Night\'s End、Heaven-Evading Coffin','Cang Incense、Heaven-Evading Coffin')+' 本次1363另将Night\'s End改接相邻冻结P的Waning Night；875/FORM-000011实际冻结诗句仍为The sea sun rises through the waning night，born仅用于解释当地诞生意象，不冒作该包已选词。1230升形属于本包3283；相邻discovered-surfaces第44行的875挂接另有本次精确接口提案，旧P/C不改写。'
edit(f,'跨包已冻结接口只消费',new,'R6',['SU-001230-P0026','SU-001868#heading'])

f='usage-decisions.md'
edit(f,'- NOM-000667／',line(f,'- NOM-000667／').replace('681保父亲愿望。','681题用 `Never to Cultivate the Way`；674P56—69是父亲向孙泰谈已经睡着的儿子，保保护性决定。当地 `I will never let him cultivate the Way—not for as long as he lives` 只演示I/him关系及终生力度，不转成向儿子发令。'),'R1',['SU-000674-P0056','SU-000674-P0064','SU-000674-P0066'])
edit(f,'- NOM-000995／',line(f,'- NOM-000995／')+' 1149的1389题现用 `The Moon Hidden in the Lake\'s Heart`；P53—54的藏、深处和天幕／湖心悬置互相照应，`as though`及`or`不能省，不把题名补作摄月动作的事实。','R4',['SU-001389#heading','SU-001389-P0053','SU-001389-P0054'])
edit(f,'- NOM-001290／',line(f,'- NOM-001290／').replace('1868残夜变为既有术悟变','1868残夜变题用 `A Change in Waning Night`，接875冻结P的Waning Night；1868P47—52至1869P1—16为既有术的新体悟，魂铠助力及“隐隐”不消除，非另造招式'),'R6',['SU-001868#heading','SU-001868-P0047','SU-001869-P0015'])
edit(f,'- NOM-001457：',line(f,'- NOM-001457：').replace('保持(1)—(Conclusion)实际源序','保留当前中文（1）—（11）各自号次；英语副标选(I)—(XI)，依序不缺号，2023题为(XI)而非(Conclusion)；不改其他确有“完”的项目'),'R3',[f'SU-{n:06}#heading' for n in range(2013,2024)])
edit(f,'- NOM-001637：','- NOM-001637：1471P24先解释修仙／修真／修道／修魂四路，末尾列“天地君亲师”；保五项顺序，用 `Heaven, Earth, Sovereign, Parents, and Teachers`，君亲师不化专名。王林在这里未逐项解释君、亲、师，也不由本句新建五种功法。','R7',['SU-001471-P0024'])
old=line(f,'- NOM-002009：')
new=old.replace('129段全为有效成语用法，但不全为命名实体。','原129段规范形全为有效成语用法，但不全为命名实体。本次另补1344P8“魂飞破散”的实际表层，正式中文挂接仍待独立中文链。').replace('796P15/P33、909P55','796P15/P33、858P1、909P55').replace('167P98/1478P57 `terror seemed almost to scatter his soul`','167P98保“险些元神不稳”用 `terror nearly scattered his soul`，1478P57保“似乎”用 `it seemed that his soul shattered at the name`，不把两种模态叠成同一句').replace('2030P2特写 `her soul will scatter and enter rebirth again`','2030P1—2是国师以毁阵为前提的嘶吼威胁，局部 `you will still have to watch her soul scatter and enter rebirth again` 归国师声源，非旁白保证或当场发生')
new+=' 858P1的传承意志从雷魂深处爆发，`its soul nearly shattered`，紧接惊骇、震颤、倒退；不能落回普通惊恐缺省。1077P54—59连续肉身裂、元神逃、元神崩溃，明确已发生实体毁灭，局部 `his soul shattered`，不由恐惧词删后果。1344P8只给当前源可审短语 `though they had died and their souls had been scattered, their resentment lingered`；P3—9怨魂在第六剑凝聚，魂散不等一切痕迹永绝，破字不暗校。该局部英语不是预接受未来中文form/projection。'
edit(f,'- NOM-002009：',new,'R5',['SU-001344-P0008','SU-000858-P0001','SU-000167-P0098','SU-001478-P0057','SU-001077-P0058','SU-002030-P0002'])
edit(f,'- 2009其余 literal',line(f,'- 2009其余 literal').replace('其余 literal 附件段默认','扣除上列实体／受力例外后的其余 literal 附件段默认')+' 717P51—54另明写本体黑雾正加速消散、本人感到将彻底消散；此处成语仍可 `terrified out of his wits`，须与 `the black mist that formed his body was dissipating faster` 的事实相连，未写已经全部消散。858P1明确排除本缺省；新增1344P8也不归本缺省。','R5',['SU-000717-P0054','SU-000858-P0001','SU-001344-P0008'])
edit(f,'- NOM-003032：',line(f,'- NOM-003032：').replace('933前面的歌谣短形另作邻文补读。','932P55—61由骑黄牛小童唱童谣；933P10—15是王林回味与猜题，声源不改女子，名字不提前署给小童。'),'R2',['SU-000932-P0055','SU-000932-P0057','SU-000933-P0014'])
edit(f,'- **3032**：','- **3032**：932P55—61为骑黄牛小童的童谣，933P10—15为王林回味的童谣回响；近指可用 `the song/that song`，不是女子歌声。到933P14王林猜题才写 `Its name must be… “Do Not Walk the Way”…`，保“想必”的推定，不把拟题提前送给歌者；933P7—9自身感慨不全冒作歌词，其他六段普通否定修道也不作歌词再现。','R2',['SU-000932-P0057','SU-000933-P0010','SU-000933-P0014'])
edit(f,'- NOM-003283：',line(f,'- NOM-003283：').replace('唯一完整形','本项唯一完整形，`The sea sun rises through the waning night`')+' 九处“海日生残夜”仍归875／FORM-000011；相邻冻结P的诗句同用rises，已读C仅支持其自拟路线，未选born。本P保此诗句英语接口；973P48—49与1059P7的born/诞生意象必须由当地叙述保出，rises不代替海母日婴与出生力量。十段不是本包新增九项或第七form。','R6',['SU-001230-P0026','SU-000973-P0048','SU-001059-P0007'])

f='n2-evidence.md'
edit(f,'| E01 |',line(f,'| E01 |').replace('PDF44—47/印刷123—126页；已读该节，印刷124页另渲染目视','PDF45—48/印刷123—126页，核心仙人对照在PDF46/印刷124；原P记有该节阅读与124页目视，原误定位保于旧锁。本返修2026-10-07本地复读44—48，目视44及46：44实际为印刷104，样章中间省页；未新访网站'),'R8')
edit(f,'| E03 |',line(f,'| E03 |').replace('PDF33/标页32 VI.6相关段，','').replace('该转写调整了罗马字','VI.6旧定位及截句历史留旧锁；本返修删除其采用，沿原P/C已完整核读的VI.2与XIV.6支持相忘比较，不声称补读PDF34。该转写调整了罗马字'),'R8')
edit(f,'| E11 |',line(f,'| E11 |').replace('小说作“升”而非“生”，主选rises而非校成born','本包1230P26作“升”，主选rises且不据诗校字；小说另九处“生”归875／FORM-000011，其中973有海母日婴、1059有初阳诞生。相邻冻结P实际用rises；本包采用其waning night词根并保当地出生叙述，born不是邻包已选诗句'),'R6',['SU-001230-P0026','SU-000973-P0050','SU-001059-P0007'])
for key,conclusion in [
 ('E18','本返修降为未采用检索线索：没有可审的完整原始词条返回，原独立C亦未核正文。edict/summons/proclamation的当地用途与Walls Have Ears的可读性按已锁中文及普通英语文学判断，不再称采用该词典专业结论；无新增外访。'),
 ('E21','本返修降为未采用检索线索，不给予论文全文或星名专业对应已核资格。2506用Southern/Northern Dipper是依据已锁中文背景的自拟英语构件；小说的反置及old legend/whether true依本书保留，无新增论文结论或外访。'),
 ('E22','本返修降为未采用摘要线索，不采用两组未留可审原始返回的英文比较。1637的Sovereign/Parents/Teachers与2030的devotion to one\'s parents由已锁中文及普通英语文学判断承担；社会解释不输入小说，无新访或伪造7—15内的引句页。'),
 ('E23','本返修不采用此伦理旁证。2009的out of one\'s wits是普通惊恐英语选择，其分义由小说当地魂体与模态决定；保检索历史，不认证原页、不评人物怯懦、不找等量替代源。'),
 ('E24','本返修不采用此未核且否定有风险的译诗片段。3046依据当前中文自行保墨云、白雨、跳珠、未遮山与乱入，不给予该片段专业等值资格；原403与未核原页史保留，无新增访问。')]:
    old=line(f,f'| {key} |'); cols=old.split(' | ')
    new=cols[0]+' | 原P访问记录（保原归属，非本返修新证）：'+cols[1]+' | '+conclusion+' |'
    edit(f,f'| {key} |',new,'R8')
edit(f,'| 1297 |','| 1297 | E18撤出采用；Walls Have Ears按已锁中文窃听警句与普通英语判断保留，短促声律可用，不称本次核过词典原页或取得专业整名认证。 |','R8')
edit(f,'| 1637 |','| 1637 | E22撤出采用；Sovereign不缩为皇帝，Parents不缩为父亲，Teachers不换圣贤。五项为本P依已锁中文与1471P24列举所作英语选择，非用未核摘要背书唯一译法。 |','R7/R8',['SU-001471-P0024'])
edit(f,'| 2009 |','| 2009 | E23撤出采用；one\'s soul scattered与terrified out of one\'s wits为本书实体／受力／惊恐分支的英语判断。1344P8保魂散而怨气留，858保受力几乎魂散；不借伦理勇气旁证、普通成语释义或存活事实抹除真实魂损。 |','R5/R8',['SU-001344-P0008','SU-000858-P0001'])
edit(f,'| 2030 |','| 2030 | E22撤出采用；devotion to one\'s parents由已锁中文孝亲语义及本P普通英语判断承担，避一般读者可能的宗教化听感；不称专业filial piety错误，不冒经典直接引文或已核摘要。 |','R8')
edit(f,'| 2506 |','| 2506 | E21撤出采用；Southern/Northern Dipper沿已锁中文背景作自拟英语构件，按小说反置顺序保主死／主生与传说、真假未定，不以未核论文校底本或认证词名。 |','R8')
edit(f,'| 2723 |',line(f,'| 2723 |').replace('feather/scale','feather/horn'),'R8')
edit(f,'| 3046 |','| 3046 | E24撤出采用；依当前中文自拟墨云／珠雨图像，明确保not yet对应未遮山。未核片段及403仅留线索史，不作为专业等值、译诗否定关系或可照抄句子的证据。 |','R8')
edit(f,'| 3283 |','| 3283 | E11原诗生字的专业比较沿旧P/C限度；本包仅1230P26为升，取rises并保心海／王平记忆中悟流月。九处生归875／FORM-000011，邻包冻结诗句也用rises；本次以Waning Night连1363与waning night，出生意象由973P48—49、1059P7的当地叙述保留，born不冒作邻包既选词；不移入外诗归乡语。 |','R6',['SU-001230-P0026','SU-000973-P0048','SU-001059-P0007'])
old=line(f,'25个scripture-or-text按')
new=old.replace('627用E17/E18','627用E17与普通英语类名判断').replace('用E17/E18的edict词族','用E17构件对照与自拟edict词族').replace('2838按E18区分summons与806 proclamation','2838按715与806当地文书功能、自拟英语区分summons与proclamation；E18已撤出采用')
edit(f,'25个scripture-or-text按',new,'R8')

# The adjacent P remains frozen; these exact two rows are bounded interface proposals only.
f='discovered-surfaces.tsv'
edit(f,'海日升残夜\t','海日升残夜\tNOM-003283\tThe sea sun rises through the waning night\t仅1230P26本包3283当地诗句；875残夜是回声接口而非该段表层owner，九处生仍属875/FORM-000011。源升不校生，不另创功法或正式form。','R6',['SU-001230-P0026'],base=TP,kind='adjacent-interface-proposal')
f='use-rules.md'
raw=(TP/f).read_bytes().decode('utf-8')
old=next(r for r in raw.splitlines() if r.startswith('**自创道术与时间。**'))
new=old.replace('Waning Night保残夜核心，海日诗生/升两字都记录；','Waning Night保残夜核心；九处海日生残夜属875/FORM-000011，1230P26海日升残夜的表层owner是3283，只与旧术构成回声接口，不增新功法。FORM-000011现行自拟诗句The sea sun rises through the waning night保留；973P48—49海母日婴与1059P7初阳诞生须由当地birth/born叙述保出，不能被诗句rises吞掉；')
edit(f,'**自创道术与时间。**',new,'R6',['SU-000973-P0048','SU-001059-P0007','SU-001230-P0026'],base=TP,kind='adjacent-interface-proposal')

write('replacement-payload.json',{'artifact_type':'exact literary replacements for new independent review; no installation','producer_task_id':TASK,'stage':'M3','accepted':False,'offset_basis':'original source UTF-8 bytes; replacements are simultaneous/nonoverlapping, applied from last byte to first','changes':edits})

outdir=JOB/'effective';outdir.mkdir(exist_ok=True)
views=[]
for f in sources:
    raw=(P/f).read_bytes()
    relevant=[e for e in edits if e['source_path']==(P/f).relative_to(ROOT).as_posix()]
    for e in sorted(relevant,key=lambda e:e['locator']['byte_start_0based'],reverse=True):
        a,b=e['locator']['byte_start_0based'],e['locator']['byte_end_exclusive']
        assert raw[a:b].decode('utf-8')==e['old']
        raw=raw[:a]+e['new'].encode('utf-8')+raw[b:]
    (outdir/f).write_bytes(raw)
    views.append({'path':'effective/'+f,'sha256':sha(raw),'source':record(P/f),'change_ids':[e['change_id'] for e in relevant],'notice':'Local composite viewing copy only. Original P first-person statements/read counts retain original attribution; new words belong only to this replacement payload producer. No full-package acceptance.'})
write('effective-views.json',{'views':views,'adjacent_proposals_materialized':False})
diff=['# 精确返修载荷（供阅读）','',f'返修P：{TASK}。所有old/new以replacement-payload.json为字节载荷；此稿为可读呈现，旧文本仅供定位。相邻两项仅接口提案，不改旧P/C。','']
for e in edits:
    diff += [f"## {e['change_id']} · {e['issue']} · {e['kind']}",'',f"源：`{e['source_path']}`；SHA-256 `{e['source_sha256']}`；原行{e['locator']['line_1based']}；UTF-8字节[{e['locator']['byte_start_0based']},{e['locator']['byte_end_exclusive']})。",'', 'old:', '```text',e['old'],'```','new:','```text',e['new'],'```','']
(JOB/'payload-diff.md').write_text('\n'.join(diff),encoding='utf-8')
print(json.dumps({'changes':len(edits),'package':sum(e['kind']=='package-replacement' for e in edits),'adjacent_interface':sum(e['kind']=='adjacent-interface-proposal' for e in edits)},ensure_ascii=False))
