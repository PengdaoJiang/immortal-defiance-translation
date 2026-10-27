"""Read locked TP96 P, apply this C's explicit deltas, emit patches; never write.

All delivery writes are made by apply_patch.  Validation uses the pinned standard
pipeline; only its census and current owner set are narrowed for the local run.
"""
from __future__ import annotations
import argparse
import copy
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
PJOB = ROOT / "build/cli-construction/resume-m2-tp96-payload-20261004-g/job-01"
TASK = "01a1052a-3773-7242-a88d-0f82ff575e72"
PTASK = "01a104d5-e3d1-7950-9301-2f89d7871c2a"
DISC = ROOT / "data/nomenclature/discovery"
MAP = DISC / "r1-20261004-tp96.attachment-map.json"
CURRENT = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature"
LOCKS = {
    PJOB / "build_payload.py": "A679FF02C7AC304F3A2C162BC9B3EA61F354E9BDB0DD6002B140A94C24C0AD14",
    PJOB / "payload/chinese-origins.tsv": "6DA12883A33AF7E79348D5519AF9988413F82547BBF4A6B203CEF3397FA1DDB8",
    PJOB / "payload/sources.tsv": "F9E0480FEEC1BA1E3CB018EEE7494DE3D8EDE893AD1766DCA5C7322CCD7241B0",
    PJOB / "payload/input-dispositions.fragment.json": "DCA98FE834537AE00A4C2A5CED3171100D93A0BE6E0943B667EDBB43235B42AF",
    MAP: "F6A1C80C8C91C99701D3489D86308617062F1A41041557381FAC0F8656E67BD4",
    DISC / "r1-20261004-six-local-interfaces.adjudication.md": "2BBA36894D8D5B8C78FD01AC6C5C4318BDEFBAC42251121EF8B7F8A1763B7150",
    DISC / "r1-20261004-six-local-interfaces.counter-review.md": "ACAB09A4F626776F9E1C185857666A1DCDB33281DDB32353BFB20E794929539C",
    ROOT / "scripts/novel_pipeline.py": "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294",
    CURRENT / "items.tsv": "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    CURRENT / "forms.tsv": "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
    ROOT / "build/zh-critical.txt": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
    DISC / "r1-20261004-religious-remaining.counter-review.md": "D89CDC9339E91AA2E151A084DEF73B32F9005183DCFAA7185B8B8C9AB9259060",
    DISC / "r1-20261004-religious-remaining.adjudication.md": "D2F273263DDE244DCC92295BA28863798669F20A2447403B05F94E5B5D7A199A",
}

