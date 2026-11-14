from pathlib import Path
import json,hashlib
b=Path('[historical staging path omitted]');r=Path('.');d='data/editorial/m5/local-20261101/v11-1724-1731/local-surfaces-01/producer'
x=json.loads((b/'source-reading.json').read_text());es=(b/'working/1724-en.txt').read_text().splitlines()
notes={16:"The source has 去身子. The English takes the weakening as affecting the Water General's body, without a separate departure. 大范围 is rendered as extent, not simply severity. The Chinese is unchanged.",37:"The source reads 往里手中. The English keeps the spinning drop in Wang Lin's hand, named immediately before, rather than adding inward motion from 往里. The Chinese is unchanged."}
cs=[]
for n in [16,37]:
 p=next(p for p in x['paragraphs'] if p['paragraph_id']==f'SU-001724-P{n:04d}')
 cs.append({'carrier_id':f'C{n:02d}','source_paragraph_id':p['paragraph_id'],'source_critical_sha256':p['critical_sha256'],'zh':p['zh_critical'],'en':es[n-1],'notes':notes[n]})
out=b/'local-surfaces-01/producer';out.mkdir(parents=True,exist_ok=True)
p=out/'carriers.jsonl';assert not p.exists();p.write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in cs))
def sha(a):return hashlib.sha256(a).hexdigest().upper()
def obj(c):return f"### {c['carrier_id']} / {c['source_paragraph_id']}\n\n源：{c['zh']}\n\n英文：{c['en']}\n\n整必注：{c['notes']}\n\n源UTF-8 {len(c['zh'].encode())}B/{sha(c['zh'].encode())}；EN {len(c['en'].encode())}B/{sha(c['en'].encode())}；注 {len(c['notes'].encode())}B/{sha(c['notes'].encode())}。\n"
text='''# SU1724 P16 / P37 两完整源面联合 P

真实原作者 /root/resume_1315_1322_drafts，2026-11-01 UTC。仅P提案，需不同真实C/A，不冒既准/全章接受。正式拟址：`data/editorial/m5/local-20261101/v11-1724-1731/local-surfaces-01/producer/1724-P16-P37-P.md`及同目录`carriers.jsonl`。root原字节放域后本人cmp冻结，才交独立下一角色。本候选无正式修改权，中文/旧准包一概不动。

## 源及真实必要阅读

native `_current_corpus_for_assembly`16:13:47实际返回当前global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0。SU-001724显示第1734章《如此大恩！！》，61段，unit334F592484FCF9099F405DC2CE91572279693734E4EC1BF3C6860B42E5B77E9B。16:13:56实际完整读1723前接51段及1724全61；不是只凭标题或他人摘要。逐段patch_ids无，两个源面当前未校；heading正常不代正文检查。

必要中文原件用已保正式`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD及`source-units-8E0A7047DCB2.jsonl`8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141；本次译文以实际generated critical及段hash绑定，不拿旧原文独立校字。两问题为本地句法/指向，不新查辞典为小说错字背书，不需要外源来判王林或水将是谁。

## 两个完整锁定提案

__OBJECTS__

载体文件：__LOCK__。正文及注必须共同审，不因“中文未改”就声称英文无解释；若正文取舍不成立，注不能自动抵消。

## C16：去身子 / 大范围的虚弱

当前源完整是水将双手掐诀、喷血，接“去身子一下子大范围的虚弱下来”，然后转血落水球使体积突缩。首“去”不能直接当已校“其”，但动作主体在句首和P14–15持续水将，后P17才转球内王林，其衰弱身体在本段最有连续支持。英文选择the Water General…his body，以语境回指归属，不在中文注里假认证其字。

大范围首先是范围/分布说法，不只very weak强度。本候选Weakness suddenly spread through much of his body保突发、较广身体区域，不强等每一寸/全身彻底无力；spread是为英语承范围所选分布动词，会让原状态带一点展开感，是实际文体/动作化成本。不是逐词一对一无损，也不依据上一章旧借甲说明推出哪块肌肉或经脉坏死。句间parataxis只接血吐与弱，不添必然失血性病理因果或寿元耗尽。

真竞争一：保去为独立离去动作，可译departed/moved off and grew weak，但需要在本段插新移动起点/方向，P14–15只决心催速、P17水球内王林身体扭曲，尚无水将离开阵/离球的支持；它不是汉字去无此义，而是当前结构难以安放此事件。真竞争二：以去身子为病损身体、身体被去除来读，会把弱化变失身/肢解，当前仍双手掐诀、喷血继续施压不同。真竞争三：“he suddenly became very weak”最自然，且原范围可能作者宽泛夸程度，但会完全抹去大范围的空间词；本P选择较明确身体范围，并接受较不寻常语感。真竞争四：“his entire body weakened”顺畅却将大范围变全部。不能因这几项不选，宣布唯一原本必其身子或所有大范围都按面积。

前后用法：七千多不是精确七千，近万丈是接P13不足万丈的近似量而非新升回更大；blood struck是喷出落在的同口血，not抽取对手血。身体weakening不是下一段王林身体扭曲的原因归属换人，也不把水球变小说成水将修为升阶。整注明说去原面、当前身体指向和extent处理、未增加独立departure，不许删注只装正文。

## C37：往里手中与近邻王林右手

前段P36王林右手虚空一挥，天运子给过的含一丝本源水滴现于手；本段又明说“右手那滴蕴含了本源的水滴”，然后“更是在往里手中旋转起来”。我选in his hand的owner是王林，避免将非人名往里冒为新人物，也不在source更正为王林。名词drop承前，本段像水晶是发光视觉，不提前在P37就宣布真正炼成永久晶石法宝。

这个回指有两处紧邻明确右手/水滴支撑，不仅往里与王林字音接近。英语第二个his hand保原重复落点，began spinning保旋转起来和更进一步动态；删掉第二处手虽轻快却隐藏了要处分的处所字串，故未取。首句“我明白了”真实W内悟宣告不改似乎；本段光的晶亮与末像水晶保同一对照，不额外给光颜色或可传承器物名。

真竞争一：按往里取方向，spun inward in his hand，可能仍是同一水滴向内卷旋，可成立的英语并非全无文学读法；但源没有指明向哪一内部、也未写入/钻，且“在…手中”是处所框架。P48才水球归并晶体并晶体消失于右手，不可以后消失提前证明P37旋转已进入掌内。真竞争二：spun deeper into his palm强加穿入/深浅，更具体；真竞争三：in Wang Lin's hand直接替换完整名，指向清楚却更像校字而原前句已明主体；当前用his只承回指。保往里为空间成分并不必新立名字，反之采用his也不是宣称 source actual name Wang Lin写在这个位置。

本P当前路线使往里“向内部”的字面动向没有独立译出，是真成本，由必注公开而非说无损。注既指出原面，又说明前文owner与未增加inward motion；不是注里补一整套新校勘。接受若有，只限本完整EN+整注，不能套往里全书皆王林或把单个同音例自动校正。

## 已准名根 / 本案不重立部分

水将沿current TITLES /item_records/274 NOM-002778现准确链：`M3-cultural-transfer-20261022-evidence/P-self/bounded-proper-names-sixteen/producer.md`§2778、同族C对应完整行、A§2778，16:17/16:20实际读必要完整处分。保Wuxian Water General及实际1724–25 Water General短形，五仙关系未定、同一持称人而非五名将，卸甲后称形仍可；不是新审Water General。其currentTITLES cultural20261022 P/C/A相应项16:15实际核，理由接受不冒全新武职许可。本carrier only短形和普通his body，未替代五行水灵身份。

神识/本源/元神如邻文需使用，继承本人已读current ABILITIES4 spiritual consciousness、CULTURE221 original spirit及Origin相应完整根，不从旧TECH producer15的primal spirit反向恢复已撤形；本案P37泛Origin不当人物/神灵。丈沿既准zhang，不换英尺或误成半径；名字王林沿现姓名root，无新拼音豁免。当前source两处不是名称改根，P16/P37之外59段不随本联合审签。

## 作者当前结论与交接限度

提请不同C/A对C16/C37各完整段和各完整必注独立判断，可分项接受/退回，不把所有有异字一概认证笔误。若需返修只另名后继，旧P和载体不覆盖。完整61初稿已16:19写出，当前将做逐段源英/另轮连续英文，未在此提前标双核完成/全章ready。无确切旧该锚源面A在本次输入中被消费；这不是全史缺准证明。本批后章不因本局部held停工，也不把P提案/机械通过当交付。
'''
text=text.replace('__OBJECTS__','\n'.join(obj(c) for c in cs)).replace('__LOCK__',f'{p.stat().st_size}B/{sha(p.read_bytes())}')
f=out/'1724-P16-P37-P.md';assert not f.exists();f.write_text(text)
for p in [f,p]:print(p,len(p.read_bytes()),sha(p.read_bytes()))
