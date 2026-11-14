from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];x=json.loads((b/'source-reading.json').read_text());p=next(p for p in x['paragraphs'] if p['paragraph_id']=='SU-001610-P0047');e=(b/'working/1610-en.txt').read_text().splitlines()[46];note='The source says 炼气筑基, “refining qi and establishing a foundation.” It does not use 凝气, “Qi Condensation,” here. The comparison leaves the precise relation between these acts unstated.';o=b/'local-surfaces-07/producer';o.mkdir(parents=True,exist_ok=True)
r={'source_paragraph_id':p['paragraph_id'],'source_critical_sha256':p['critical_sha256'],'source_line':p['source_line'],'en':e,'notes':note};(o/'carriers.jsonl').write_text(json.dumps(r,ensure_ascii=False)+'\n')
def lock(s):return f'{len(s.encode())}B/{hashlib.sha256(s.encode()).hexdigest().upper()}'
t=f'''# SU1610 P47：炼气筑基——完整类比短段薄P

真实P `/root/resume_1315_1322_drafts`，2026-11-01。拟正式 `data/editorial/m5/local-20261031/v11-1604-1611/local-surfaces-07/producer/1610-P47-P.md`与同域`carriers.jsonl`。只本完整短载体+完整必注，未accepted；root原字节放域本人cmp后交不同C/A。不是重开凝气/筑基已准根，也不申请把炼气全书化为新别名。

## 源/正文/完整注

显示第1620章《雷门一开惊人鸣》，SU1610共60段；unit critical99451894A9EC183B19374F94963E516763D6EF46B603B368F2FC0948A83F64FB。生成全critical B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0。正式源`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`80836528B/BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD；units`data/source/history/source-units-8E0A7047DCB2.jsonl`1370066B/8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。当前60段逐项patch_ids空，非标题推断。

SU-001610-P0047 source_line{p['source_line']}，critical`{p['critical_sha256']}`：
> {p['zh_critical'].strip()}

完整英文 {lock(e)}：
> {e}

完整必注 {lock(note)}：
> {note}

## 最低中文义与真正竞争

P45多次见空门、隐隐知道多轰一次多散门力；P46六源大成欲融合需要巨大门力，王林不知道门力为何物，却知道是成为三步关键；P47八字感叹堪比炼气筑基；P48故而必须如此，P49再指火源。此短段是第三步转变同早期基础修行的类比，不是此刻王林重新降成初学者。源没有凝字、没有期、没有由/到/先/后等次序词；不据已准Qi Condensation根把炼气顺手改成同一命名初阶。

主选refining qi保炼的炼养动作，establishing a foundation保筑/基动宾语感。and是英语并列补足，可让两项像相伴过程，不证明同刻发生；Like保堪比的类比而非同一本体术。无from/to不额外写一次从Qi Condensation突破Foundation Establishment的明确梯级，也不说将气转化为基础物质。此案并非因为英文小写就免名义审，而恰是请独立判断动作化会不会把本地既定境程的分量削弱过度。

最有力竞争“Like passing from Qi Condensation to Foundation Establishment!”能贴P46关键晋升比拟和全书基础境程，但它同时把炼气映为凝气、加passing/from/to三项承诺。炼可能是此处对基础修炼的松说，也可能确指基础境界；没有有限旧准确本锚许可，不能把读者熟悉境序当中文必然如此。另“Like qi refinement and Foundation Establishment!”保炼字、保筑基根大写，同时会新塑Qi Refinement这一规范境阶的影子，且把两者强分一个过程一个固定境名；不因不用Stage便无此风险。

另一强竞争“Comparable to refining qi to establish a foundation!”把气的炼养落实为筑基目的，气改体为筑基准备确有旧中文背景，但本句并未有为/以，当前的门力→六源融合→第三步只能支持比拟必要性，未唯一决定原两动作目的关系。主选and少这个目的连接，却损失可能的先后门槛/结果指向；不是宣称天然零解释。“Like cultivating qi and laying the groundwork”较自然但cultivating弱炼、groundwork趋普通筹备且淡化全书筑基语汇。主选establishing a foundation有意识保既根Foundation Establishment的名动呼应，仍未偷偷给同字所有过程小写自由许可。

## 实际有效准根输入，不只读词头

本人05:40及05:44:51实读0079 current完整NOM52/53、54/67及其旧P-n行2/3/4/8。现P `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.cultural-20261022.producer.json`2480558B/A8FB247C0A65C171992640A70AF2271A1B2372702AF3D19B1AFFDF54E43A088B；其reader指此原字节。C同stem-counter/counter-review.json29314B/B0D8EC64301C8052D90C766EBD696B501769D27E0D56C05760F43D7B4B02DC56；A同stem-adjudication/adjudication.json70502B/485A43C101921E58CCE3E09941E9F477160824601B32E34DE677650C840C7203。item_records索引1/2为凝气/凝气期，3/7为筑基/筑基期。旧正式`data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/P-n-item-choices.jsonl`215454B/71385459C112CF883708F83C6C5E6683AED6961B753DCEB72BE1A851C96A4563，A同域adjudication.md16976B/66A59021EB6C4E111836AAA862177DC67C7C3CA134B1F9F61E593E7A1E698CBC先前完整实际已读有效，此次相应读法再次核。

旧P明确Process/ordinary verb phrase不是自动境名，凝气三篇及凝气凝神另排；Qi Condensation Stage保明确期与层，Foundation Establishment是门槛非筑基丹。N2已接受qi/vital energy/Breath只给构件、不能认证小说境名或魔法机制，筑基对应只process-analogy，不宣专业文献已有此小说整阶。主选保这构件范围，不新增炼气必属某道教内丹阶段、真实生理/宗教效率或作者借典；本地动作中文/qi既有构件即可，无新增外部历史主张要冒老文献许可。

根的限定让本P不能直接从现052英语推炼气全同凝气，也不能反过来宣布筑基在本锚绝不是境界。root当前亦无已核本锚阳性可转，这只说明有限定位范围，不是全史无准证明。未做广泛hash查或全文读旧历来排空。若不同C找到本锚真实旧限定，应直接按其有效边收口，不重复旧判断。

## 文学声音、注成本与完整范围

原极短感叹承担大段阐释后的类比重拍，英文也以Like独立短句保此停顿和叹号；不是对话补引号，不把叙述当王林明言口诀。refining/establishing双-ing有节拍，但比原四字修行动作长。正文没有说明比较究竟落在门力关键作用、六源融合过程还是晋阶规模，这个未细化边不补成确定能量/阶段对应表。

必注比正文长，强烈打断原短促感叹，这是本局部为现字/命名歧义透明而承担的真实负担。注说明炼气非当处写凝气、保关系未详；不说炼是错字，也不声称已排除所有境阶解。注的“acts”沿正文动作读法，会偏向主选，不是完全中性全释；实质境阶竞争在P供C/A判断，不能说注一出就抵消正文损失。请求接受的是这个整英文+整注，不是无注自由小写路线。

全章60源及英文已完整制作，05:46逐段双语核及05:47独立连续英读完成；P1/21/32/44另独立源面案，不在此裁。本文不把整章签accepted、未改中文或正式仓，root唯一正式出口。本人保原作者责任，其他未变完整自核继承而不重做。
'''
(o/'1610-P47-P.md').write_text(t)
for p in o.iterdir():print(p.relative_to(b),len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper())