# Explicit literary selection, not scores, fuzzy matching, or a family fallback.
# Empty source list denotes the actual NOM claims retained below, not exclusion.
SELECTION_TEXT = """
002|002|内丹义供鸟尸红珠的内丹猜测；云纹、云数和天逆认知不由丹经推定。
003|004|只取水中灵气的气论词域；筑基适用性是当地条件，不另挂筑基传统工夫。
011|005,007|元神主体与神识感知分别辨义；三境、极识及自取名不立现实阶位。
016|008,009,010|丹炉、炉鼎取炼丹器具与法器多义；反应炉保技术口吻，不挂活人炉鼎义。
017|002,005,029|内丹、丹药、元神分别支持兽丹与主体改用；不以胎婴概述包办兽丹，也不造传统兽丹等级。
019|011|布阵词义不软化李慕婉“并非阵法”的当地否定。
021|011,012|阵法与禁制分别取布阵、约束义；归类与灵活性不替别处统一分类。
030|013,008,009,015|玉简、丹炉、法器／法宝四物资格用现有器类背景；当地资源等级不套收徒礼制。
033|014,008|九鼎权位典故与炼丹鼎器分开；七／九数、仿制传闻及李慕婉之鼎不合物。
038|016,017|意境的文艺境界与輪迴背景分层；化凡亲情、木雕、哭泣和悟而未破不缩成宗教技术。
040|017|只取轮回背景；黑花凝魂时限、投生风险和父亲受事按当地，不挂无用途的意境或因果。
044|019|一炷香的燃烧时段义适用；回返区域和偏移是当次规则，不挂意境或换算分钟。
049|005|元神背景供四魂威胁；四魂是孙泰此次恐吓与能力，不沿误配的石珠云数说明。
051|011|布阵背景供空间阵法改用；八点、一次消耗、毁阵及猜想不变通用费率。
058|001,005,007,020|胎婴组件、元神与神识背景分开；黑影及断臂仍为具体猜想，不用结丹段替证元婴。
060|005,007,016|主体、感知与意境分层；肉身恢复、茶痕和各恢复宾语不合为痊愈通则。
067|017,102,103|依六接口C/A落实符构件的法术符号／书写语域比较，另保轮回循环／生命流转分义；两卷和生死轮回画轴分物，星点分时点，三祖来历仍猜测，不推绘符造兽或宗教图式。
071|007,020,021|神识与丈各有本地用途；最近者、十丈边界仍王林分析，不强挂问鼎典故或现代阈值。
075|022,023|越人歌只联系楚译嵌套叙事及悦慕不知的诗句张力；白薇轻吟不变公开告白或身份事实，“朝问道”另沿F11改句。
081|024,025,026,027|修仙、修真、修道分义及道的宽背景可用；“真／修己／非天道”仍天运子再解释，不作词源。
092|025|修真词域可供群体比喻；炼魂部落不因名称改变旧宗功法来源，不强挂道心。
098|029|丹药背景不等于有效丹；废丹、蓝血毒素与“助人死亡”各归当地判断，不沿误配四魂说明。
106|030|言出法随保政治法律义到法则效力的改用；七帅命名、借鼓及“若凭自身”不省。
107|014,028|道心及后段问鼎各有实际用途；圆满不等无悲无执着，不挂无关本源或阴阳生成。
109|014|问鼎权位背景可用；四十九天、未稳及十年后续分节点，不因量词家族回退到“刻”页。
113|005,007|主体与心识背景足用；仙卫真实境界、无意境、借力、灵智与旧忆不合，不借结丹概述解释制法。
123|034|五行金属性只给必要词域；金炎脉／骨、星体推测和取脉阶段沿TP，不增传统须数。
126|017|一世轮回按王平／王林及各说话人区分受事；不沿误配的鞭寄托说明。
128|035,036|甲子六十年与黄泉死后居处联想分层；交易、后出情意、誓言与请求分时点，不推冥婚。
134|023,037,027,032|闻道赴死与朝生夕死短生义并存；道的宽义不吞省词、对举和忘生知死的小说改句。
136|031|本源根源义足用；真实见识、故玄虚和申公虎领会分声源，不强挂道心。
138|016,018|因果与意境支持鞭的寄托；剥表识认、称名、彩数和后段记忆各守强度，不以物定人。
159|016,017,018|生死轮回入因果保悟境与构件背景；战中有效、荣耀限制、未全悟并存，不据屠星称谓断星球毁灭。
162|039|造化现页只列化育万物与福气幸运两义；鱼网喻与回赠谢老分用。832P78已有执掌命运譬喻，836P24再明说执网者，不作全场首次或辞书第三义。
163|040,041|两成语惊惧义供改用反差；小说鹤羽法宝、声音展开与兵器义不回退误认追兵，不挂道心。
170|013|恢复F04玉简媒介背景；荀芸岣古神语、能懂者和晚释义按TP，不挂炉鼎／法器或提前释义。
175|034|五行属性与葬土土类可比；同名妖刀另物，不据葬字补葬仪或宣布绝无借义。
178|009,010,102,104|六接口C/A仅作印器、手势与术名辨义；927P50确有菱形手势，灭神印为王族神通、灭神矛另项，真器在拓森、王林施幻体；不认证三密谱系或固定宗派印契。
179|027|道的宽义只服务“可算天道”自述；不同所见幽光及另显形不裁为同一客观身份。
189|042|王湾共享联与小说初日能力化分层；生／升保当地字，升锚1230P26；电子页异题记录不是两古籍校勘，阶段代价、信术及为婉儿／没有关联张力不消。
194|043|乾坤卦名／天地义可供术名构件；功／攻、菱符动作及功灵不因外源校字或立整术古源。
196||王维四字截句可用于章题与当地术／图名；两个既有owner和锚各留，绿轴仍王林“想必”。
203|017|轮回背景可用；柳眉／木冰眉、认母、自责及梦内外称名按TP，不把梦婚姻推至梦外。
208|005,007|元神与神识分义可用；主体炼剑、助手归印、剑再外凝不并为吞魂，身体上／体内分别保持。
211|005|元神背景服务九玄之变；九世象征与八次压缩依小说，第一变之灵非分身，不另挂外丹药物。
223||相濡／相忘与干鱼图有明确句面、图像及情感联系；对象李倩梅，1668阶段差异不补改画过程。
230|047|李清照首联只连人杰／鬼雄两分句；小说省字不等某一完整异文，战歌后文与各处声音渐强不并入古诗。
242|048|灯火阑珊和辛词只给尾景回首语感；鱼鸟前世仍疑问，身影不因词中那人补姓名。
246|049|因果构件有一般关系／行为受报背景；五源、弱小、自毁计划及玉佩阻毁属本书，不造哲学五源。
250|050|彼岸解脱与向往境地义服务召声诱引；共同召声、各自亲友声及永生许诺不改成旁白保证。
256|051|香火供奉、传承义可用；曾有、用术与不依攀升不同，毒／骗局判断及小缝未入第三步不变。
259|052|飞升期待供骗局反差；圈养、形神俱灭及全太古星辰类推不由辞书判真。
261|051|香火背景与强制灭魂／自愿反抗分开；群声递进、生还者不抹，不由供奉词推出自愿。
265|053|道号与本名分义足用；抵拒旧名、赐名与道路类比保当地层级，林殇子非王林已受名。
271||可定位禅林三段语汇供比较；TP三层骗术与NOM1588梦境中县试后心态分别应用，记忆自洽非客观履历，不认实修禅或梦后。
273|055,056|只取既裁森罗邻形多义作辨界；不认当地确定繁列义、冥火身份或整式古源，虚火情绪作用沿小说。
274||短梦辞义与李白序文是两个来源；连续句组只作引句上下文，四处人物声音、停顿、省略和身份披露分别保留，心琴不外放。
275||业火的恶业／苦报火背景有译前用途；王林主动执念火、代价、老朱雀判断和风险由小说承担，不判地狱刑罚。
277|060|碧落黄泉的遍索、生死相隔联想沿《诗话总龟》转引；诗化叙述与蓝梦轻语分声，不搬旧复仇动机。
278|061|《释氏六帖》卷3的天人寿尽衰相仅供母题比较；两套五指比拟、五源与五关不据外证制等价表。
282||佛向比丘讲过去世、猴误认月影、捞取坠水及后续提婆达多／六群比丘说法分层；小说实抽魂只与徒劳义比较，不断作者有意反写。
283|064|叶落归根的归乡／本源意象可共享；两叶同类非同物、来处未明，取叶回手不是返乡或统一术名。
284|065,066|两载体的《侠客行》重诺轻岳句可用，版本分开；血成梅不成为当场倒山术，承诺未因此已履。
289|067,068|轮回与地府背景供魂府藏改用反差；三府不套宗教地图，烨寞自述、逐阶条件及旁人是否同闻分别保留。
292|069|李广善射只给同名射艺共鸣；道忆／道记及声音回现沿TP，不合历史飞将。
297|070,071|五重伦理、回本真通行义及异体可用；修魂解释归人物，避雨纠正、未悟与未来入门礼不改现实教义。
305||杉shān／衫shān同音而物类有别，支持称名与血衣字戏；先见手段后揭旧号，不定植物种属或提前替名。
307|069|善射背景不认证旧箭材质或符文；旧箭／虚箭、左目黑血和宣占到实际取箭分阶段。
315|064|归根意象可供思亲与儿子声口；叶有根人有魂非已证整句出处，1561P67探望由当地证据承担。
317|067|轮回成分背景有用；若非链仍王林回望，不证明幕后安排、时间重置或改变仙力古气条件。
320|074|回眸一笑固定语与诗句供拆用张力；笑未回眸、回眸未笑、陌生目光方向各留，不搬旧NOM爱情强度。
323|075,076|《中论》特定论证与理净解释只供缘／空辨界；王林外力改变而有因、二者成果，先说结束再说成空并保“我理解的”，不校为各派标准义。
327|049|因果词义背景保留；叙述王林自创掌术，掌开为因、握掌为果、过程为缘，G16供辨界；不增王林口授、佛教手印或师承。
333|077|《饮酒》其五供东篱、南山、飞鸟句面呼应；四七字句是当地改写，不补采菊悠然、实地或朗诵者，守边仍未来意向。
335|049|因果只作构件背景；阵长名、轮部件、重凝及自愿合作条件由小说承担，不动非永不转。
337|067|凡人魂归轮回有通行背景；轮奴、英魂与首灵三年职责分意愿，不编宗教罪魂籍或写成已守完。
338|078|只与温酒出战而酒尚温的短促节拍比较；本书未温、续温、饮而寒及后段温了又温可读为预期异步，不断直接用典或九个月连续作战。
342|079|三魂七魄只给数目框架及辞书转引资格；幻中转述、自编战画与未知实迹各留，不配传统魂名。
345|080|天尊只取神圣尊号成分；烨素古皇、族叔称敬及收徒条件沿TP，不立亲叔谱或宗教位阶。
346|067|轮回只供成分背景；半盘自述、分裂天道旁白、完整疑问及吞并不同，不把问第三魂声归战老鬼本人。
347|081|只取五行土属性；两撮沙土实存、不足成种和“或许”照留，不强挂乾坤。
348|081|五行归一供释名背景；“大概”、昆虚眼前位置和外来来源不混，不强挂乾坤或证明融合成功。
349|082|乾坤天地义给敌术名背景；水种已成未大成及救水将反转由小说承担，不整包通挂五行表。
351|079|三魂七魄框架不校魂／魄异字，不把另场第七魂体自动并人或据传统认定仍缺。
363|083,084,085|火、炎、焰字形与义域可比，炎另有通焰；小说霸道、排他与归一不是字源公理，不校原句、不前灌1815烛火心自述。
380|081|只取火土五行属性；未得火铠、收到土甲、魂铠退图腾是不同状态，不强挂乾坤或造三甲体系。
381|086,087,088,089,090,091|保五尾字事／由／变／速／判和两解码断句；由有异调、判叛同音，速sù与变数shù非严格同音，数珠sù仅为限制，不改凭证原字。
388|080|天尊神圣尊号仅供称名成分；白发流称、仙罡级位、本名知者与问名依TP，不认最高神本人。
393|092,093|刘安传说及相关者受益义可辨熟语与首创夸口；生／成、公开复说、转述和内心分声，不移动物升仙机制。
399|069|善射共鸣不认证历史弓器或后裔；弓架嗡鸣、祖弓人物说与未来归还各保资格。
402|094|王弼本有／无关系只供文化参照；国师署名与隐手声不合身，先存在、失去、重凝、消散按当地，1967／1971为源单元非年份。
408|095|鸡肋只取价值有限而弃之可惜的辞书背景；不为每次贬词补犹豫心理，仙皇贬词、武封反掷、或许及十三／十五层条件不成客观排名。
409||九／久同音及数序／久远义可用；保“在第九次成功后”，不推九世或次次成功，不定周洛久姓名结构或无限永生。
422|098,067|无量劫的不可计量劫时与轮回成分仅挂TP吼辞；截断及回忆转实声各留，不认证整经为《法华经》或填固定年数，不与NOM-002251由妖宗太上长老说明的具体天劫合义。
423|099,100|亡在上心在下可供拆字；大徐与段注两种转引并存，亡wáng／忘wàng异调及忘另读wáng不定人物口音，保外声、内心及记忆声。
424|101|司南器物／指引义给文化名形；老将仍按姓名，旧名、南王现职及未来目标分开，不补转世史或拆姓。
"""
SELECTION = {}
for raw in SELECTION_TEXT.strip().splitlines():
    num, ids, judgment = raw.split("|", 2)
    SELECTION["TP-" + num] = ([f"SRC-M2-TP96-{int(x):03d}" for x in ids.split(",") if x], judgment)

