from pathlib import Path
import hashlib,json
r=Path('.');o=r.parent/'v10-1588-1595-resumed'
def H(s):return hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest().upper()
research='''# SU1592 两文学载体的有界研究
实际P `/root/resume_1331_1338_drafts`，2026-10-31 UTC；拟正式 `data/research/m5/local-20261031/1592-learning-qin-P-sources.md`。只支持1592P24学富五车及P45截断旧诗的英语文学比较，不证明作者必定直接取哪一版本，不处理雨句源字。

## R1 学富五车
教育部《成语典》2020，“學富五車”，<https://dict.idioms.moe.edu.tw/idiomView.jsp?ID=720>。19:06:48实际完整页读取（英文导航界面，释义/典故/用例为中文）；说明书多学广，以五车喻读书量，数量不必实指，源联系《庄子·天下》惠施。主选保五车的夸量意象及人物自谓，不给来客确定藏书库存或才华认证；不把原典对惠施学说的负面判断搬成小说的叙述评判。当前源本人自问高人且失意，相关而非同人同史。

## R2 专业英语组件
Chen Zhang（非导师Stephen Owen署名），Harvard2017博士论文《Learning to Write Naturally: The Problem of Southern Song Poetry in the Late Twelfth Century》，封面作者/年月此前及19:06:31再准确读取；同次实际PDF printed141 / PDF0-based148 的全文引述和前后说明可读：<https://dash.harvard.edu/server/api/core/bitstreams/26a8e282-0da7-4e6c-9c1b-a82928d3bb22/content>。该页给出专业英语短组“five cartloads of books”，在杨万里诗论引用黄庭坚的语境里将五车书联系惠施。此只支持英语cartload量象可承担学识文化回声，不是本小说完整句先例，也不是直接解释学富五车成语每种语气。正文新译My learning would fill five carts由我负责。此文此前1589P所用柳絮桃花页与本页不同，不能冒同页；本文全稿不是今日读完。
另一UCSB论文搜索给出相关专业例但PDF打开400（文件10MB超工具长度），未当全文读证、不引其未核作者；无需为补它停产。未经核作者的词典镜像/AI诗歌页不采为专业例。

## R3 被截断诗行的中文原文层
《万首唐人绝句》四库全书本卷十四的公开数字转写，白居易诗列内“琴酒”：<https://zh.wikisource.org/zh-hans/萬首唐人絶句_(四庫全書本)/全覽1>，19:06:31成功开页，19:06:48读到题与完整四句（显示L2694–2695及同卷上下文）。本件只转写层阅读，未声称扫描书页校勘。小说截句“耳根得所琴初畅”与此第一句对应，后句涉及心/酒，但小说人被打断，不能替其补说下句、荣启期或三/四乐。Ear/root这里为听觉和乐音，不能当作者笔名Ergen；未证明存在作者自指双关，也不以此否认潜在读者联想。
本新译The ear finds ease as the qin begins to flow保听觉适意、琴音始舒畅，flow是乐音开展的本职诗性选择，不说琴物液化。对应专业整行英文有限检索未取得可实际核作者/原页者；不冒网页AI直译为通行译本，不证明全史无译。qin类别及拼写沿本项目已有琴乐适用边，专业整行缺项不等自动用拼音替整诗。未读成功silkqin酒专题403不作证。

## 实际取舍边
P24意象译法与I am deeply learned素义强竞争；保五车鲜明可疑夸口，有陌生量象代价。P45The ear finds its proper place对应得所的位置感强于ease；但易变解剖定位，ease更自然，舍去所的空间词面。两句英文都新负责；没有靠政府/学术出处给文学载体免C/A。
'''
(o/'1592-learning-qin-P-sources.md').write_text(research)
s=json.loads((o/'SU-001592-source.json').read_text());en=(o/'SU-001592-en.txt').read_text().strip().split('\n\n')
note='The source writes yu (与, “with”) in “rain is born with heaven.” The translation reads it as yu (于, “in”), in parallel with rain dying upon the earth; the Chinese text is unchanged.'
t='''# SU1592 三局部完整载体 P
实际producer `/root/resume_1331_1338_drafts`，2026-10-31 UTC；仅SU1592P24/P36/P45，分别完整英文与明定注态。拟正式 `data/editorial/m5/local-20261031/v10-1588-1595/local-issues/producer/1592-learning-rain-qin-P.md`。候选待root放域后本人cmp冻结再供不同C/A；非全章ready或接受。

## 当前输入与有限范围
唯一生成中文 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`80836528B/BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD；`data/source/history/source-units-8E0A7047DCB2.jsonl`1370066B/8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。SU1592实源第1602章 你敢！63段，critical C35C6CC3B3E0ADAD566291CFC18EEE39C1F9C026F5C6862ABCAD8BB1DDE60F62。本三段patch_ids实为空；中文不改。
全63逐段双语19:05:28与另轮连续英文19:05:47完成，后本三完整载体另窄核；不以P自核代C/A。有限查当前ALLUSIONS/文化词头及完整原N3/N4的学富五车/耳根得所/本1592用法未取得这两个完整新载体可直接消费的处分，不宣全史无准，不以Ergen作者名或其他琴术名准本句。
研究附件正式拟 `data/research/m5/local-20261031/1592-learning-qin-P-sources.md`，'''+str(len(research.encode()))+' B / '+H(research)+'''；当前P的全组参考，原外源层级/失败记录不升级。

## A 学富五车／完整P24／null
人物自称读书多并自问才高，而三十年失意；主选My learning would fill five carts，以would保比喻量象而非实际五车财产清单，后面的自我评价仍I believe。五车/学识/书卷传统本研究R1/R2支持，但不引惠施其道舛驳判小说人物。强竞争I am deeply learned流利，舍车和五的可见文化意象；主选保陌生而较可辨的夸量。正文不加books/bamboo slips等原段没有的物件，不要求读者先有庄子知识，因此本句选择无译注，承担即读时典故出处不可辨和five carts略突兀代价。null不是无文化或自动准。

## B 生与天／完整P36／整必注
原句实际写与，不把既有梦中雨生死意象或普通气象常识当此字已经校过。主选born in the sky，与后死于大地及中间流淌构成上端—下端—过程的完整关系；本章P19四季/生死对照及P27雨问、P37听者响应提供实际同场框架。但选择把与读作locative于，舍去与的同行/共生可能：born with heaven可让雨与天相伴或同时诞生而保持原字，虽与中间过程不如主选具体，仍真竞争，不以常识断不可能。注必须随整段，不能只取诗句不取自称梦中得语的声源，也不认证梦境知识为现实时空/天道事实。sky选择自然空间而非大写Heaven神格，保诗性生与死而不改落雨气象说明。

## C 耳根得所琴初畅／完整P45／null
明确古语引句，随后即被打断；本声源来客不是王林，亦非作者自称。主选the ear finds ease as the qin begins to flow保耳/琴/初/畅，as为同时而非强因果；琴按乐音转喻，不是液体。舍去根/所得处的词面，读者立即能得乐音舒畅而未必识别白居易；The ear finds its proper place / the qin first opens out保空间和展开更直但英语较奇，仍强竞争；只写the music is pleasing过度损耳与琴及初，不选。小说未给后半诗句、诗名/作者，故本文不把完整典故讲成角色说话；选择null，不能以典源证据补后句来补文化损失。研究R3只中文转写与本职英语设计，不假称查到专业整行英译。

'''
for n,label in [(24,'A'),(36,'B'),(45,'C')]:
 z=s[n-1];e=en[n-1];nt=note if n==36 else None;t+=f"## 锁定对象{label} `{z['paragraph_id']}`\nsource_line {z['source_line']}；critical {z['critical_sha256']}；patch_ids {z['patch_ids']}。\n\n完整源：\n> {z['zh_critical'].strip()}\n\n完整英文 {len(e.encode())} B / {H(e)}：\n> {e}\n\n"
 t+=(f'整必注 {len(nt.encode())} B / {H(nt)}：\n> {nt}\n\n' if nt else '译注：`null`（明确无注）。\n\n')
t+='''## 请求
请不同C/A逐对象审完整联合载体及外证适用、英语损失，不因一项未决扩全章别项；当前三对象均未准。邻1585秀才与本1588桂花酒各自唯一链，不夹入本三对象主根。P27又会雨保又的also与雨动词、会的自然发生，不暗改为有雨、不另造校字项；P61浩然依实际CULTURE35完整有效P/C/A。研究与本文均未写正式项目，待唯一root接域。
'''
(o/'1592-learning-rain-qin-P.md').write_text(t)
nf=o/'segment-notes.json';ns=json.loads(nf.read_text());ns['SU-001592-P0036']=note;nf.write_text(json.dumps(ns,ensure_ascii=False,indent=2)+'\n')
print('research',len(research.encode()),H(research));print('P',len(t.encode()),H(t));print(t)
