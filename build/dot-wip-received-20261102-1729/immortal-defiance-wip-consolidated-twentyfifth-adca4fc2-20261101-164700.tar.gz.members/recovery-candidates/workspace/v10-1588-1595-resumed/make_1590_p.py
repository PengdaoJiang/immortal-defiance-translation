from pathlib import Path
import json,hashlib
r=Path('.');o=r.parent/'v10-1588-1595-resumed'; b='data/editorial/m5/local-20261031/v10-1588-1595/local-issues/producer/1590-service-mutual-aid-P.md'
def H(s):return hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest().upper()
def lock(p):d=(r/p).read_bytes();return f'{len(d)} B / {H(d)}'
s=json.loads((o/'SU-001590-source.json').read_text());en=(o/'SU-001590-en.txt').read_text().strip().split('\n\n');en[59]=en[59].replace('sustaining one another','keeping one another alive');(o/'SU-001590-en.txt').write_text('\n\n'.join(en)+'\n')
notes={16:'The source writes ru (如, “like”) before “service.” The translation reads it as ru (入, “enter”), following the explicit references to entering official service later in the chapter; the Chinese text is unchanged.',60:'The image recalls xiangru yimo: fish keeping one another moist when their water has dried up, an idiom of mutual aid in adversity. Here it is applied to two joined wisps of willow fluff.'}
p0='data/nomenclature/batches/attempts/M3-allusions-20261007-local-issues/original-evidence/01a115a4-fd1f-7822-9ec7-bed4fe7859a0/'
c0='data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/original-evidence/01a115fc-be35-7ab1-b0e9-11b6d1fc6264/'
a='data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/adjudication.md'
t='''# SU1590 入仕选读与柳絮相濡新局部 P
实际 producer `/root/resume_1331_1338_drafts`；2026-10-31 UTC。仅两个完整载体联合各自整注，不申请全章批准，不改中文，不代邻稿署名。候选待root原字节置域、本人cmp冻结后不同C/A。
正式拟址：`'''+b+'''`。

## 范围和证据
当前生成中文仅 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B / BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD；对应source units `data/source/history/source-units-8E0A7047DCB2.jsonl`，1370066 B / 8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。SU1590实源第1600章 十年，61段，heading normal；本两段patch_ids均空，不能靠heading推断无patch。
本章全61逐段源英核18:51:56及独立连续英文18:52:22已实际完成；本P仅后续有界局部选择与整注核读，不重署旧作者、不据自核当接受。

A是实际源字读法选择。如/入同音不是唯一判据；同章P30“老夫少年入仕，中年辞官回乡”与P33“他不再存有去科考入仕的念头”给出同主题明确动作，P16后半转向赵国大儒及P17不求富贵权利形成方向上的正证。主选enter government service through the examinations。并存竞争：保如字尝试“take the examinations as though entering service”可保表层而连法与转折不顺；原字校改无权限，不能认证原稿本来一定是入。主选让读者明确得到入仕义，确实舍去如的字面比较可能，故整注必要。大儒/赵国既准边只继承实际适用，不因此新准官职；Sudao的愿望不是Wang Lin已任职。

B不是因相濡没有单独词头就宣告全史无准。实际有限核到旧ALLUSIONS NOM-000010相忘于江湖完整P/C/A，含1163P2水域/相濡比较；现1590P60没有相忘半句、没有鱼或水域，是两团柳絮的不分离图像。旧对举句不直接给本新整句免责，也不把柳絮变鱼或把两人的关系认证为现实复生。
主选as though keeping one another alive：保仿若、互相、脆弱生命相倚，接后面风吹不开的完整画面；正文确实省去口沫/湿润具体触感及经典水域相忘对照的即时回声。mandatory注把鱼互润义及此处柳絮比拟公开，不以注补全就宣正文无损。强竞争“as though moistening each other with their last moisture”保湿润词面和原典触感，但在柳絮句让英文读者首先想湿团而非两条人生相互扶持；小说此处明确关系图像，选择心理生命层，但此竞争不是错误。原未冻sustaining one another较弱，现keeping one another alive与旧有效相濡比较的生命动作有可辨回声；不是外源强塞实际救活。

## 有限旧根实际消费及新研究
'''
for f,desc in [(p0+'literary-production.md','L20 NOM10完整短语选择，18:55:48实读'),(p0+'usage-decisions.md','L21 NOM10完整15用及1163P2比较，18:55:55实读'),(p0+'n2-evidence.md','E03 Legge《庄子》VI.2专业英语比较，18:52:35实读保存记录；未冒本人今日读Legge整PDF'),(c0+'item-review.md','L14 NOM10完整C限保，18:57:06实读'),(c0+'usage-review.md','L84–86完整P用法及C限保，18:57:06实读'),(a,'完整旧A已有效继承；本次18:57:22实读开头责任、174/151范围及E03限制，VI.6撤除不恢复')]:t+=f'- `{f}`，{lock(f)}：{desc}。\n'
t+='''
新外源2026-10-31 19:00:19实际完整读取教育部《成语典》2020基础版“相濡以沫”定义/说明/用例：<https://dict.idioms.moe.edu.tw/idiomView.jsp?ID=-2031>。其解释为失水鱼以口中湿气互润，后来比同困互助；例含朋友及夫妻而非只有爱情。本P只采这个短语义界，不采用词典关于理想生活的整套哲理解释来认证小说、也不把词典例句译作正文。专业英语比较继承上述原N2责任；今日CText原章直接读取403，未声称读成功、不拿未经核的英文网译当新证据。无需新全史检索。

'''
for n,label in [(16,'A / 科举如仕'),(60,'B / 相濡以沫')]:
 z=s[n-1];e=en[n-1];nt=notes[n];t+=f"## {label}\n`{z['paragraph_id']}`，source_line {z['source_line']}，critical SHA {z['critical_sha256']}，patch_ids {z['patch_ids']}。\n\n完整中文：\n> {z['zh_critical'].strip()}\n\n完整英文（{len(e.encode())} B / {H(e)}）：\n> {e}\n\n完整必注（{len(nt.encode())} B / {H(nt)}）：\n> {nt}\n\n"
t+='''## 处置请求与局部核读
请不同C对每个完整英文+整注真正审读，A分别处分，不把主选正文损失因注诚实免审；可只支持其中一对象，另一对象不连坐已支持段。当前两对象均pending；P22化思如神保实际词面“thought is transformed and becomes like the divine”，没有静改化神/Spirit Transformation或新术名，另不把普通直译自动立案。P60已读前P49–59苏道两团柳絮/一生框架和后P61不明琴声；不指定琴声女人身份。无本机、现英文版、M6/M7。
'''
(o/'1590-service-mutual-aid-P.md').write_text(t)
nf=o/'segment-notes.json';nn=json.loads(nf.read_text());nn.update({f'SU-001590-P{n:04d}':v for n,v in notes.items()});nf.write_text(json.dumps(nn,ensure_ascii=False,indent=2)+'\n')
print(len(t.encode()),H(t));print(t)