def sha_bytes(b): return hashlib.sha256(b).hexdigest().upper()
def digest(p): return sha_bytes(p.read_bytes())
def read_json(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def read_tsv(p):
    with p.open(encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f, delimiter="\t"))
def json_text(x): return json.dumps(x, ensure_ascii=False, indent=2) + "\n"
def tsv_text(rows, header):
    s = io.StringIO(newline="")
    w = csv.DictWriter(s, fieldnames=header, delimiter="\t", lineterminator="\n")
    w.writeheader(); w.writerows(rows)
    return s.getvalue()
def ref(p): return {"path": p.relative_to(ROOT).as_posix(), "sha256": digest(p)}
def first_thread(p):
    with p.open(encoding="utf-8-sig") as f: return json.loads(f.readline())
def check_locks():
    assert first_thread(JOB / "stdout.jsonl") == {"type": "thread.started", "thread_id": TASK}
    assert first_thread(PJOB / "stdout.jsonl") == {"type": "thread.started", "thread_id": PTASK}
    req = read_json(PJOB / "request.json")
    assert req["task_id"] == PTASK and req["status"] == "failed" and "5400" in req["error"]
    assert not (PJOB / "handoff.md").exists()
    m = read_json(MAP)
    locks = dict(LOCKS)
    for r in m["locks"].values(): locks[ROOT / r["path"]] = r["sha256"]
    # Hash checks only; do not open the content of unused historical dependencies.
    for p, expected in locks.items(): assert digest(p) == expected, (str(p), digest(p), expected)
    return m

