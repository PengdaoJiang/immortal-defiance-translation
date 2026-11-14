from pathlib import Path
import hashlib,json
b=Path('[historical staging path omitted]');r=b.parent/'immortal-defiance-translation';x=json.loads((b/'source-reading.json').read_text());es=(b/'working/1728-en.txt').read_text().splitlines();es[24]=es[24].replace('he restrains the mind and spirit','he keeps his mind in check');(b/'working/1728-en.txt').write_text('\n'.join(es)+'\n');p=next(p for p in x['paragraphs'] if p['paragraph_id']=='SU-001728-P0038');c={'carrier_id':'C38','source_paragraph_id':p['paragraph_id'],'source_critical_sha256':p['critical_sha256'],'zh':p['zh_critical'],'en':es[37],'notes':'The source reads 五行星空. The English takes this as the starry sky around Five-Element Planet, rather than a separately named sky of the five elements. The Chinese is unchanged.'}
o=b/'local-surfaces-03/producer';o.mkdir(parents=True,exist_ok=True);cp=o/'carriers.jsonl';assert not cp.exists();cp.write_text(json.dumps(c,ensure_ascii=False)+'\n')
def lock(p):
 a=p.read_bytes();return f'{len(a)} B/{hashlib.sha256(a).hexdigest().upper()}'
def slock(s):
 a=s.encode();return f'{len(a)} B/{hashlib.sha256(a).hexdigest().upper()}'
