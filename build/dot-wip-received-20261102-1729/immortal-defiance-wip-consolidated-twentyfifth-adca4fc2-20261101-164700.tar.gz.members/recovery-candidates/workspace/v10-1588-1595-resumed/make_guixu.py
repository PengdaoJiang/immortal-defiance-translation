from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent;h=lambda x:hashlib.sha256(x).hexdigest().upper()
e=(p/'SU-001589-en.txt').read_text().strip().split('\n\n');e[9]=e[9].replace('that final resting place where weariness would be no more','that place of final return, where weariness would be no more');(p/'SU-001589-en.txt').write_text('\n\n'.join(e)+'\n')
obj=[(1589,10,e[9],'The source uses guixu, the abyss receiving all waters in the Liezi, here as an image of a final destination. No literal burial place or realm of the dead is specified.'),(1591,27,'Sudao had made his final return.','The source says guixu, recalling the abyss receiving all waters in the Liezi. Here it marks Sudao’s death, without specifying a destination for his soul.')]
t='''# SU1589 P10 / SU1591 P27 归墟：两新实际语用 P
真实P `/root/resume_1331_1338_drafts`，2026-10-31。拟正式 `data/editorial/m5/local-20261031/v10-1588-1595/local-issues/producer/1589-1591-guixu-P.md`。只两完整英文＋各整必注，未accepted；root放域本人cmp后冻给不同C/A。不是1552旧根重新立案，也不把旧墓葬整句许可扩大。

## 已实际继承的完整旧边与新差异
18:44:57–18:45:16本人完整实读并核同旧1552 P/C/A及研究：同 `data/editorial/m5/local-20261031/v10-1548-1555/local-issues/` 下 producer/1552-final-resting-place-P.json4565B/61BDA523533E9AC9BB8A9E337100E265F4473166FE2795ED98C195963AF2B550；counter-review/1552-final-resting-place-C.md21491B/1AF808A6A2AB1B251B6433D53127D078FA2D1ACC2A053617F9E4929E141FEF63；adjudication/1552-final-resting-place-A.md29247B/78E791529AF9BC64E93A0B98C7F76AABEB9F5B134CD8212CC452F2E3F2FBAA27；研究 `data/research/m5/local-20261031/1552-guixu-sources.md`2096B/58688CB7EA6642F6DCF000ABA5ACBA4D219CE989FEB058525BA376D999CB3626。
旧A接受清水一丈墓土托付的final resting place＋整必注，明确墓义依据是本人埋葬、故乡、无名碑、土，而不是原典把归墟定义为坟。Guixu及abyss of return尤其小写的诗性反差是真优势，不因为神话或陌生而拒；注不等把深壑／汇流／归返全放回主文。并限制P/C称“低声”只是语体非源音量，和oblivion不总必然魂灭。以上全部有效限制继承，未重做旧墓句审裁。
新1589P10是柳絮拟人将尽的命终／茫然／疯癫／无疲惫归处，没有实际葬埋、碑或土，故不能机械贴final resting place的墓葬习语。1591P27则在苏道倚亡妻墓、微笑停息之后以姓名＋归墟断句，下一P31才半个月后新坟，不可将P27先译埋葬。两新对象将归返与终点保在正文 **final return**，不把它当新有名彼岸、修为境阶或真实魂旅。初稿P10未冻final resting place改此，是本P自己的真判断，不冒旧A要求本句改。

## 最少外证与允许范围
旧研究与旧C/A的《列子》中文必要完整段核读记录沿其真实作者继承，不冒本P新开原典。同日18:42:25本人另实际开MOE《重編國語辭典修訂本》完整歸墟条：<https://dict.revised.moe.edu.tw/dictView.jsp?ID=73093&la=1&powerMode=0>。词条先海水汇聚的神话地方，继列事物终结／归宿的比喻义，并引《列子》与龚自珍；这正面证明有泛用路，不是由无词头推出随意直译。网页虽English界面，定义中文，不冒其提供英文final return专业固定名。自身文学构形final return及下面比较是本P责任，非查到唯一英语。MOE不判小说死后机制，不认证词源最早或作者直接借用。
必要新研究完整说明即在本P这节；不为一条词典另复制旧完整研究或生成新根包。

## 本次选择、真实损失与竞争
**final return**保归的归返感，并以final承命终／停呼吸，P10名词性place与源之处合，P27动词化made his呈已经发生的死讯。它并不指定回到哪，英文刻意保陌生而凝重的短语；但相较原文化名，深壑汇水仍被降到注，且final较归字本身更强调终点，这是实质代价。下文梦／轮回未知，终点只该柳絮拟人生命、苏道此生，不能据英文推出永远绝不再生或魂全灭。P27had过去完成呈前P26停息已经落定，非在这以前另一次死。
**Guixu**加注能保原文化词整体，不默认错误实体；**abyss of return**直接保深壑与归返，尤其P10无实墓限制，胜过1552的宏微对照限制，更是真强竞争。主选仍优先这一段漂絮到终点及极短死亡句的通达，允许神话层在注出现，承认abyss的图像可能更有力度。不能只称其“像地名”就排它。本次既保持不知归哪，也承担文字陌生感，不求把所有玄感抹平。
**final resting place / final rest**最自然安息委婉，P10无疲惫支持休息色，1591亡妻墓亦邻近，确能成立；但place易过早具体墓地，rest弱化归返，故本次不选主文。**died**在P27准确且极简，却抹去庄重文化词；**passed away**更惯用而几乎全失归的动势；**returned to the void / oblivion**强保消散意象，但无正面虚无实体／魂灭结论，不选。非所有虚无语汇都必是严格哲学，仍承其修辞可能，只本句不取。

## 完整段读义和注态
1589P10刚一停顿是短暂停手，scarcely paused不宣根本没落手；似没有到终点和隐隐欲有叹息均保as though，非柳絮真有喉咙。再飞、眼前过、远处、茫然和疯癫全留；knew…life ending仍在as though内，未变叙述者给植物魂识。hastening保奔向的动作修辞，where weariness would be no more随其比拟，不是所有人死后无苦真理。主文final return的暗含主体旅程也限此语境。
1591P27姓名只Sudao；PERSONS83 NOM1237整名不拆Su Dao，梦赵国本人非后来Donglin同音者。P26闭眼微笑、无息提供死亡明证，不把归墟翻成仅闭眼睡眠或进入化神；同时原短段留独立段位，不用长旁白讲授机制。
两个注分别明确原词与旧有深壑文化说明，P10用image而非真去海壑，P27mark death而不编魂去哪。注不证明死者有魂，也不禁止小说以后说魂。每注为必须完整字符串，不能只取词源半句，或把限度倒说成全书绝无某机制。主文损失仍真实，注不免责。

## 源锁与完整组合
原生成源 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`80836528B/BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD。本人已读本批全部494源段；1589完整56双核已完，1591仅本新完整句及必要源上下文已读，不冒其整稿双核完成。两段真实patch空；不改中文。
'''
ns=json.loads((p/'segment-notes.json').read_text());car=[]
for no,n,en,note in obj:
 z=json.loads((p/f'SU-{no:06}-source.json').read_text())[n-1];t+=f"\n### {z['paragraph_id']}\nsource_line {z['source_line']} / critical `{z['critical_sha256']}` / patch_ids []\n\nZH：{z['zh_critical'].strip()}\n\nEN：{en}\n\n整必注：{note}\n\nEN {len(en.encode())} B / `{h(en.encode())}`；note {len(note.encode())} B / `{h(note.encode())}`。\n";ns.setdefault(str(no),{})[str(n)]=note;car.append({'source_unit_id':f'SU-{no:06}','paragraph':n,'en':en,'notes':note})
(p/'1589-1591-guixu-P.md').write_text(t);(p/'guixu-carriers.json').write_text(json.dumps(car,ensure_ascii=False,indent=2)+'\n');(p/'segment-notes.json').write_text(json.dumps(ns,ensure_ascii=False,indent=2)+'\n')
f=p/'1589-1591-guixu-P.md';print(len(f.read_bytes()),h(f.read_bytes()))