def build():
    mapping = check_locks()
    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline as pipe
    original = read_json(PJOB / "payload/input-dispositions.fragment.json")
    fragment = copy.deepcopy(original)
    origins_old = read_tsv(PJOB / "payload/chinese-origins.tsv")
    origins = copy.deepcopy(origins_old)
    sources_old = read_tsv(PJOB / "payload/sources.tsv")
    sources = {r["source_id"]: copy.deepcopy(r) for r in sources_old}
    source_audit = read_json(PJOB / "payload/source-audit.json")
    audits = {r["input_id"]: r for r in read_json(PJOB / "payload/input-audit.json")["records"]}
    maprows = {r["id"]: r for r in mapping["inputs"]}
    assert set(SELECTION) == set(maprows) and len(SELECTION) == 96
    assert len(origins) == 14 and len(sources) == 101
    assert max(int(r["claim_id"].split("-")[1]) for r in origins) == 19265
    assert max(int(s.rsplit("-", 1)[1]) for s in sources) == 101
    templates = {}
    for g in original["dispositions"]:
        for member in g.get("inherited_chain", {}).get("members", []):
            for claim in member["external_claims"]: templates.setdefault(claim["source_id"], copy.deepcopy(claim))
    for r in origins:
        templates.setdefault(r["source_id"], {k: r[k] for k in (
            "claim_type", "lineage", "claim_text", "source_id", "locator",
            "evidence_excerpt_or_fact", "accessed_at", "notes")})
    # The actual already-adopted Li Bai source was saved only in the P's sidecar.
    assert len(audits["TP-274"]["unprojected_tp_only_claims"]) == 1
    templates["SRC-M2-TP96-058"] = copy.deepcopy(audits["TP-274"]["unprojected_tp_only_claims"][0])
    urls = {r["source_id"]: r["source_url"] for r in source_audit}
    urls["SRC-M2-TP96-065"] = "https://zh.wikisource.org/wiki/李太白文集_(四庫全書本)/卷02"
    urls["SRC-M2-TP96-094"] = "https://zh.wikisource.org/zh-hans/%E9%81%93%E5%BE%B7%E7%B6%93_(%E7%8E%8B%E5%BC%BC%E6%9C%AC)#四十章"

    # Dates follow the explicitly identified original reading, not the date of a
    # later equal-meaning claim rewrite. Source ownership/IDs remain unchanged.
    original_aug10 = [1,2,3,4,5,6,7,9,10,11,12,13,14,15,16,19,20,21,23,24,25,26,27,29,31,32,33,36,37]
    for n in original_aug10:
        sid = f"SRC-M2-TP96-{n:03d}"
        sources[sid]["accessed_at"] = "2026-08-10"
    # P1 expressly records 08-10 reading and 08-28 refreshed formal rows for
    # the two idioms and 孤. Keep the original visit in this current projection.
    for n in (40, 41, 44): sources[f"SRC-M2-TP96-{n:03d}"]["accessed_at"] = "2026-08-10"
    sources["SRC-M2-TP96-066"]["accessed_at"] = "2026-08-28"

    renamed = {
        1: "道教文化资料库〈金丹四百字〉典籍概述", 2: "道教文化资料库〈内丹学〉",
        8: "道教文化资料库〈丹房鼎器〉", 20: "CBETA《增壹阿含经》卷七电子文本",
        27: "中国哲学书电子化计划《道德经》中文文本", 32: "中国哲学书电子化计划《周易·系辞上》中文文本",
        37: "中国哲学书电子化计划《毛诗正义》卷七·七之三蜉蝣疏（Wiki转录）",
        45: "维基文库王维《使至塞上》固定版oldid=1982320",
        61: "CBETA《释氏六帖》卷三电子转录（B13n0079）",
        65: "维基文库《李太白文集（四库全书本）》卷二〈侠客行〉转录",
        66: "中国哲学书电子化计划《全唐诗》〈侠客行〉中文转录",
        78: "《三国演义》温酒斩华雄段（古诗文网／古文岛现代节录）",
        98: "CBETA Online《妙法莲华经》卷三化城喻品电子文本",
    }
    for n, title in renamed.items(): sources[f"SRC-M2-TP96-{n:03d}"]["title"] = title
    for sid, s in sources.items():
        if s["source_kind"] == "dictionary" and "dict.revised.moe" in urls[sid] and not s["title"].startswith("教育部"):
            s["title"] = "教育部《重编国语辞典修订本》〈" + s["title"] + "〉"
        if "dict.variants.moe" in urls[sid]: s["publisher_or_owner"] = "台湾教育部（《异体字字典》）"
        elif "dict.revised.moe" in urls[sid]: s["publisher_or_owner"] = "台湾教育部"
        s["locator"] = urls[sid]
        s["notes"] = ("沿原锁P/C/A实读证据登记；本包装C未访问网页。访问日为既有实读日" + s["accessed_at"]
                      + "，不将本轮本地读稿日、claim重锁日或网页修订日冒充实访。来源ID保留；具体义项见claim locator及本组C/A。")
    for n in (20, 98):
        sources[f"SRC-M2-TP96-{n:03d}"].update(tier="primary-source", source_kind="scripture-edition", authority_level="primary", publisher_or_owner="财团法人佛教电子佛典基金会（CBETA电子文本）")
    sources["SRC-M2-TP96-061"].update(source_kind="classical-text", publisher_or_owner="财团法人佛教电子佛典基金会（CBETA电子转录）")
    sources["SRC-M2-TP96-054"].update(tier="primary-source", source_kind="classical-text", authority_level="primary")
    sources["SRC-M2-TP96-078"]["source_kind"] = "classical-text"
    sources["SRC-M2-TP96-075"]["publisher_or_owner"] = "Fu-Ming Lee个人目录（朝阳科技大学网站承载）"

    facts = {
        1: "〈金丹四百字〉概述中的胎婴生成、金丹及三元只支持元／婴组件背景；不是独立元婴阶位、兽丹分类或作者借用证明。",
        4: "机构辞书释灵气为灵妙之气，并列《管子·内业》及郭璞书证；这里只按辞书及其转引资格使用。",
        14: "《左传·宣公三年》2.1楚子问鼎、王孙满答构成权位企图的典故语境；只取所列中文电子文本，不证明小说问鼎阶位或整器古源。",
        20: "汉译《增壹阿含经》卷七将神识与形体之具对举，支持心识主体背景；不证明小说扫察、烙印、分识或提纯机制。",
        21: "辞書记录丈为长度单位；本批只取单位身份，不采用现代公制数值为小说十丈边界。",
        27: "《道德经》第1、25、42章中文电子文本支持道的不可尽言、本原及生成等宽义；不决定人物道路、身份或作者取源。",
        32: "《系辞上》5.1中文电子文本提供道与阴阳生成秩序的背景；不将小说圆满、可算天道等陈述立为通行教义。",
        37: "《毛诗正义》卷七·七之三蜉蝣疏的所列转录定位支持朝生夕死的短生义；Wiki电子转录不承担最早字形或影印校勘。",
        53: "教育部道号条释义1及所录书证支持修道别号与本名的区别；不证明所有称名均来自同一授号制度。",
        54: "识典《五灯会元》黄龙心禅师法嗣下青原惟信条有山水三段，末段作‘秪是山’；这里只取可定位语汇，不证最早出处、实修禅或心理通则。",
        58: "维基文库卷二十八《春夜宴从弟桃花园序》有天地／逆旅、光阴／过客、浮生若梦、为欢几何连续句组；题名、句内一本作异文和宴集上下文限所核电子转录，小说‘又为几何欢’仅相对此篇属复句。",
        60: "《诗话总龟》卷39转引《长恨歌》的碧落黄泉句，可支持上下遍索、生死相隔的联想；不是本轮另校《长恨歌》原刊。",
        61: "《释氏六帖》卷3所列五衰相现条只给天人寿尽、临终衰相的母题背景；这是汇编转引，非本轮直读《俱舍论》或校勘本，不带逐症与小说五关等价关系。",
        62: "《摩诃僧祇律》卷七所述为佛向比丘讲过去世故事：猴群误认井中月影为月而捞取，树折坠水；其后将猴主、群猴联系提婆达多、六群比丘而说相随受苦。比较点是月影、误认与捞取，不是经文肯定月球落井。",
        65: "《李太白文集（四库全书本）》卷二转录载《侠客行》‘三杯吐然诺，五岳倒为轻’；只取重诺轻岳关系，不混同另一《全唐诗》载体。",
        66: "《全唐诗》所列《侠客行》中文页有‘三杯吐然诺，五岳倒为轻’，支持重诺轻岳的比较；该载体的原登记访问日为2026-08-28，不沿同表另一转录的2026-10-03。",
        69: "《史记·李将军列传》电子中文文本记李广家世受射、善骑射，只供本书同名射艺共鸣，不证历史身份、后裔或作者直接借用。",
        71: "教育部反朴归真条记录回归本真通行义及异体；只按辞书义使用，不认证本书人物提出的统一修魂教义，也不授权校字。",
        75: "朝阳科技大学个人目录的《中论观四谛品第二十四》整理／转录页，论颂把因缘所生、空、假名、中道相联系，处在反驳空会使因果等不成立的论证中；科判、解释、现代讲记与论颂分层。未直接核CBETA官方正文或底本影像。",
        79: "教育部三魂七魄词条记录道教人体三魂七魄的数目框架，并转引《抱朴子·内篇·地真》；本批不采用传统魂魄逐名来配小说身份，未亲校引书。",
        83: "教育部异体字字典火A02383列huǒ及光焰／燃烧等义；字样与所转引释形只作文字背景，不认证小说排他或归一法则。",
        84: "教育部异体字字典炎A02390字样为双火相叠，yán的上腾、燃烧、酷热义与yàn通焰用法分列；辞书交叠不能改成本书三字绝对排斥。",
        85: "教育部异体字字典焰A02415列yàn、火旁及臽，含燃烧光热义；页面明确《说文》不录焰，不把右部说成火或伪造焰条。",
        91: "教育部《重编国语辞典修订本》“变数”条明确列 biàn shù（2026-10-04 实读）；此词中的数通常读 shù，不能援引单字“数”条参见数珠的 sù 读法来认证本处与速严格同音。",
        99: "教育部忘A01309字样支持上亡下心，并转引大徐本‘从心，从亡，亡亦声’与段注本‘从心，亡声’；语音wàng、读音wáng并列。只按辞书转引，不称亲校原书或纯会意唯一字源。",
        100: "教育部亡条于wáng下列失去、死去、通忘等用法，另音wú对应无义；只取当地需要的语义邻接，不把各义各音混用或指定人物口音。",
    }
    locators = {
        14: "《左传·宣公三年》2.1楚子问鼎、王孙满答",
        20: "《增壹阿含经》卷七，T02n0125_p0581a21—27；沿既有定位",
        21: "丈：长度单位义；不采用公制换算",
        27: "《道德经》第1、25、42章中文原文", 32: "《系辞上》5.1中文原文",
        37: "《毛诗正义》卷七·七之三，蜉蝣疏第9行所列短生语式；Wiki转录",
        44: "孤，形容词释义2引王维《使至塞上》",
        54: "《五灯会元》黄龙心禅师法嗣／青原惟信，山水三段；QLZ1602正文",
        58: "卷二十八《春夜宴从弟桃花园序》起句至罚依金谷酒数，页面oldid=784819",
        61: "《释氏六帖》卷3，[0051a13]五衰相现条；沿旧登记，不称本轮实访成功",
        62: "CBETA 2023.Q4重排电子书《摩诃僧祇律》卷七，PDF第110页／印页109；非影印",
        65: "《李太白文集（四库全书本）》卷二《侠客行》三杯吐然诺联",
        66: "《全唐诗》《侠客行》三杯吐然诺联",
        75: "观四谛品第二十四，论颂及反难／回应；与科判、解释、讲记分层",
        79: "三魂七魄：数目框架与辞书转引；不配小说魂名",
    }
    for sid, t in templates.items():
        n = int(sid.rsplit("-", 1)[1])
        t["accessed_at"] = sources[sid]["accessed_at"]
        old_local = t["locator"].split(" | ", 1)[1] if " | " in t["locator"] else sources[sid]["title"]
        t["locator"] = urls[sid] + " | " + locators.get(n, old_local)
        if n in facts: t["evidence_excerpt_or_fact"] = facts[n]
        if n == 1: t["claim_type"] = "historical-sense"
        if n in (8, 10): t["lineage"] = "daoist-religious"
        if n == 69: t.update(claim_type="allusion", lineage="classical")
        if n == 98: t.update(claim_type="historical-sense", lineage="chinese-buddhist")

    # Six-interface sources already independently read and adopted; no new web work.
    six_specs = [
        (102, "https://zh.daoinfo.org/wiki/%E7%AC%A6%E7%B1%99%E6%B3%95%E8%A1%93", "道教文化中心〈符籙法術〉wiki正文", "蓬瀛仙馆道教文化中心", "institutional-reference", "scholarly", "符、咒、掐诀等道术手段与剑、印等辅助器具分别列举；只作符构件比较及印器／手势辨义，不认证小说术式。", "TB/S1；2026-10-04可读wiki正文页尾显示oldid11621，但固定参数直访失败，不称已下载固定版。"),
        (103, "https://dict.revised.moe.edu.tw/dictView.jsp?ID=38286&la=0&powerMode=0", "教育部《重编国语辞典修订本》〈符籙〉ID38286", "台湾教育部", "dictionary", "institutional", "辞书的道家法术文字义可给符构件提供书写／施术语域比较；不证图谱每一图像为现实符文或符兽按绘符工序制造。", "AS/S11；2026-10-04动态词目实读；无独立历史网页快照。"),
        (104, "https://dict.revised.moe.edu.tw/dictView.jsp?ID=144349&la=0&powerMode=0", "教育部《重编国语辞典修订本》〈三密〉ID144349", "台湾教育部", "dictionary", "institutional", "三密词目在特定金刚乘语境中说明身、语、意实践及身密结手印；本批仅借手指姿势与印器的类别差别辨义，不据此认灭神印属于三密或固定宗派。", "AS/S17；2026-10-04动态词目实读；这是辨义参照，不是小说宗教来源认证。"),
    ]
    for n, url, title, publisher, kind, authority, fact, qualification in six_specs:
        sid = f"SRC-M2-TP96-{n:03d}"
        assert sid not in sources
        sources[sid] = dict(source_id=sid, tier="authoritative-reference", language="zh", source_kind=kind,
            authority_level=authority, title=title, publisher_or_owner=publisher, locator=url, accessed_at="2026-10-04",
            allowed_use=fact + " " + qualification,
            notes="仅继承六接口C第三节及TP067/178各节、A对应行；原来源实访属于TB/AS的C，本包装C未访问网页。")
        templates[sid] = dict(claim_type="established-sense", lineage="other-external-upstream", claim_text=fact,
            source_id=sid, locator=url + " | " + qualification, evidence_excerpt_or_fact=fact,
            accessed_at="2026-10-04", notes="有限比较／辨义，不向小说赋予宗教谱系；原访问日沿锁C。")

    for sid, s in sources.items():
        if sid in templates:
            # Metadata describes the actually selected source and its maximum use.
            # It does not retain an unrelated original NOM interpretation.
            s["allowed_use"] = templates[sid]["evidence_excerpt_or_fact"] + " 适用仍限本组现用C/A及其当地声源、条件、披露限制；不作作者直接取材、最早出处或全条目接受。"

    original_origin_by_id = {r["claim_id"]: r for r in origins_old}
    for r in origins:
        t = templates[r["source_id"]]
        for k in ("locator", "accessed_at", "claim_type", "lineage"): r[k] = t[k]
        if r["item_id"] == "NOM-003060":
            r["notes"] = "TP-223；R01沿旧CText来源及2026-08-28访问日。后出LR-C11实际另核维基文库《庄子·大宗师》，用于复核挂接适用性；不是同一网页、本claim不把它重记成独立源。对象李倩梅，不补画史或作者借用。"
        if r["item_id"] == "NOM-003285":
            r["claim_text"] = "《五灯会元》的山水三段语汇可供本项有限比较；当前1588P18—21仍在梦境中，叙述说如同这种意境，不是梦后或角色实修禅。TP-271刘金彪三层骗术是另一当地应用，不能混作同场。"
            r["evidence_excerpt_or_fact"] = facts[54]
        if r["source_id"] == "SRC-M2-TP96-062":
            r["evidence_excerpt_or_fact"] = facts[62]
            r["claim_text"] = "井中月影、误认与捞取提供比较背景；经文各说法层不省。小说却实抽魂，只作效力对照，不证作者有意反写。"
            r["notes"] += " PDF继承文件锁0F279600CE6EB479014FC928F2B0A59787A51B604F9818DB9EE4BC08F1EF067F；古魔魂预替、同源、重伤／轻敌、计次及捞婉魂只是痛感比拟照存。"
        r["evidence_receipt_id"] = ""
    # This is an actual allusion item, not a fabricated NOM for TP-only guidance.
    # A/C explicitly adopt the quoted phrase in this same 1394 context. The full
    # four-scene voice/heart-qin guidance stays at TP group level.
    item1154 = next(r for r in read_tsv(CURRENT / "items.tsv") if r["item_id"] == "NOM-001154")
    assert (item1154["zh_form"], item1154["kind"], item1154["context_anchor"]) == ("浮生若梦", "allusion", "SU-001394#heading")
    t = templates["SRC-M2-TP96-058"]
    origins.append(dict(claim_id="ZHOR-019266", item_id="NOM-001154", claim_type="allusion", lineage="classical",
        claim_text="《春夜宴从弟桃花园序》的‘浮生若梦、为欢几何’及相邻天地逆旅、光阴过客句组，为本项1394吟句提供句面与上下文参照；不能由共同引句确认青年身份。",
        source_id=t["source_id"], locator=t["locator"], evidence_excerpt_or_fact=t["evidence_excerpt_or_fact"],
        accessed_at=t["accessed_at"], evidence_receipt_id="", status="supported",
        notes="TP-274／NOM-001154已有实际allusion承载项；沿literary-two C40—51及A15—21，补P已采用却未选择的同项原序证据。不是新NOM、词形／身份改变或将全部TP文学指导命名化。引文为简体转写与现代句读，原页光隂、一本作异文各保；不收唐文粹异题断言，不倒填MOE书证。"))
    # TP-422 is a separate actual naming use. The existing NOM-002251 denotes
    # the specific calamity explained by the 妖宗太上长老 (religion62 C/A).
    # Do not attach a co-occurring 轮回 clause to that NOM or replace its voice
    # with the mountain shout. Preserve both cultural components as TP-only.
    origins = [r for r in origins if r["claim_id"] not in {"ZHOR-019264", "ZHOR-019265"}]
    templates["SRC-M2-TP96-098"]["evidence_excerpt_or_fact"] = "《妙法莲华经》卷三化城喻品所列劫时词例支持不可计量的久远时段；本批仅给TP-422吼辞中的无量劫构件提供背景，不认证无量劫经为该经别名，也不替具体天劫设定固定年数。"
    sources["SRC-M2-TP96-098"]["allowed_use"] = templates["SRC-M2-TP96-098"]["evidence_excerpt_or_fact"] + " 沿原2026-08-28实读定位，不以religion62的另一R28固定版代签此来源；本包装C未外查。"
    origins_by_id = {r["claim_id"]: r for r in origins}
    six_c = DISC / "r1-20261004-six-local-interfaces.counter-review.md"
    six_a = DISC / "r1-20261004-six-local-interfaces.adjudication.md"
    p1 = DISC / "r1-20261004-tp-001-213-external-screening.producer.md"
    c1 = DISC / "r1-20261004-tp-001-213-external-screening.counter-review.md"
    six_a_lines = six_a.read_text(encoding="utf-8").splitlines()
    six_c_lines = six_c.read_text(encoding="utf-8").splitlines(keepends=True)
    p_input_rows = {}
    for p in (p1, DISC / "r1-20261003-tp-214-427-external-screening.producer.md"):
        for line in p.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^\|\s*(TP-\d{3})\s*\|", line)
            if match and match.group(1) in SELECTION:
                p_input_rows[match.group(1)] = line.split("|")[3].strip()
    changes = []
    checked = []
    for g in fragment["dispositions"]:
        tp = g["input_ids"][0]
        before = copy.deepcopy(g)
        sids, judgment = SELECTION[tp]
        # Replace mixed P-first summaries with the reviewed local use. Exact old
        # locks remain in evidence; no A dossier is duplicated or modified here.
        g["in_book_interpretation"] = judgment
        g["later_translation_guidance"] = judgment
        if "literary_chain" not in maprows[tp] and tp not in {"TP-067", "TP-178"}:
            retained = p_input_rows[tp]
            if tp == "TP-107":
                retained = retained.replace("炉鼎设想可共享F09的活人物化提醒，但", "")
            g["in_book_interpretation"] += " 原P未冲突书内限制仍保留：" + retained
        if tp == "TP-274":
            g["required_claim_ids"].append("ZHOR-019266")
            g["limits"] = "R12只承现页短梦义及《初刻拍案惊奇》卷二八书证；李白原序是独立来源，不倒填辞书。引文为简体转写与现代句读，原页光隂及一本作异文照留，不采用唐文粹异题断言。四场的句序、停顿、省略、复句、声源与身份揭示不合并；李慕婉琴音不移给王林，心琴无外响；不证明作者取材版本或世界首创。"
            g["rationale"] = "采用文学两组A15—21及完整C40—51。原P把058留在未投影旁包而实际只选057，未落实已采李白来源。NOM-001154是现存浮生若梦allusion，1394同一吟句可附实质句面claim019266；四场声源与心琴指导仍留TP层，不新增对象或改标准schema。"
        elif tp == "TP-422":
            g["item_ids"] = []
            g["required_claim_ids"] = []
            g["local_anchors"] = [g["local_anchors"][0]]
            roles = audits[tp]["original_chain"]
            chain = {"schema_version": 2}
            for role, old_role in roles.items():
                chain[role] = {"task_id": old_role["task_id"], "artifact": {"path": old_role["path"], "sha256": old_role["sha256"]}}
            chain["counter_review"]["locks_producer_sha256"] = chain["producer"]["artifact"]["sha256"]
            a_text = (ROOT / chain["adjudication"]["artifact"]["path"]).read_text(encoding="utf-8").splitlines()
            excerpt = "\n".join(a_text[135:137])
            chain["adjudication"].update(locks_counter_review_sha256=chain["counter_review"]["artifact"]["sha256"], disposition="adopted-with-limits", disposition_excerpt=excerpt)
            scope = {k:v for k,v in audits[tp]["counter_review_scope"].items() if k != "text"}
            chain["members"] = [dict(item_id="", claim_ids=[], source_ids=[], name_analysis_ids=[], local_anchors=g["local_anchors"], adjudication_excerpt=excerpt, projection_sha256="0"*64, input_ids=[tp], external_claims=[], reviewed_scope=scope)]
            g["inherited_chain"] = chain
            g["limits"] = judgment + " 原019264／019265仅从本片段选择中移除，原P字节及占号保留不复用。NOM-002251的religion62 C/A独立采用不撤、不改，也不在本TP组重新签收。"
            g["rationale"] = "筛选C2第309行及筛选A第136—137行支持TP422的R25／R03构件；不能因同形无量劫把山峰吼辞声源和轮回并列句挂到独立的具体天劫条目。religious-remaining C124和A声源差分明确NOM2251由1287P43—46妖宗太上长老说明。此处保持两个八字符串TP-only结论，不造NOM、不改schema、不重审2251文化链。"
            for p in (DISC / "r1-20261004-religious-remaining.counter-review.md", DISC / "r1-20261004-religious-remaining.adjudication.md"):
                if ref(p) not in g["evidence"]: g["evidence"].append(ref(p))
        elif tp in ("TP-067", "TP-178"):
            a_line = next(x for x in six_a_lines if x.startswith(f"| {tp} |"))
            a, b = (103, 111) if tp == "TP-067" else (113, 123)
            scope = {"artifact": ref(six_c), "start_line": a, "end_line": b,
                     "sha256": sha_bytes("".join(six_c_lines[a-1:b]).encode("utf-8"))}
            chain = dict(schema_version=2,
                producer={"task_id": "01a1025c-a71d-76e0-ae5a-740b991f3ce5", "artifact": ref(p1)},
                counter_review={"task_id": "01a1044b-984f-71b1-b4c9-7533eea97925", "artifact": ref(six_c), "locks_producer_sha256": digest(p1)},
                adjudication={"task_id": "01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "artifact": ref(six_a), "locks_counter_review_sha256": digest(six_c), "disposition": "adopted-with-limits", "disposition_excerpt": a_line},
                members=[dict(item_id="", claim_ids=[], source_ids=[], name_analysis_ids=[], local_anchors=[g["local_anchors"][0]], adjudication_excerpt=a_line, projection_sha256="0"*64, input_ids=[tp], external_claims=[], reviewed_scope=scope)])
            g["inherited_chain"] = chain
            g["limits"] = a_line + " 采用的是后出C/A的有限适用；原Q09路由不再作为未闭接口消费。原P未被倒署为已读后出证据。本包装C没有网页实访。"
            g["rationale"] = "原P只把六接口A列入limits，仍消费旧筛选链及错误或不足来源。依六接口A对应行和C完整当地段更换实际挂接，有限比较／辨义并非宗教来源认证。"
            for p in (p1, six_c, six_a):
                if ref(p) not in g["evidence"]: g["evidence"].append(ref(p))
        else:
            # The original locks remain complete. The new selection is explicit
            # and supersedes the P's heuristic selection, not the prior judgment.
            g["rationale"] = "本包装C逐项对照当前所锁A、完整C本输入行及来源资格后选择；具体有效用途与限制：" + judgment
        if sids:
            member = g["inherited_chain"]["members"][0]
            selected = []
            for sid in sids:
                t = copy.deepcopy(templates[sid])
                t["claim_text"] = t["evidence_excerpt_or_fact"]
                t["notes"] = f"实际输入{tp}；当地用途与声源／条件界见本组in_book_interpretation、limits及锁定C/A。此为当前包装C的选择，不令旧任务签本轮字节，不证明作者直接借用。"
                if tp == "TP-067" and sid.endswith("017"):
                    t["claim_text"] = t["evidence_excerpt_or_fact"] = "只承轮回的循环／生命流转分义；六接口C/A不将辞书业力、六道自动挂入生死轮回画轴或其图像机制。"
                    t["locator"] += "；本项仅循环／生命流转辨义"
                if tp == "TP-067" and sid.endswith(("102", "103")): t["lineage"] = "daoist-religious"
                if tp == "TP-178" and sid.endswith(("102", "104")):
                    t["lineage"] = "other-external-upstream"
                    t["notes"] += " 只作印器／手势／术名辨义，不给灭神印赋道教、三密或佛教谱系。"
                selected.append(t)
            member["external_claims"] = selected
            member["source_ids"] = sorted(set(sids))
            if tp == "TP-381":
                g["limits"] += " " + facts[91] + " 此句沿五组A逐字补证；实读指原C/A于该日，本包装C未访问。"
            if tp == "TP-423": g["limits"] += " " + judgment
            if tp == "TP-162":
                g["limits"] = "W03后出A已明定双义及832P78／836P24时序。旧运数用途只作历史沿革，不另列第三辞书义；832P82王林回赠方向保留，不增神格、操控机制、法术或古代寓言归属。"
            if tp == "TP-170":
                g["limits"] = mapping["source_definitions"]["F04"]["limit"] + " 当前只挂玉简背景，晚释义与古神语声源沿TP。"
            # Remove source-family baggage only for concrete misattachments found
            # by this C. This is not the root's file-wide A-tail cleanup.
            if tp in {"TP-003","TP-011","TP-017","TP-033","TP-040","TP-044","TP-071","TP-092","TP-107","TP-109","TP-113","TP-126","TP-128","TP-136","TP-163","TP-179","TP-203","TP-211","TP-347","TP-348","TP-349","TP-380"}:
                g["limits"] = judgment + " 来源只按本组明确选择消费，不以词族键、邻项限制或关键词回退扩大适用。"
        # TP-075's retained F11 belongs to the older screening chain. The newer
        # C/A explicitly inherit it, and the exact P1 source/date remains linked.
        if tp == "TP-075":
            g["limits"] += " F11沿P1第41行的2026-08-10原访问，不倒署W01后出C独核了F11网页。"
        if tp == "TP-223":
            g["rationale"] += " R01的CText与LR-C11的维基文库为两载体；后者只作为已锁挂接复核，此处不重复立源claim。"
        if tp == "TP-282": g["limits"] += " " + facts[62] + " PDF定位第110页／印页109；继承文件锁0F279600CE6EB479014FC928F2B0A59787A51B604F9818DB9EE4BC08F1EF067F。"
        if "inherited_chain" in g:
            for member in g["inherited_chain"]["members"]:
                member["projection_sha256"] = pipe.canonical_payload_sha256(pipe._m2_external_inherited_member_projection(g, member, tables={"chinese-origins": origins, "name-analysis": []}, source_metadata=sources))
        selected_ids = sorted({origins_by_id[c]["source_id"] for c in g["required_claim_ids"]} | set(sids))
        scope_locks = [{k:v for k,v in x.items() if k != "text"} for x in audits[tp]["counter_review_scopes"]]
        if tp in ("TP-067", "TP-178"): scope_locks = [g["inherited_chain"]["members"][0]["reviewed_scope"]]
        checked.append(dict(input_id=tp, group_id=g["group_id"], source_ids=selected_ids, claim_ids=g["required_claim_ids"], item_ids=g["item_ids"], judgment=judgment, reviewed_scope_locks=scope_locks, current_record_sha256=pipe.canonical_payload_sha256(g)))
        # Exact field changes are data, not extra acceptance flags.
        for k in sorted(set(before) | set(g)):
            if before.get(k) != g.get(k):
                changes.append({"file": "input-dispositions.fragment.json", "record": tp, "field": k, "before": before.get(k), "after": g.get(k)})

    used_sids = {c["source_id"] for c in origins}
    for g in fragment["dispositions"]:
        used_sids.update(c["source_id"] for m in g.get("inherited_chain", {}).get("members", []) for c in m["external_claims"])
    source_rows = [sources[sid] for sid in sorted(used_sids)]
    for table, oldrows, newrows, key in [("sources.tsv", sources_old, source_rows, "source_id"), ("chinese-origins.tsv", origins_old, origins, "claim_id")]:
        old = {r[key]: r for r in oldrows}; new = {r[key]: r for r in newrows}
        for identity in sorted(set(old) | set(new)):
            if identity not in new or identity not in old:
                changes.append(dict(file=table, record=identity, field="row", before=old.get(identity), after=new.get(identity)))
            else:
                for field in old[identity]:
                    if old[identity][field] != new[identity][field]: changes.append(dict(file=table, record=identity, field=field, before=old[identity][field], after=new[identity][field]))
    fragment["notes"] = "本包装C的96输入完整替换片段；保留原输入，实际挂9个现有NOM。TP422改为TP-only，具体天劫NOM2251仍沿独立religion62链，不在此混挂吼辞。13条NOM claims、TP-only八字符串external_claims均待本轮独立A及真正PROJECT受控接受；不是全3765完成或M2接受。"
    # Large old A/C copies are not repackaged in the field diff. Exact object
    # hashes, field paths and source-membership changes make it reproducible.
    def compact_value(value):
        if isinstance(value, str) and len(value) <= 450: return value
        if value is None or isinstance(value, (int, bool)): return value
        if isinstance(value, list) and all(isinstance(x, str) for x in value): return value
        result = {"canonical_sha256": pipe.canonical_payload_sha256(value), "json_chars": len(json.dumps(value, ensure_ascii=False, sort_keys=True))}
        if isinstance(value, dict) and "members" in value:
            result["members"] = [{"input_ids": m["input_ids"], "source_ids": m["source_ids"], "projection_sha256": m["projection_sha256"]} for m in value["members"]]
        return result
    changes = [{**x, "before": compact_value(x["before"]), "after": compact_value(x["after"])} for x in changes]
    outputs = {
        "payload/chinese-origins.tsv": tsv_text(origins, list(origins_old[0])),
        "payload/sources.tsv": tsv_text(source_rows, list(sources_old[0])),
        "payload/input-dispositions.fragment.json": json_text(fragment),
        "field-diff.json": json_text({"counter_task_id": TASK, "producer_task_id": PTASK, "changes": changes}),
    }
    # A compact human-readable per-input record of actual independent checking.
    rows = ["# TP96逐项反审范围", "", "本表为本C实际检查记录，不是receipt或自动pass。来源支持与资格继承锁定C/A；本C检查来源选择、当前适用、译前用途和限制，未外查。完整结论见counter-review.md。", "", "| 输入 | 实际选择source尾号；NOM claim | 本C判断与消费边界 |", "|---|---|---|"]
    for r in checked:
        ids = ",".join(s.rsplit("-", 1)[1] for s in r["source_ids"])
        ids += ("；" + ",".join(r["claim_ids"])) if r["claim_ids"] else "；TP-only"
        rows.append(f"| {r['input_id']} | {ids} | {r['judgment']} |")
    outputs["checked-inputs.md"] = "\n".join(rows) + "\n"
    outputs["checked-inputs.json"] = json_text({"task_id": TASK, "records": checked, "web_access_count": 0, "negative_pool_rereview_count": 0})
    return outputs, fragment, origins, source_rows

def validate():
    outputs, fragment, origins, sources = build()
    for name, content in outputs.items():
        assert (JOB / name).read_bytes() == content.encode("utf-8"), f"reproduction mismatch: {name}"
    from scripts import novel_pipeline as pipe
    _, _, _, _, corpus, critical = pipe._current_corpus_for_assembly()
    assert critical == LOCKS[ROOT / "build/zh-critical.txt"]
    anchors = {r.paragraph_id: r.zh_critical for r in [*corpus.paratext_paragraphs, *corpus.paragraphs]}
    anchors.update({r.volume_id + "#heading": r.heading_critical for r in corpus.volumes})
    anchors.update({r.source_unit_id + "#heading": r.heading_critical for r in corpus.units})
    items = read_tsv(CURRENT / "items.tsv"); forms = read_tsv(CURRENT / "forms.tsv")
    target_ids = {i for g in fragment["dispositions"] for i in g["item_ids"]}
    owners = {r["item_id"]: r for r in items if r["item_id"] in target_ids}
    tables = {"items": items, "forms": forms, "chinese-origins": origins, "name-analysis": []}
    original_census = pipe.m2_external_input_census
    census_all = original_census({r["item_id"]: r for r in items})
    ids = set(SELECTION)
    assert ids <= set(census_all)
    selected_anchors = {a["anchor"] for g in fragment["dispositions"] for a in g["local_anchors"]}
    manifest = dict(schema_version=2, acceptance_profile=pipe.M2_EXTERNAL_PROFILE,
        screening_evidence=ref(JOB / "payload/input-dispositions.fragment.json"), source_critical_sha256=critical)
    try:
        pipe.m2_external_input_census = lambda actual: {k:v for k,v in original_census(actual).items() if k in ids}
        report = pipe.validate_m2_external_screening(manifest, critical, item_owners=owners, tables=tables,
            context_anchors={k: anchors[k] for k in selected_anchors}, research_sources_path=JOB / "payload/sources.tsv", receipts=None)
    finally:
        pipe.m2_external_input_census = original_census
    # Full census is reported without pretending this 96-input fragment covers it.
    global_report = pipe.validate_m2_external_screening(manifest, critical, item_owners={r["item_id"]: r for r in items}, tables=tables,
        context_anchors=anchors, research_sources_path=JOB / "payload/sources.tsv", receipts=None)
    tier_contract = {"primary-source": ({"classical-text","scripture-edition","critical-edition"},{"primary"}),
        "authoritative-reference": ({"dictionary","critical-edition","institutional-reference"},{"scholarly","institutional"})}
    source_errors = []
    for s in sources:
        kinds, auths = tier_contract[s["tier"]]
        if s["source_kind"] not in pipe.RESEARCH_SOURCE_KINDS or s["source_kind"] not in kinds or s["authority_level"] not in auths: source_errors.append(s["source_id"])
        assert s["locator"].startswith("https://") and not re.fullmatch(r"https://[^/]+/", s["locator"])
        assert s["title"] and s["publisher_or_owner"] != "来源页面所示机构"
    assert not source_errors, source_errors
    keys = {"claim_type","lineage","claim_text","source_id","locator","evidence_excerpt_or_fact","accessed_at","notes"}
    external = [c for g in fragment["dispositions"] for m in g.get("inherited_chain",{}).get("members",[]) for c in m["external_claims"]]
    assert all(set(c)==keys and all(isinstance(v,str) for v in c.values()) for c in external)
    assert {c["source_id"] for c in origins+external} == {s["source_id"] for s in sources}
    assert all(c["evidence_receipt_id"] == "" for c in origins)
    return dict(task_id=TASK, producer_task_id=PTASK, pinned_pipeline_sha256=LOCKS[ROOT / "scripts/novel_pipeline.py"],
        input_count=96, group_count=len(fragment["dispositions"]), positive_groups=sum(g["mode"]=="reuse" for g in fragment["dispositions"]),
        target_item_count=len(target_ids), nom_claim_count=len(origins), tp_only_group_count=sum(bool(g.get("inherited_chain")) for g in fragment["dispositions"]),
        tp_external_claim_count=len(external), source_row_count=len(sources),
        local_validation={k:report.get(k) for k in ("valid","complete","input_total","disposed_inputs","external_required_inputs","inherited_group_ids","errors")},
        global_validation={k:global_report.get(k) for k in ("valid","complete","input_total","disposed_inputs","errors")},
        full_census_count=len(census_all), missing_global_inputs=len(set(census_all)-ids), source_schema_errors=source_errors,
        reproduction="all six delivered data/audit artifacts match pure in-memory reconstruction byte-for-byte",
        local_method="Only census and owner set narrowed to 96 TP inputs and 9 actual NOM targets; same pinned validation rules. Actual current names require root PROJECT recomputation.",
        web_access_count=0, new_item_count=0, new_form_count=0, new_name_count=0, new_receipt_count=0,
        literary_acceptance=False, formal_m2_acceptance=False,
        files={name:sha_bytes(content.encode('utf-8')) for name,content in outputs.items()})

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["list", "chunk", "validate"])
    parser.add_argument("--artifact")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--count", type=int, default=22000)
    args = parser.parse_args()
    if args.action == "validate": print(json_text(validate())); return
    outputs, _, _, _ = build()
    if args.action == "list":
        print(json_text({k:{"chars":len(v),"bytes":len(v.encode('utf-8')),"sha256":sha_bytes(v.encode('utf-8'))} for k,v in outputs.items()})); return
    value = outputs[args.artifact]
    print(json.dumps(dict(path=args.artifact, offset=args.offset, total=len(value), content=value[args.offset:args.offset+args.count]), ensure_ascii=False))

if __name__ == "__main__": main()