t='''# SU1728 P38 五行星空：完整源面联合 P

真实原P `/root/resume_1315_1322_drafts`，2026-11-01 UTC。仅本完整P38英文及整必注；拟正式 `data/editorial/m5/local-20261101/v11-1724-1731/local-surfaces-03/producer/1728-P38-P.md`，carriers.jsonl同producer域。root唯一正式写者/Git，本人只候选，不创建另一根或全章接受。当前P尚待不同C/A；root原字节域放、本人cmp冻结后才审。

## 完整准源与载体

本批native16:13:47当前generated critical，global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；SU1728实际显示第1738章《身静引心！》，63段，unit EB3036DCCD99FC2FC116747E706895F17A70973A0939315343DBC1B2534F97A0。本段逐段patch_ids[]，不由标题推。完整本63中文17:04:27实际读，英语完整初稿17:07:43存，本P当前全章双核尚未完成，不能报ready。

源：__ZH__

EN：__EN__

整必注：__NOTE__

中文没有校成五行星外的星空/五行星星空；没有把源五行星空注册为新地名。原貌和所选择的英文位置关系同时显露，不能说透明英语就不需审。

## 本地依据与强竞争

前段王林止住心轮后不离开，P33–35以手画反向圆/心逆动令星反转；P36–37星外玄罗喜，P38切星上修士的观感与天象变化；P39明说在“这天所化的星空内”，他们看见一颗巨大修真星，正是五行星；P40强调自己明站五行星上却眼见五行星；P43同一个视野内之星转；P60–62三老者破天象/其内星，王林出现。由此，至少可以确定是一个可见星空场景及其中可见五行星，不是说所有人的身体已经被送离脚下星体。本文英文前句to every watching eye把这一层感知框住，后句周围星空也是这个新视野，不补实际宇宙迁移或新星域创建。

“五行星空”本身存在两条强边界：一是[五行][星空]，五行限定星空，可能是五种力量/本阵属性所成天空；二是[五行星][空]或五行星与星空的语词叠合，沿既名行星而引出星外星空。后一路若明确改写成around Five-Element Planet，需要补出around这一空间关系，不能假称原文有外/围。当前选后一路，因同段真实人站该星、紧邻下一段星空里又显该星、随后镜像观感被强调，与外部视野看同星的布置连续。这样读可把正式Planet名保持，避免把本四字直接立成一个此前未明的Five-Element Starfield。

但[五行][星空]不因没有head项或听起来奇怪就失效：正处五行阵/心轮相接，作者可以把五行属性给新天象。也可取较少定向的the starry sky of the Five Elements；这保五行形态却更像新的体系/专名，当前没有明列五色/五关元素在天空重现，仍需承担属性补释。另案Five-Element Planet's starry sky保既名、弱around，却仍选择属格关系和词界，不能称无损直译。只用a starry expanse最保星空图景但丢五行；the starry sky above the planet新增above；Five-Element Starfield又带现受控大域名的级别。故选around是有代价的空间组织，不是唯一可能原读，更不凭语法好读就排掉另一支。

我不主张此处让他们真正见到正常星外宇宙，也不借源已明五行星而让English宣布眼前究竟实体、幻象还是另层投影。to every watching eye与P39/40继续承担这种视域限制，完整叙述不补illusory、copy或physically transported。反转究竟怎样造成镜像依后续描写，本段不由译名反证。

## 整句其余内容与语气成本

与此同时是星外喜/星上相反的同瞬切景；felt the opposite of Xuanluo's delight是英语对照，未加固定人数或具体新情绪名称，恐惧将在后段明出。all everycultivator沿源所有，不先减成onlysome。原本还在看向天空用had been gazing，随后突变，保转折不是他们预见新天。wind/clouds rolled back保倒卷的反向动势，未擅指东/西；天空不蓝不明的两层变化各保。vanished是天原貌消散，不是所有物理空间绝对消亡；replacedby在toeverywatchingeye范围内。

骤便不另校变，只在连续天空变化动词中译changed。原文首句长串被切为数短句，节奏更清晰但弱少许一气卷开的长波；separate天空不蓝/不亮重复保。it回the sky，不回所有修士或planet，本新星空并非移除他们脚下地面。后两段依然将“已站星上而又看星”的矛盾留给读者，不用新增scientificmirror解释打平。

整注准确报五行星空、承认选around和排单立fiveelements天空，没有宣校源或“本来就是外”；它是暴露取舍，不是注释能替无据正文赎责。注须整段绑定：其英文读者可理解两个视野选项而不必识中文字，但在天空骤变处暂停阅读是真成本。若无需注而直接地名化，会掩去词界/空间补释，当前我不提该无注路线。若C/A认为around太具体，应退整个joint而不是只改注许诺，无论如何中文不改。

## 准根和实际不涉及的邻段

Five-Element Planet沿current PLACES67同owner，本批1724/26生产说明记录本人完整有效currentP/C/A及旧W对应条件。五行阵currentFive-Element后继而非旧Five-Phase，Nine-Turn Mindwheel既准心动/身体/认知时序沿FORM39完整边。当前不是新命名提案；冠词/around选择是本完整源句新增义，故薄P独立处分。

P25末身再次出现将按字保body，事实注只指出这个重复及前述body/soul/spirit区分，不改为spirit或认证笔误；它不在本C38范围。P2真假本源用已准OTHER93 Origin of truth and illusion，论理true/false与当前施法无效均按完整旧P/C/A和current再读17:05–06条件保，不因形如唯心就增宗教引文或宇宙物理定理。P61声音崛起按本职源动作处理，没有借本案改字。全63普通段由本作者继续完整双核，不借一个joint让A代签余62。

## 精确锁与交接

carriers.jsonl __CARRIER__
- zh __ZHLOCK__
- en __ENLOCK__
- notes __NOTELOCK__
__LOCKS__

root置上述正式域后本人逐件cmp确认，独立C再读完整源/整英文/整注，A独立处分；未准前本段真实held，其他独立完整稿不连坐。没有旧全书穷尽负证或临时地址复原任务；必要既准根实际读取不因本源面重开。M5 only，旧冻结资料不改。
'''
for k,v in [('ZH',c['zh']),('EN',c['en']),('NOTE',c['notes']),('CARRIER',lock(cp)),('ZHLOCK',slock(c['zh'])),('ENLOCK',slock(c['en'])),('NOTELOCK',slock(c['notes']))]:t=t.replace('__'+k+'__',v)
rels=['data/editorial/m5/local-20261101/v11-1724-1731/production-SU-001726.md','data/editorial/m5/local-20261101/v11-1724-1731/production-SU-001724.md','data/source/history/paragraphs-BFB1F7BD9B4C.jsonl','data/source/history/source-units-8E0A7047DCB2.jsonl'];t=t.replace('__LOCKS__','\n'.join(f'- `{z}`：{lock(r/z)}' for z in rels));p=o/'1728-P38-P.md';assert not p.exists();p.write_text(t)
ns=json.loads((b/'ordinary-notes.json').read_text());assert 'SU-001728-P0025' not in ns;ns['SU-001728-P0025']="The source repeats 身, 'body,' at the end of this explanation; the preceding sequence distinguishes body, soul and spirit. This repetition is retained.";(b/'ordinary-notes.json').write_text(json.dumps(ns,ensure_ascii=False,indent=2)+'\n')
for f in [p,cp]:print(f.relative_to(b),lock(f))
