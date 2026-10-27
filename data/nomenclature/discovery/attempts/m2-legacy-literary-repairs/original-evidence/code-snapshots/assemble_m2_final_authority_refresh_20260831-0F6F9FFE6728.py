#!/usr/bin/env python3
"""Assemble the explicitly reread terminal M2 producer authority refresh."""

from __future__ import annotations

import hashlib
import json
import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DISC = ROOT / "data/nomenclature/discovery"
TASK = "/root/m2_178_200_close_read"


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    raw = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)
    path.write_text(raw, encoding="utf-8", newline="\n")


def canonical_sha(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest().upper()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


N0_LIT = DISC / "m2-n0-final-producer-literary-ledger.jsonl"
N0_ROUTE = DISC / "m2-n0-final-producer-routing-ledger.jsonl"
N1 = DISC / "m2-n1-final-producer-literary-ledger.jsonl"
CORR = DISC / "m2-post-n0-existing-item-corrections-literary-ledger.jsonl"
ADD = DISC / "m2-post-n0-accepted-additions-literary-ledger.jsonl"
FORMS = DISC / "m2-post-n0-accepted-forms-literary-ledger.jsonl"
PENDING = DISC / "m2-pending-upstream-producer-literary-ledger.jsonl"
CONTRACT = DISC / "m2-upstream-contract-producer-ledger.jsonl"


MEMBERS = {
    "SU-000530": ["NOM-001984"],
    "SU-000533": ["NOM-000569"],
    "SU-000535": ["NOM-000568", "NOM-000621"],
    "SU-000538": ["NOM-000570"],
    "SU-000539": ["NOM-000571", "NOM-000572"],
    "SU-000541": ["NOM-000573"],
    "SU-001770": ["NOM-003337"],
    "SU-001771": ["NOM-001307"],
    "SU-001882": ["NOM-001371", "NOM-001372", "NOM-003336"],
    "SU-001887": ["NOM-001373"],
    "SU-001888": ["NOM-001374"],
}


J = {
"SU-000530": (
"SU-000530-P0012由仙帝使者任王林为统领起笔，同句第一次完整报出左翼妖将莫厉海；随后的军令、青铜令牌与王林压下魔念，使人名、职衔和统领任命处在同一权力转折中。",
"莫厉海只指与王林交手后转为利益盟友的左翼妖将；P0012早于旧记SU-000550-P0032，姓名须随这次任命回溯。",
"朱雀墓中自称莫力海的老者另有夺舍与肩上小猴链；莫厉海的十崩拳意、妖海百浪是其术法，不与人物名混作一项。",
"任命者先以官衔加全名介绍，莫厉海后又自称莫某并被称莫兄，姓界与人物连续性都由正文闭合。"),
"SU-000531": (
"《妖兵》写王林的化凡记忆被魔念撕扯，又以司马炎麾下妖兵的挑衅把内心危机推入军营冲突；妖兵在这里是既有军种泛称。",
"本章承担魔念侵入、部属试探与王林吸收妖力三线，称呼随军队层级使用，没有形成新的专名。",
"普通妖兵、妖力与魔念均按既有义理解；叫阵语和数量短语不因激烈场面取得固定称名。",
"情节作用在于让王林以克制回应挑衅，并显露军营中的力量秩序，章内没有独立新义需要另分。"),
"SU-000532": (
"《黑甲军营》承接王林清除魔念、持令入营和万人威压；黑甲只描写军士装束，军营是统领接掌部伍的场所。",
"青铜令牌、统领身份和黑甲军士各沿既有链回指，标题不把颜色加营地写成新的组织名称。",
"成片黑甲、营门守卫与万人齐聚都是场景描写；不能从服色反切一支未被正文命名的军团。",
"这一章用整齐军阵衬出新统领与旧部的距离，名物关系清楚而没有新的首次命名。"),
"SU-000533": (
"王林以沉默等待军法时限，SU-000533-P0054点出徐幽，使压迫性的静场第一次落到一名具体军中人物身上。",
"徐幽是这场军营服从考验中的具名人物；沉默、畏惧和跪伏是群体反应，不属于姓名。",
"同音近形人名及普通幽暗意象均不并入；标题《沉默的可怕》只概括气氛。",
"点名位置与徐幽在军阵中的行动相接，足以区分人物，同时不把一时军中表现夸成恒常身份。"),
"SU-000534": (
"《立威》以军法倒数、处决与众军散开完成王林接掌黑甲军营的第一轮权力确认；本章主要改变既有人物之间的服从关系。",
"军令、杀意和立威行为只在这次整军中起效，没有被人物自报为新制度或固定术名。",
"倒数时限、跪拜人数和处决动作均是事件成分；标题的立威不独立承担名物义。",
"叙事把前章的沉默转成可见后果，意义在统领权威的建立，而非新增称名。"),
"SU-000535": (
"姚惜雪携交易而来，SU-000535-P0043说明血魂丹，P0045又把目的地锁为潮汐深渊；丹药的保命机制与危险地点共同支撑她的隐秘计划。",
"血魂丹是可在死亡后保全魂命的具体丹物，潮汐深渊是计划所指的危险空间；两者不可因同一交易合并。",
"普通血魂、一般深渊和姚惜雪的口头条件均不扩大到这两个完整称名之外；人物名姚惜雪已有更早链。",
"相邻两锚分别给出手段与目的地，小说把一物一地并置，边界和情节功能均足以独立。"),
"SU-000536": (
"《交易》展开姚惜雪以玉简、破禁承诺和生死风险换取王林协助的谈判，双方不断试探条件而尚未付诸行动。",
"玉简、阵禁与约定沿前后既有义使用；交易只是人物关系的临时契约，不是新设制度。",
"讨价还价中的数字、承诺句和破阵动作不形成稳定称名，亦不从潮汐深渊另切局部地名。",
"章内价值在于暴露双方保留与算计，已有名物足以承载其语义。"),
"SU-000537": (
"《血魂丹》回到丹物真伪、交付方式和姚惜雪计划可信度，王林借细节推断对方后手；标题复现前章已首见的丹名。",
"本章的血魂丹仍是SU-000535-P0043所定义之物，真假与持有状态变化不产生第二丹种。",
"血色魂光、丹药数量和交易保证不拆成新项；标题不能把复现误作再次首见。",
"围绕同一丹物展开的怀疑加深交易张力，其指称链没有改变。"),
"SU-000538": (
"章题《仙晶》直接命名材料，王林凝炼仙力并借鼓山血阵前往尊兽路，使仙晶成为跨越禁制的物质支点。",
"仙晶指可承载仙力的晶体材料；本章所凝一枚是实例，不把仙气或普通晶石并入。",
"晶光、仙力凝聚和传送阵消耗只是性质与用途；不能据数量另造品级。",
"题名与正文的凝炼、使用相互证成，材料义清楚且早于后续复现。"),
"SU-000539": (
"《六笔金符》先在SU-000539-P0027引出青霖之名，随后以六道笔画构成的金符压入传承试炼；人物与符物在仙府旧事中分别成形。",
"青霖是被声音和记忆回指的人物，六笔金符是有笔画层级与禁制作用的器物；两者只因同一传承相连。",
"普通青色霖雨、金色符光及单独一笔都不取得完整称名；试炼雕像也不等同金符。",
"人名锚与章题器名各有后文承接，既能分项，也能保留青霖留下传承的因果。"),
"SU-000540": (
"《三符归一》写王林依次解开雕像限制，将既得符画合为一体；三符是六笔金符传承中的阶段组合。",
"归一过程属于前章金符的递进使用，不另立与六笔金符平行的器物。",
"三道光、三次落笔和归一动作都依附试炼过程；标题没有被人物当作新的固定术名。",
"本章推进的是同一符传承的组合规则，复现和阶段性均不足以新增名物。"),
"SU-000541": (
"章题《扭转乾坤（1）》以王林合符破开第十二道石门、反转受制局面凝成文学称句，后续云道天术另有更晚具体术名。",
"扭转乾坤在此承担章题性反转意象；不把一般扭转局势或云道天术的施展全部吸入。",
"括号序号只标章节分段，不是称名组成；乾坤字样的普通成句亦须排除。",
"题名与破门转势紧密呼应，文学功能稳定，但仍与后来具名术法保持层级差。"),
"SU-001760": (
"《再临古墓！》写王林回到仙祖古墓体系，旧路、墓门与传承危险重新叠合；再临强调的是人物对既有空间的重返。",
"古墓及其内部禁制沿前文空间链回指，标题中的再临不构成第二地点。",
"门、墓道、气息和临近动作均属场景组织；没有新的独立名称从修饰语中析出。",
"本章的文学作用是用重返唤起旧险，并为掌司之傀的遭遇蓄势。"),
"SU-001761": (
"《已司之傀》围绕古墓内受制傀儡与掌司力量展开，王林从其动作和气息判断墓中规则仍在运转。",
"傀儡称谓依其职能和受制状态理解，不把临时动作描写提升为新族类。",
"一般傀、操纵丝线和掌司余威均不另分；题名的罕见字面保留原貌而不臆改。",
"章内重点是受控存在对入墓者的阻拦，称谓未形成超出此关系的稳定新义。"),
"SU-001762": (
"《你可敢堂堂正正一战！》以公开挑战替代暗袭，战意与对手身份在对峙中被推到正面。",
"整句是人物喝问和章题凝缩，不是约战制度或具名战法。",
"堂堂正正、敢战和一战均为普通语义，不能从完整问句中截取名物。",
"其价值在改变冲突姿态：人物要求正面对决，而世界设定没有新增。"),
"SU-001763": (
"《玄罗出手！》让玄罗大天尊直接介入冲突，以师徒与道古立场改变原先力量平衡。",
"玄罗沿既有人物链回指，出手是当场行为，不产生称号或术名。",
"掌力、威压与旁观者惊惧均依战斗语境；章题不等同独立招式。",
"本章以人物行动造成转折，已有姓名和修为称号足以承载。"),
"SU-001764": (
"《困兽挣扎！》把受围强者的反扑写成兽喻，连串攻守显出绝境中的最后挣扎。",
"困兽是比喻位置，不指一种新兽类；挣扎也不是具名神通。",
"兽形气势、咆哮和破围动作均不能脱离被困局面另立。",
"标题用动物意象压缩战局，修辞强度不改变名物边界。"),
"SU-001765": (
"《掌尊魂！》把掌尊相关魂魄卷入古墓争夺，魂的出现改写交战者对传承和生死的判断。",
"掌尊与其魂魄按既有身份关系辨认；魂体状态不另造一个同名人物。",
"散魂、残念和称尊句不与完整表层混收；战中短暂显化也不等于新物种。",
"情节依赖身份延续而非新命名，故保留原人物—魂态层级。"),
"SU-001766": (
"《古墓传承！》揭开墓中力量与继承资格的关联，多方争夺从战斗转向谁能承受遗留之力。",
"传承是古墓既有机制的展开，不把接受过程或每一缕力量命名为新术。",
"资格试探、光幕和灌注动作均属过程；标题中的传承不独立指一件器物。",
"本章阐明旧空间的功能，使前数章冲突获得目的，却没有额外首次称名。"),
"SU-001767": (
"《群战老鬼！》写多名强者围攻老者，联盟随威胁临时形成又不断摇摆。",
"老鬼是对战中的贬称或泛称，需随局部说话关系理解，不能据此新建人物。",
"群战阵势、联手次数与辱骂性称呼均不构成固定制度。",
"文学重心在多人合击和立场不稳，人物仍由既有姓名链区分。"),
"SU-001768": (
"《心动雷音！》以雷声触发心念、记忆与战机，外在雷势和内心震动彼此回响。",
"心动雷音是章题式并置，不自动成为一门雷法；正文已有雷系力量各按原名回指。",
"普通心跳、雷鸣和受惊反应均排除，亦不从四字标题反切器物。",
"题名把心理转折与天象声势叠在一起，价值在互文而非系统命名。"),
"SU-001769": (
"《道古无仙！》以道古一脉与仙族秩序的冲突作断语，人物的选择使古、仙分野进一步尖锐。",
"整句是立场性章题，不代表新宗门、境界或法则名称。",
"道古人物、仙族成员及否定句的普通用法分别按既有项处理。",
"章节用绝断语气收束阵营冲突，其概念张力不能被误读为独立制度。"),
"SU-001770": (
"《雨落东临青烟起！》转入东临宗旧忆，SU-001770-P0026由同门当面直呼苏道；雨、山路和青烟共同铺出七彩仙尊尚为弟子时的原初人生。",
"苏道只覆盖东临宗弟子后来被逐、创七道宗并成为七彩仙尊的连续人物；赵国大儒苏道是第三魂轮回阶段。",
"苏城、道术字样及无关同形不纳入；首见不得提前写入后来的尊号和分魂经历。",
"同门呼名先定完整二字人名，后篇再揭身份演化，姓—名切分仍因无独立称姓句而保留。"),
"SU-001771": (
"《翻手云道乾坤逆！》在SU-001771-P0018明示云道天术，翻手、云势与乾坤逆转共同呈现东临旧术的宏阔施展。",
"云道天术是具名术法；标题长句是其效果与气势的扩写，不作自由替换。",
"普通云气、翻手动作及前卷扭转乾坤章题均不并入术名。",
"正文锚把云道与天术组成完整称名，章题则提供施展意象，两层相接而不重叠。"),
"SU-001881": (
"《劫？造化？》写王林面对绿魔蝎族力量时，在灾劫与所得之间重新衡量炼化机会；问号保留结果未定的悬念。",
"劫与造化是本章两种判断方向，不构成并列境界或器物名称。",
"普通灾难、机缘及人物感叹均不从标题截成新项。",
"题名的两问服务于炼化成败的摇摆，章内没有独立新称名。"),
"SU-001882": (
"《借雷抹神》让王林在雷帝洲借雷帝珠施力，SU-001882-P0042同时锁定雷帝洲与雷帝珠；P0013的“祭祀请看”则第一次把祭祀置于绿魔蝎族呼语位。",
"雷帝洲是地点，雷帝珠是器物，祭祀是主持唤醒绿魔仪式的职衔；三者只在同次谋局中相交。",
"仙遗族共同祭祀是礼仪行为，不归绿魔职衔；雷霆、洲地与珠光也不能互相代替。",
"地点和器物由同锚的领属结构分开，职衔再由SU-001889-P0007“代代绿魔祭祀的身份”闭合。"),
"SU-001883": (
"《昔梦成真！》把早先设想的力量与眼前局势相接，人物发现曾经遥远的图景正以危险方式实现。",
"昔梦是回顾性意象，成真描述事件兑现，不另立梦境、预言或术法名称。",
"一般回忆、愿望和梦中文字均须有明确回指才进入本章互文。",
"章节的转折来自旧愿与现实重合，而不是新名物出现。"),
"SU-001884": (
"《各有图谋！》并列王林、绿魔一方及旁观势力的算计，表面合作下的目的逐层分岔。",
"图谋只指人物各自计划，不是一个组织或联合行动名。",
"暗中传念、临时约定和猜测均随说话者归属，不从共同行为造名。",
"多线谋局解释后续等待与反制，已有角色和器物足以承载。"),
"SU-001885": (
"《一场岁月年华》以漫长等待压缩修炼、守候和局势沉淀，时间流逝改变人物准备程度。",
"题名是时间性抒情表达，不是一种寿元单位或历法制度。",
"一场、岁月、年华的普通搭配和具体年数均不单独名物化。",
"本章通过时间跨度制造蓄力感，文学凝缩不产生新的设定。"),
"SU-001886": (
"《第九本源》写王林在既有本源序列中触及第九种力量，重点是数量位置与修炼突破。",
"第九只标在个人本源体系中的序位，不能脱离具体本源内容成为独立种类。",
"九道光、九次尝试和泛称本源均不因数词组合另立。",
"章节推进王林的多本源结构，序数标题仍从属于既有修炼体系。"),
"SU-001887": (
"《疯狂的造化！》在SU-001887-P0008引出仙极剑，王林借骤增机缘与险势驱动此剑进入后续炼化。",
"仙极剑是具名器物；疯狂与造化只是得到和使用它时的局势评价。",
"普通仙剑、剑气和机缘感叹不与完整剑名合并。",
"正文对器物的直接称名和持用链足以独立，标题负责表现所得之猛烈。"),
"SU-001888": (
"章题《绿魔炉！》直接点出炼化核心器物，王林把绿魔力量纳入炉中，使敌我生机与本源争夺集中到一炉。",
"绿魔炉是具体炉器，不与绿魔族、绿魔使者或一般炼炉互换。",
"炉火、炉影和炼化动作只描述状态；颜色相同的其他器物亦不归入。",
"题名、持有和炼化作用在同章闭合，器物边界稳定。"),
"SU-001889": (
"《气绝！！》写绿魔祭祀在绝境中自陈“我族代代绿魔祭祀的身份”，以念咒和献身完成其职分的最后显露。",
"这里复证SU-001882首见的祭祀职衔，气绝是人物结局而非另一称号。",
"一般断气、献身动作和共同祭礼均不能代替族内职衔。",
"身份自陈把代际延续与职责锁定，但不证明父子血缘、遴选方式或同时在任人数。"),
"SU-001890": (
"《奉献！》展开绿魔一方以生命、修为和仪式代价换取力量降临，奉献既是动作也是牺牲主题。",
"奉献在章内没有被自报为固定术名或制度，只随具体献祭行为理解。",
"献出的数量、血肉与咒句均不单独形成称名。",
"本章把前章祭祀身份推至行为后果，主题强度不改变名物范围。"),
"SU-001891": (
"《修为暴增！！》写力量灌入后修为跃升，同时埋下失控和反噬风险；增长是战局加速器。",
"修为暴增是状态判断，不是一层境界或一门增幅术。",
"具体增幅倍数、气息膨胀和境界比较均依人物当时状态。",
"章节强调短时力量变化，未给稳定名称与可复用规则。"),
"SU-001892": (
"章题《雷！》以单字聚焦雷霆决战，前文雷帝珠、借雷与本源力量在此汇成终局一击。",
"雷是母题和力量类别的回响，不因单字章题另立新术或新物。",
"雷鸣、雷光、雷系本源与既有雷法仍按各自上下文区分。",
"结尾把多条雷系线索压成一个声音与力量中心，文学收束胜于命名功能。"),
}


ROUTES = {
"SU-000530": "从P0012任命、铜令与完整姓名起读，再接后篇莫某／莫兄自称；同时与朱雀墓莫力海的人物链对照。",
"SU-000531": "沿化凡回忆、魔念侵入和妖兵挑衅三段回读，确认军种泛称没有转成专名。",
"SU-000532": "核持令入营、黑甲军阵与万人威压，服色和场所均按场景义辨认。",
"SU-000533": "锁P0054徐幽称名并顺读军法等待，人物反应与标题气氛分开。",
"SU-000534": "顺倒数、处决、散阵的因果复核，立威只作权力事件。",
"SU-000535": "联读P0043血魂丹与P0045潮汐深渊，一物一地分别承接姚惜雪的交易。",
"SU-000536": "从玉简条件读到破禁风险，所有名物回接前章既有链。",
"SU-000537": "围绕丹物真伪和王林推断回读，标题只复现血魂丹。",
"SU-000538": "以章题及正文凝炼、耗用仙晶的动作确认材料义。",
"SU-000539": "先核P0027青霖，再核章题六笔金符与雕像试炼，人物和器物分路。",
"SU-000540": "跟随三符合一和破限步骤，作为六笔金符的阶段使用回接。",
"SU-000541": "以章题、三笔符力和第十二石门转势辨认文学称句，并与后出云道天术分开。",
"SU-001760": "从再入古墓到禁制重启逐段复核，地点只作重返。",
"SU-001761": "追傀儡的受制动作与掌司气息，不从罕见题名臆造类别。",
"SU-001762": "以喝问、应战和战势变化辨认章题句的事件功能。",
"SU-001763": "核玄罗介入前后力量平衡，人物沿既有链回指。",
"SU-001764": "把围困、反扑和兽喻连读，排除新兽类或招式。",
"SU-001765": "核掌尊身份与魂态显化，保留人物—魂态层级。",
"SU-001766": "从争斗目的读到传承资格，过程不拆成器物或术名。",
"SU-001767": "按围攻各方与局部称呼辨人，老鬼不脱离说话关系。",
"SU-001768": "联读雷声、心念和战机，题名只承担心理—天象互文。",
"SU-001769": "沿道古与仙族立场冲突回读，不把否定断语制度化。",
"SU-001770": "从P0026同门呼名接P0035后续旧忆，再联SU-001772、001773的被逐创宗与尊号揭示。",
"SU-001771": "核P0018云道天术及章题效果，术名与气势性长句分层。",
"SU-001881": "围绕炼化得失与劫／造化两问复核，保留悬念而不造新类。",
"SU-001882": "联读P0013职衔呼告、P0042雷帝洲／雷帝珠和SU-001889身份自陈，三义分开。",
"SU-001883": "追旧愿、现实兑现及人物反应，昔梦成真只作回顾性题名。",
"SU-001884": "分别核三方计划和暗中传念，图谋按行动者归属。",
"SU-001885": "以等待、修炼和局势沉淀辨认时间意象，不另立历法。",
"SU-001886": "核本源数量序列与突破位置，第九只作序位。",
"SU-001887": "锁P0008仙极剑并接持用、炼化，标题造化只写局势。",
"SU-001888": "从章题绿魔炉读入炉中炼化和持有链，器物与族称分开。",
"SU-001889": "以P0007身份自陈回接P0013首呼，职衔复现而非新首见。",
"SU-001890": "沿献身、咒仪与力量降临回读，奉献保留动作和主题义。",
"SU-001891": "核灌力、跃升和反噬，修为暴增只作状态。",
"SU-001892": "把雷帝珠、借雷与终局雷击合读，单字题名作母题收束。",
}


def source_hashes() -> dict[str, str]:
    path = ROOT / "build/manifests/source-units.jsonl"
    return {row["source_unit_id"]: row["critical_sha256"] for row in read_jsonl(path)}


def new_scope_ids() -> list[str]:
    return [
        *(f"SU-{n:06d}" for n in range(530, 542)),
        *(f"SU-{n:06d}" for n in range(1760, 1772)),
        *(f"SU-{n:06d}" for n in range(1881, 1893)),
    ]


def batch_for(scope: str) -> str:
    n = int(scope[3:])
    if 530 <= n <= 541:
        return "M2-N0-V06-07"
    if 1760 <= n <= 1771:
        return "M2-N0-V11-14"
    return "M2-N0-V12-09"


def make_lit(scope: str, hashes: dict[str, str]) -> dict:
    f, b, e, r = J[scope]
    items = MEMBERS.get(scope, [])
    return {
        "scope_id": scope,
        "batch_id": batch_for(scope),
        "source_critical_sha256": hashes[scope],
        "inventory_status": "inventoried" if items else "no-new-items",
        "item_ids": items,
        "findings": f,
        "candidate_boundaries": b,
        "exclusions": e,
        "rationale": r,
        "producer_task_id": TASK,
        "status": "producer-reviewed",
    }


def make_route(scope: str, hashes: dict[str, str]) -> dict:
    items = MEMBERS.get(scope, [])
    return {
        "scope_id": scope,
        "batch_id": batch_for(scope),
        "source_critical_sha256": hashes[scope],
        "inventory_status": "inventoried" if items else "no-new-items",
        "item_ids": items,
        "notes": J[scope][0],
        "recall_routes": ROUTES[scope],
        "producer_task_id": TASK,
        "status": "producer-reviewed",
    }


def rebuild_n0() -> None:
    hashes = source_hashes()
    target = set(new_scope_ids())
    lit = [row for row in read_jsonl(N0_LIT) if row["scope_id"] not in target]
    route = [row for row in read_jsonl(N0_ROUTE) if row["scope_id"] not in target]
    lit_by = {row["scope_id"]: row for row in lit}
    route_by = {row["scope_id"]: row for row in route}

    lit_by["SU-000485"].update({
        "item_ids": ["NOM-000544", "NOM-002195", "NOM-002757"],
        "inventory_status": "inventoried",
        "findings": "SU-000485-P0054由司徒南明说黄泉指是三式杀招最后一式，P0078又出现东海与东海妖灵之门；一术、一地、一门在同章承担不同作用。",
        "candidate_boundaries": "黄泉指是司徒南所授末式，东海是地点，东海妖灵之门是门类空间；三者不因同章出现而混并。",
        "exclusions": "P0061“这一指黄泉”是指示性描述，不作为倒装称形首锚；一指黄泉与黄泉一指须从SU-000548的独立喝名起算。",
        "rationale": "P0054已把黄泉指的师承、序位和术法性质闭合，故术项归在本章；后篇只补同术受限称形。",
    })
    route_by["SU-000485"].update({
        "item_ids": ["NOM-000544", "NOM-002195", "NOM-002757"],
        "inventory_status": "inventoried",
        "notes": "司徒南在P0054界定黄泉指，P0078的东海与东海妖灵之门另属地点和空间门；三项按各自语义回指。",
        "recall_routes": "先核P0054至P0066的术法师承，再核P0078的地名和门；倒装称形只接SU-000548-P0103、P0105。",
    })
    lit_by["SU-000548"].update({
        "item_ids": [], "inventory_status": "no-new-items",
        "findings": "同一次黄泉指施展先在SU-000548-P0103喝出“一指黄泉”，再于P0105倒装为“黄泉一指”；两句都是司徒南末式的称形，而非第二术。",
        "candidate_boundaries": "一指黄泉与黄泉一指只在黄泉指施展链中使用，作为语序变化和意境扩写回挂同术。",
        "exclusions": "不保留错误表层“黄泉指”@P0105，也不把两种语序分别建立新术。",
        "rationale": "前章P0054已完成术项首见；本章提供两个真实独立短表层，因此范围自身不再承载新项目。",
    })
    route_by["SU-000548"].update({
        "item_ids": [], "inventory_status": "no-new-items",
        "notes": "P0103“一指黄泉”与P0105“黄泉一指”连续描写黄泉指同一次施展，范围只承载受限称形。",
        "recall_routes": "由P0097的黄泉指施展读到P0103、P0105两次喝名，再接SU-000586-P0059的并列回指。",
    })
    lit_by["SU-000550"].update({
        "item_ids": [], "inventory_status": "no-new-items",
        "findings": "莫厉海在本章以“莫某”、莫兄及第一副将关系延续与王林的盟友链，但完整姓名已经前移到SU-000530-P0012的统领任命。",
        "candidate_boundaries": "此处只复证左翼妖将莫厉海的姓氏和结盟关系，不再承担姓名首见。",
        "exclusions": "不得因旧首锚记录把莫厉海留在本章，也不与朱雀墓莫力海合并。",
        "rationale": "前锚已有官衔加完整姓名，后锚的自称和称兄只增强连续性；按叙事时间本章应为空。",
    })
    route_by["SU-000550"].update({
        "item_ids": [], "inventory_status": "no-new-items",
        "notes": "“莫某”、莫兄和第一副将关系复证莫厉海，却晚于SU-000530-P0012完整姓名。",
        "recall_routes": "将本章自称链回接SU-000530-P0012，并以夺舍老者莫力海的独立经历作排异。",
    })

    def splice(rows: list[dict], by: dict[str, dict]) -> list[dict]:
        result = []
        insert_after = {
            "SU-000529": [f"SU-{n:06d}" for n in range(530, 542)],
            "SU-001759": [f"SU-{n:06d}" for n in range(1760, 1772)],
            "SU-001868": [f"SU-{n:06d}" for n in range(1881, 1893)],
        }
        for row in rows:
            result.append(by[row["scope_id"]])
            for scope in insert_after.get(row["scope_id"], []):
                result.append(make_lit(scope, hashes) if by is lit_by else make_route(scope, hashes))
        return result

    write_jsonl(N0_LIT, splice(lit, lit_by))
    write_jsonl(N0_ROUTE, splice(route, route_by))


def replace_text(value: object, old: str, new: str) -> object:
    if isinstance(value, str):
        return value.replace(old, new)
    if isinstance(value, list):
        return [replace_text(x, old, new) for x in value]
    if isinstance(value, dict):
        return {k: replace_text(v, old, new) for k, v in value.items()}
    return value


def update_authorities() -> None:
    add_rows = read_jsonl(ADD)
    add = {row["item_id"]: row for row in add_rows}
    for item in ("NOM-002214", "NOM-002217"):
        add[item] = replace_text(add[item], "墨厉海", "莫厉海")
    natural = "妖海百浪|SU-000549-P0010|SU-000549"
    if natural not in add["NOM-002217"]["candidate_keys"]:
        add["NOM-002217"]["candidate_keys"].append(natural)

    add["NOM-003004"].update({
        "novel_sense": "逆行者之珠是一类人工祭炼、仿造天逆珠而成的失败品；王林曾一次收走十颗，诸珠大小轻重相同，却可各封不同逆行者神通。SU-001253用于推算生机的只是在持有组中取用的一颗，至SU-001267崩溃的局部实例链可以确认，不能反推为整组唯一器物。",
        "boundary": "收人工祭炼的复数仿天逆珠类别，并仅在SU-001253至SU-001267范围内追踪被选作推算的一颗；真正天逆珠、苍松子先前抛出的某一特定珠及组内其他个体均不混同。",
        "morphology": "[逆行者（珠中所封力量的来源类别）]＋[之珠（人工祭炼的珠类器物）]",
        "morphology_rationale": "“逆行者”限定各珠所封、所召的力量，“之珠”给出可复数器类；十颗并收和“其中一个”的语法排除天然唯一物读法。",
        "counterexamples": "不与真正天逆珠合并，也不把十颗仿珠压成同一件；只有SU-001253的推算珠到SU-001267崩溃构成可追踪的单体片段。",
        "uncertainty_confidence": "人工祭炼、仿天逆、十颗并存和失败品性质均为明文，类别判断可靠；推算珠在十颗中的个体序号及每颗对应哪位逆行者仍不可恢复。",
    })
    add["NOM-003004"]["upstream_decision"] = {
        "decision": "local-authorial-recombination", "source_ids": [],
        "claim": "小说以人工祭炼、仿天逆、十颗并存及各封神通共同界定这一复数珠类；推算至崩溃只锁其中一颗的局部经历。", "locator": ""
    }

    add["NOM-003336"].update({
        "novel_sense": "绿魔蝎族庙中主持唤醒绿魔大人之仪的职衔；族人先当面称老者为“祭祀”，老者后又以“我族代代绿魔祭祀的身份”自陈并念咒献身。代代延续只证明职分连续，不证明血缘世袭。",
        "boundary": "只指绿魔蝎族语境中可被直接呼告、主持庙中降临仪式的职衔及任职者；其他族群的祭礼行为仍归礼俗义。",
        "name_analysis": {
            "structure_type": "title", "surname_zh": "", "given_name_zh": "",
            "literal_elements": "[祭祀]：礼仪名称在绿魔蝎族语境中转指主持并奉请绿魔降临者的职衔。",
            "allusion_or_resonance": "词面保留祭礼行为的文化底色，正文借当面呼语和献身职责把它转成礼官称谓；未说明父子血缘或遴选制度。",
            "relationship_scope": "属于绿魔蝎族庙宇与降临仪式秩序；老者是当前持职者，书中未给他的个人姓名。",
            "disclosure_constraint": "SU-001882-P0013首见只让读者知道此称谓可以直接呼人；到SU-001889-P0007才揭示代代延续、念咒和献身职责。",
            "notes": "“代代”锁定职分连续，不足以推出同时在任人数、父子承袭或选任程序。",
        },
        "relations": [{
            "subject_id": "NOM-003336", "relation": "distinct-related-owner", "object_id": "NOM-000511",
            "anchor": "SU-001882-P0013",
            "rationale": "绿魔祭祀是可被呼告的主持者职衔，NOM-000511则是多人共同举行祭礼的行为；二者同源相关而语法槽位不同。"
        }],
        "upstream_decision": {
            "decision": "supported-upstream",
            "source_ids": ["SRC-MOE-REVISED"],
            "claim": "权威辞书只支持“祭祀”的礼俗基础义；本书在绿魔蝎族语境中以当面呼称和“代代……身份”把它转作跨代延续的礼官职衔，内证只证明职分连续，不证明血缘世袭。",
            "locator": "《重编国语辞典修订本》“祭祀”条；比对SU-001882-P0013与SU-001889-P0007的职衔句。",
        },
    })
    add["NOM-003337"].update({
        "depth": "C",
        "name_analysis": {
            "structure_type": "non-han-or-uncertain", "surname_zh": "", "given_name_zh": "",
            "literal_elements": "[苏道]为同门直接呼出的完整二字人名；正文没有独立称姓句，暂不切作“苏＋道”。",
            "allusion_or_resonance": "“道”与后来七道宗形成回响，但文本未把它解释为取名缘由；苏城及赵国轮回同名属于后续谱系回声。",
            "relationship_scope": "持名者是东临宗弟子，后来被逐、创七道宗并成为七彩仙尊；赵国大儒苏道只属于其第三魂的一次轮回人格。",
            "disclosure_constraint": "SU-001770-P0026首见只公开同门关系与受辱处境；SU-001772-P0005、SU-001773-P0014才揭示创宗和七彩仙尊身份，第三魂轮回更晚出现。",
            "notes": "完整二字称名可靠，姓—名边界未决；同形赵国大儒不是无关同名，也不是与原人同时存在的同一人格。",
        },
        "relations": [
            {"subject_id": "NOM-001253", "relation": "title-held-by", "object_id": "NOM-003337", "anchor": "SU-001772-P0005", "rationale": "苏道被逐后创七道宗并成为七彩仙尊，尊号指向原初人物，不平移给第三魂各世。"},
            {"subject_id": "NOM-001237", "relation": "third-soul-reincarnation-persona-of", "object_id": "NOM-003337", "anchor": "SU-001737-P0052", "rationale": "赵国大儒苏道是七彩仙尊第三魂轮回的一世，保存谱系联系同时维持年代和人格边界。"},
        ],
    })
    write_jsonl(ADD, [add[row["item_id"]] for row in add_rows])

    n1_rows = read_jsonl(N1)
    n1 = {row["item_id"]: row for row in n1_rows}
    n1["NOM-001984"].update({
        "context_anchor": "SU-000530-P0012",
        "anchor_excerpt": "“你虽未破我十崩，但以你之实力，统领一职却是做的，我左翼妖将莫厉海，封你为古妖城统领，掌一万妖兵！”左翼妖将说着，右手虚空一抓，其手中立刻多出一枚青铜色的令牌，一甩之下，直接飞向王林。",
        "morphology": "[莫（姓）]＋[厉海（双字名）]",
        "morphology_rationale": "任命句以官衔加完整姓名首报人物，后续“莫某”自称和“莫兄”称呼共同锁定莫为姓、厉海为双字名。",
        "novel_sense": "古妖城左翼妖将莫厉海，与王林交战后认可其力量，任其为统领并邀赴京都；双方由敌对转为利益结盟，十崩拳意和妖海百浪均属他的战斗体系。",
        "counterexamples": "朱雀墓中自称莫力海、肩有小猴并遭夺舍的老者是另一人；云厉海与墨厉海属于已修正讹写，不登记为称形。",
        "uncertainty_confidence": "P0012完整姓名与职衔同现，后文自称、称兄和军职关系连续，人物及姓界均可确定；厉海二字的取名寓意未释。",
    })
    n1["NOM-000752"].update({
        "morphology": "[西（姓）]＋[子凤（双字名）]",
        "morphology_rationale": "首轮呼名锁定人物；后文称西子墨为她家族中的表哥、称老妇人为“西家的老祖”，又明说西子凤是西家嫡系，三处共同排除复姓“西子”。",
        "novel_sense": "碎片会合时被直接呼名的女修西子凤，属于西家嫡系，与同族表哥西子墨和西家老祖处在同一宗族链中。",
        "counterexamples": "西施别称“西子”、凤凰意象及其他西姓人物均排除；“西子墨”中的共同前字来自西姓与子×双字名格式，不证明复姓。",
        "uncertainty_confidence": "呼名、女修身份、西家老祖、同族表哥和嫡系族人构成闭合家族证据，姓西名子凤可确定；子凤命意及家族命名辈分未释。",
    })
    n1["NOM-000929"].update({
        "kind": "title",
        "morphology": "[蚊兽（物种）]＋[王（族群位阶）]",
        "morphology_rationale": "“王”标示可由不同蚊兽个体占据的族群位阶；正文明确别处还有蚊兽王并出现另一王者，故不是王林金色蚊兽的唯一专名。",
        "novel_sense": "蚊兽族群中能以同族威压召聚群兽、参与王者争斗并接收败者部属的王者称号。王林所御金色个体是持续可追踪的一位蚊兽王，不垄断此称号。",
        "counterexamples": "普通蚊兽没有王位；金色和幼体是局部个体的外观、阶段称形，不是所有蚊兽王的必要条件，各位王者须按各自行动链区分。",
        "uncertainty_confidence": "复数王者、王斗和败群转投直接证明称号可复用；王位产生方式、同域并存数量及颜色是否常见仍未统一说明。",
    })
    n1["NOM-001111"].update({
        "morphology": "[遁尘（隐去修士气息、藏入凡尘）]＋[炼雷（炼化所得雷霆）]",
        "morphology_rationale": "王林压下气息、化作书生进入凡人城池藏身，同时继续炼化雷霆；两组动宾结构压缩同一主体的并行动作。",
        "novel_sense": "章题概括王林在战后隐入凡尘、借人间杂乱生机遮蔽追索，并把所夺雷霆纳入修炼的转场；敌手断掌逃走只是开篇余波。",
        "counterexamples": "不把敌手“断掌而遁”当作遁尘主线，也不把遁尘炼雷误作具名神通；同号另一章的正文仍须分开。",
        "uncertainty_confidence": "SU-001349-P0022至P0032连续给出压息、炼雷、化书生和入凡城，主体与动作可靠；章题是否兼取敌手逃遁为弱双关无法坐实。",
    })
    n1["NOM-001456"].update({
        "morphology_rationale": "“蓦然”写骤然转折，“回首”先在SU-002012-P0063落实为王林看见凤袍宋致的动作，后再扩展到谋局顿悟与终篇回望。",
        "novel_sense": "章题先由王林蓦然回首看见宋致的字面动作落地；SU-002077-P0038又以“灯火阑珊处的蓦然回首”比喻对天运子谋局的反算；SU-002079-P0087末尾女子真正回首，令动作、谋局与情感重逢形成三层递进。",
        "counterexamples": "普通转头动作若无宋致、灯火阑珊或终局谋算关系，不承担本项互文；此成句也不是术法名称。",
        "uncertainty_confidence": "三处调用的先后和功能均有明确锚句；原典出处由既有中文上游承接，小说内部次序不存在悬疑。",
    })
    n1["NOM-001500"].update({
        "morphology_rationale": "“云霞”是专名根，“星”是修士社会对其星球状外观和地点功能的分类；后文明说它是望月沉睡时收缩化成的形态。",
        "novel_sense": "联盟星域中被修士当作修真星居住、采矿的云霞星，物理上正是巨型望月沉睡时化成的星球状身体；所谓陆地是岁月积尘，望月苏醒一动即可抖落。",
        "counterexamples": "普通云霞不入；地名语义与望月物种名须分层，但在这一指称链上二者物理同指，不能再说星球只附着于望月身体。",
        "uncertainty_confidence": "“望月化作的云霞星”“化作云霞星的庞大望月”等明文反复闭合物理同指；修士社会何时误认它为普通星球未释。",
    })
    n1["NOM-001502"].update({
        "morphology_rationale": "“望月”限定骨的生物领属，“之骨”指其体内完整巨骨；矿脉只是岁月附着和误认，不进入名称结构。",
        "novel_sense": "沉睡望月体内的巨大真骨。王林与仙卫成功把它抽成两半，为逃命又抛还一半，最终只带走半截；天逆吸尽其中金属性后，余骨被投向巨门并由巨手从头到尾捏碎。",
        "counterexamples": "望月之骨不等同金炎矿、整只望月或普通凶兽遗骨；抽出的两半、归还的一半和最终毁掉的余骨是同一材料的数量与命运变化。",
        "uncertainty_confidence": "抽取两半、还回一半、天逆吸收金属性及余骨毁损均有连续明文；未实现的原炼器设想不改变实际结局。",
    })
    n1["NOM-003004"].update({
        "morphology": add["NOM-003004"]["morphology"],
        "morphology_rationale": add["NOM-003004"]["morphology_rationale"],
        "novel_sense": add["NOM-003004"]["novel_sense"],
        "counterexamples": add["NOM-003004"]["counterexamples"],
        "uncertainty_confidence": add["NOM-003004"]["uncertainty_confidence"],
    })
    for item in ("NOM-002214", "NOM-002217", "NOM-003336", "NOM-003337"):
        a = add[item]
        n1[item].update({
            "batch_id": a["n1_batch"], "zh_form": a["zh_form"], "kind": a["kind"],
            "context_anchor": a["context_anchor"], "anchor_excerpt": a["anchor_excerpt"],
            "morphology": a["morphology"], "morphology_rationale": a["morphology_rationale"],
            "novel_sense": a["novel_sense"], "counterexamples": a["counterexamples"],
            "uncertainty_confidence": a["uncertainty_confidence"],
        })
    # The accepted M2 dossiers are the frozen package topology for existing
    # items.  Literary refreshes do not authorize moving an item between those
    # packages.  New post-N0 items have no row in this map and retain their
    # explicitly assigned n1_batch above.
    with (ROOT / "data/nomenclature/dossiers.tsv").open(
        "r", encoding="utf-8", newline=""
    ) as handle:
        frozen_batches = {
            row["item_id"]: row["research_batch_id"]
            for row in csv.DictReader(handle, delimiter="\t")
            if row["stage"] == "M2" and row["status"] == "accepted"
        }
    batch_drift = [
        (item_id, row["batch_id"], frozen_batches[item_id])
        for item_id, row in n1.items()
        if item_id in frozen_batches and row["batch_id"] != frozen_batches[item_id]
    ]
    if len(batch_drift) not in {0, 65}:
        raise ValueError(
            f"unexpected frozen M2 package drift count: {len(batch_drift)}"
        )
    for item_id, _old_batch, frozen_batch in batch_drift:
        n1[item_id]["batch_id"] = frozen_batch
    write_jsonl(N1, [n1[row["item_id"]] for row in n1_rows])

    corr_rows = read_jsonl(CORR)
    corr = {row["item_id"]: row for row in corr_rows}
    for item in ("NOM-000752", "NOM-000929", "NOM-001111", "NOM-001456", "NOM-001500", "NOM-001502", "NOM-003004"):
        nr = n1[item]
        corr[item]["correction"].update({k: nr[k] for k in ("zh_form", "kind", "context_anchor", "morphology", "novel_sense", "counterexamples", "uncertainty_confidence")})
    corr["NOM-000752"]["name_correction"] = {
        "structure_type": "han-surname-given", "surname_zh": "西", "given_name_zh": "子凤",
        "literal_elements": "西为家族姓，子凤为双字名；西子墨共享西姓与“子×”名式。",
        "allusion_or_resonance": "“子凤”保留凤凰字面联想，但正文以西家嫡系和亲属链定姓，并未释取名寓意。",
        "relationship_scope": "西家嫡系女修西子凤，与同族表哥西子墨及西家老祖属于同一家族链。",
        "disclosure_constraint": "首轮呼名先定人物；SU-000852的家族表哥和西家老祖、SU-001477的嫡系族人才最终锁定姓界。",
        "notes": "后证推翻早先整名未切判断；不得再保留复姓西子或姓界未定。",
    }
    corr["NOM-000752"]["name_correction_reason"] = "西家老祖、同族表哥西子墨和西家嫡系三处内证共同锁定姓西名子凤。"
    write_jsonl(CORR, [corr[row["item_id"]] for row in corr_rows])

    form_rows = read_jsonl(FORMS)
    targets = [i for i, row in enumerate(form_rows) if row.get("item_id") == "NOM-002757"]
    if len(targets) != 2:
        raise RuntimeError(f"expected two NOM-002757 form rows, found {len(targets)}")
    history = []
    for i in targets:
        history.extend(form_rows[i].get("candidate_keys", []))
    first = form_rows[targets[0]]
    first.update({
        "zh_form": "黄泉一指", "relation_type": "other", "anchor": "SU-000548-P0105", "unit": "SU-000548",
        "boundary": "同一次黄泉指施展中的倒装长称，承接司徒南末式与黄泉生死意境；只在该术链中使用，不另立第二术。",
        "candidate_keys": list(dict.fromkeys(history + ["黄泉一指|SU-000548-P0105|SU-000548"])),
        "anchor_excerpt": "黄泉一指！",
    })
    second = form_rows[targets[1]]
    second.update({
        "zh_form": "一指黄泉", "relation_type": "other", "anchor": "SU-000548-P0103", "unit": "SU-000548",
        "boundary": "施术者独立喝出的语序变体，SU-000586又与黄泉指并列回指同一末式；普通“一指”动作和黄泉景语不入。",
        "candidate_keys": list(dict.fromkeys(second.get("candidate_keys", []) + ["一指黄泉|SU-000548-P0103|SU-000548"])),
        "anchor_excerpt": "一指黄泉！",
    })
    write_jsonl(FORMS, form_rows)

    pending_rows = read_jsonl(PENDING)
    pending = {row["item_id"]: row for row in pending_rows}
    pending["NOM-001984"]["upstream_decision"] = {
        "decision": "local-authorial-recombination", "source_ids": [],
        "claim": "SU-000530-P0012以“左翼妖将莫厉海”首报完整姓名，后文莫某、莫兄只补姓界与人物连续性；未见可替代这条书内命名链的外部源流。", "locator": ""
    }
    write_jsonl(PENDING, [pending[row["item_id"]] for row in pending_rows])


def rebuild_contract() -> None:
    additions = read_jsonl(ADD)
    active_add = {row["item_id"]: row for row in additions if row.get("formalization_disposition") != "exclude"}
    pending_rows = read_jsonl(PENDING)
    pending = {row["item_id"]: row for row in pending_rows}
    old = {row["item_id"]: row for row in read_jsonl(CONTRACT)}
    add_sha = file_sha(ADD)
    pending_sha = file_sha(PENDING)
    result = []
    ids = sorted(set(active_add) | set(pending), key=lambda x: int(x.split("-")[1]))
    for item in ids:
        previous = old.get(item, {})
        if item in pending:
            src = pending[item]
            upstream = src["upstream_decision"]
            legacy = {"disposition": upstream["decision"], "rationale": upstream["claim"]}
            source_path = "data/nomenclature/discovery/m2-pending-upstream-producer-literary-ledger.jsonl"
            source_sha = pending_sha
            record_sha = canonical_sha(legacy)
            depth_override = src.get("depth_override", "")
            depth_path = source_path if depth_override else ""
            depth_sha = pending_sha if depth_override else ""
        else:
            src = active_add[item]
            upstream = src["upstream_decision"]
            source_path = "data/nomenclature/discovery/m2-post-n0-accepted-additions-literary-ledger.jsonl"
            source_sha = add_sha
            record_sha = canonical_sha(upstream)
            depth_override = previous.get("depth_override", "")
            depth_path = previous.get("depth_source_path", "")
            depth_sha = previous.get("depth_source_sha256", "")
        result.append({
            "item_id": item, "depth_override": depth_override, "upstream_decision": upstream,
            "source_artifact_path": source_path, "source_artifact_sha256": source_sha,
            "source_record_sha256": record_sha, "depth_source_path": depth_path,
            "depth_source_sha256": depth_sha, "producer_task_id": TASK, "status": "producer-reviewed",
        })
    if len(result) != 1791:
        raise RuntimeError(f"upstream contract count {len(result)} != 1791")
    write_jsonl(CONTRACT, result)


def validate() -> None:
    expected = {N0_LIT: 1626, N0_ROUTE: 1626, N1: 3298, CORR: 316, ADD: 1353, FORMS: 297, PENDING: 454, CONTRACT: 1791}
    for path, count in expected.items():
        raw = path.read_bytes()
        rows = read_jsonl(path)
        if len(rows) != count:
            raise RuntimeError(f"{path.name}: {len(rows)} != {count}")
        if raw.startswith(b"\xef\xbb\xbf") or b"\r\n" in raw or not raw.endswith(b"\n"):
            raise RuntimeError(f"{path.name}: encoding/newline drift")
    lit = read_jsonl(N0_LIT); route = read_jsonl(N0_ROUTE)
    li = [(x["scope_id"], x["batch_id"], x["source_critical_sha256"], x["inventory_status"], x["item_ids"]) for x in lit]
    ri = [(x["scope_id"], x["batch_id"], x["source_critical_sha256"], x["inventory_status"], x["item_ids"]) for x in route]
    if li != ri or len({x[0] for x in li}) != 1626:
        raise RuntimeError("N0 literary/routing identity drift")
    if any((status == "no-new-items") != (not items) for _,_,_,status,items in li):
        raise RuntimeError("N0 empty/status invariant drift")
    n1 = read_jsonl(N1)
    n1_keys = ("item_id","batch_id","zh_form","kind","context_anchor","anchor_excerpt","morphology","morphology_rationale","novel_sense","counterexamples","uncertainty_confidence","producer_task_id","status")
    if any(tuple(x) != n1_keys for x in n1):
        raise RuntimeError("final N1 schema drift")


if __name__ == "__main__":
    rebuild_n0()
    update_authorities()
    rebuild_contract()
    validate()
    for p in (N0_LIT,N0_ROUTE,N1,CORR,ADD,FORMS,PENDING,CONTRACT):
        print(p.relative_to(ROOT).as_posix(), len(read_jsonl(p)), file_sha(p))
