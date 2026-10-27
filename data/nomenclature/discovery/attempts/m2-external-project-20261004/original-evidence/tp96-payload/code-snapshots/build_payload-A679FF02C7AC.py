"""Reproduce the bounded TP-96 M2 attachment payload in this job only."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(r".")
sys.path.insert(0, str(ROOT))
JOB = Path(__file__).resolve().parent
PAYLOAD = JOB / "payload"
MAP = ROOT / "data/nomenclature/discovery/r1-20261004-tp96.attachment-map.json"
CURRENT = ROOT / "build/staging/m2-external-20261004-current-candidate/nomenclature"
TASK_ID = "01a104d5-e3d1-7950-9301-2f89d7871c2a"  # host stdout.jsonl thread.started
EXPECTED = {
    "map": "F6A1C80C8C91C99701D3489D86308617062F1A41041557381FAC0F8656E67BD4",
    "items": "BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF",
    "forms": "4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04",
    "pipeline": "31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294",
    "six_a": "2BBA36894D8D5B8C78FD01AC6C5C4318BDEFBAC42251121EF8B7F8A1763B7150",
    "six_c": "ACAB09A4F626776F9E1C185857666A1DCDB33281DDB32353BFB20E794929539C",
}
ORIGIN_HEADER = (
    "claim_id", "item_id", "claim_type", "lineage", "claim_text", "source_id", "locator",
    "evidence_excerpt_or_fact", "accessed_at", "evidence_receipt_id", "status", "notes",
)
SOURCE_HEADER = (
    "source_id", "tier", "language", "source_kind", "authority_level", "title",
    "publisher_or_owner", "locator", "accessed_at", "allowed_use", "notes",
)

# Adopted research source keys whose evidence was added after the TP screening.
# Cross-checks and derivative records are intentionally absent (e.g. L2-B,
# LM-S2/S4, BB-E2 for TP-275, and FC-S11 for the TP-381 positive claim).
DIRECT: dict[str, list[dict[str, str]]] = {
    "W01": [dict(url="https://zh.wikisource.org/w/index.php?oldid=2345658&title=%E8%AA%AA%E8%8B%91%2F%E5%8D%B711", title="《说苑》卷11固定电子转录 oldid=2345658", date="2026-10-04", kind="classical-text", lineage="classical", claim_type="allusion", fact="固定页正文包含越人歌的楚译及‘心說君兮君不知’；只保留其嵌套转述层与有限句面联系，不校影印、不推原越语或作者直借。", publisher="维基文库协作转录", tier="primary-source", authority="primary", qualification="所核固定电子转录；不能升为校勘定本、历史事件证明、原越语研究或作者取材路径。")],
    "W02": [dict(url="https://zh.wikisource.org/w/index.php?oldid=1982016&title=%E6%AC%A1%E5%8C%97%E5%9B%BA%E5%B1%B1%E4%B8%8B", title="王湾《次北固山下》固定电子转录 oldid=1982016", date="2026-10-04", kind="classical-text", lineage="classical", claim_type="allusion", fact="固定页载‘海日生殘夜，江春入舊年’及《江南意》附记；只用共享句与页面异题记录，不校小说‘升’字，不称两古籍版本校勘。", publisher="维基文库协作转录", tier="primary-source", authority="primary", qualification="结论限于所核固定电子页及其附记；不声称影印校勘、最早定本或作者直借。")],
    "W03": [dict(url="https://dict.revised.moe.edu.tw/dictView.jsp?ID=138695&la=0&powerMode=0", title="教育部《重编国语辞典修订本》‘造化’ID=138695", date="2026-10-04", kind="dictionary", lineage="modern", claim_type="established-sense", fact="现页列zào huà‘化育万物的大自然’与zào hua‘福气、幸运’两读两义；不另造辞书第三义或全书统一读音。", publisher="台湾教育部", tier="authoritative-reference", authority="institutional", qualification="只采用页面所列两读两义；所引古籍仍为辞书转引，不定最早义或作者直借。")],
    "L2-A": [dict(url="https://zh.wikisource.org/zh-hans/%E7%83%8F%E6%B1%9F_%28%E6%9D%8E%E6%B8%85%E7%85%A7%29", title="维基文库《乌江（李清照）》页面（oldid=1314608）", date="2026-10-04", kind="classical-text", lineage="classical", claim_type="allusion", fact="所核页面题《乌江》、署李清照并载全诗及两处一作；首联支持TP-230人杰／鬼雄两分句回声，网页底本未明，不作学术定本或版本谱系。", publisher="维基文库协作转录", tier="primary-source", authority="primary", qualification="仅按页面通行句面、题名及所列异文；不作底本校勘、版本谱系或直接取材史。")],
    "L2-C": [dict(url="https://zh.wikisource.org/wiki/%E6%9D%8E%E5%A4%AA%E7%99%BD%E9%9B%86%E5%88%86%E9%A1%9E%E8%A3%9C%E8%A8%BB_%28%E5%9B%9B%E5%BA%AB%E5%85%A8%E6%9B%B8%E6%9C%AC%29/%E5%8D%B728", title="维基文库《李太白集分类补注（四库全书本）》卷28（oldid=784819）", date="2026-10-04", kind="classical-text", lineage="classical", claim_type="allusion", fact="所核卷页载《春夜宴从弟桃花园序》连续句组；支持TP-274局部句组联系，不采用未见的《唐文粹》异题断言，不据此统一四处声源。", publisher="维基文库协作转录", tier="primary-source", authority="primary", qualification="页面版本号oldid=784819；未亲校影印或手稿，异题及作者取材路径不作结论。")],
    "LM-S1": [dict(url="https://www.shidianguji.com/book/QLZ1602/chapter/1km8ovqqdxrty", title="识典古籍《五灯会元》‘黄龙心禅师法嗣’正文", date="2026-10-04", kind="institutional-reference", lineage="chinese-buddhist", claim_type="allusion", fact="正文所见青原惟信三段山水语汇末段作‘秪是山’；仅用于TP-271可定位语汇与小说三层骗术的有限联系，不争最早归属。", publisher="识典古籍", tier="authoritative-reference", authority="scholarly", qualification="网站古籍转录；未校两书号底本，不称最早出处或独立历史事件证人。")],
    "LM-S3": [dict(url="https://buddhism.lib.ntu.edu.tw/FULLTEXT/sutra/T/T22n1425.pdf", title="台大佛学数字图书馆托管CBETA 2023.Q4《摩诃僧祇律》卷七PDF", date="2026-10-04", kind="scripture-edition", lineage="chinese-buddhist", claim_type="allusion", fact="PDF第110页／印页109载猴群误认井中月影、捞取坠水及前后说法层；故事用于比较月影、误认、捞取，不说月球真的落井。", publisher="国立台湾大学佛学数字图书馆（托管CBETA电子书）", tier="primary-source", authority="primary", qualification="台大托管的CBETA重排电子书，不是大正藏原页影印；按所核页码与说法层引用。")],
    "LM-S5": [dict(url="https://dict.revised.moe.edu.tw/dictView.jsp?ID=80299&la=0&powerMode=0", title="教育部《重编国语辞典修订本》‘海中捞月’ID=80299", date="2026-10-04", kind="dictionary", lineage="modern", claim_type="established-sense", fact="词条释徒劳并列水中捞月、猿猴取月等异式；不单立‘井中捞月’词头，也不决定小说术法义。", publisher="台湾教育部", tier="authoritative-reference", authority="institutional", qualification="机构辞书及其转引；仅支持水／海捞月的徒劳义，不裁小说术法。")],
    "LM-S6": [dict(url="https://dict.revised.moe.edu.tw/dictView.jsp?ID=152688", title="教育部《重编国语辞典修订本》‘叶落归根’ID=152688", date="2026-10-04", kind="dictionary", lineage="modern", claim_type="established-sense", fact="词条记录叶落归根的字面、本源与归乡义及相关书证；引书未在本链亲校，不证明‘叶有根、人有魂’整句出处。", publisher="台湾教育部", tier="authoritative-reference", authority="institutional", qualification="使用辞书及其转引资格；不声称亲校所引三书原版。")],
    "LM-S7": [dict(url="https://www.gushiwen.cn/shiwenv_929d759c3661.aspx", title="古诗文网／现古文岛‘温酒斩华雄’正文节录", date="2026-10-04", kind="literary-text-transcription", lineage="classical", claim_type="allusion", fact="现代节录正文载留酒、出战、携首返回而酒尚温的顺序；只供TP-338有限节拍比较，不作史实或古本校勘。", publisher="古诗文网／现古文岛", tier="primary-source", authority="primary", qualification="现代网站正文节录；不作史实、古本校勘或作者直接用典证明。")],
    "LM-S8": [
        dict(url="https://dict.revised.moe.edu.tw/dictView.jsp?ID=87801&la=0&powerMode=0", title="教育部《重编国语辞典修订本》‘鸡犬升天’ID=87801", date="2026-10-04", kind="dictionary", lineage="modern", claim_type="established-sense", fact="辞书记录刘安、余药、鸡犬升天传说及相关者受益的比喻义；《神仙传》只作辞书指引。", publisher="台湾教育部", tier="authoritative-reference", authority="institutional", qualification="辞书与其转引；未亲校《神仙传》卷六，不据此增动物升仙机制。"),
        dict(url="https://dict.revised.moe.edu.tw/dictView.jsp?ID=149756", title="教育部《重编国语辞典修订本》‘一人得道，鸡犬升天’ID=149756", date="2026-10-04", kind="dictionary", lineage="modern", claim_type="established-sense", fact="同一机构辞书第二词条列相关者因一人得势而受益的比喻义；与ID=87801不算两项独立古籍核验。", publisher="台湾教育部", tier="authoritative-reference", authority="institutional", qualification="去掉可选参数后正文可读；同机构辞书，不作独立古籍见证。"),
    ],
    "LM-S9": [dict(url="https://dict.revised.moe.edu.tw/dictView.jsp?ID=87779&la=0&powerMode=0", title="教育部《重编国语辞典修订本》‘鸡肋’ID=87779", date="2026-10-04", kind="dictionary", lineage="modern", claim_type="established-sense", fact="词条载低价值而弃之可惜的语义并列引书；只采用辞书义及其转引资格，不采用本次未核正文的《鸡肋编·序》附加故事。", publisher="台湾教育部", tier="authoritative-reference", authority="institutional", qualification="可核辞书义和页面所列书证；未亲校《后汉书》、苏轼集或《鸡肋编》原版。")],
    "BB-E1": [dict(url="https://dict.revised.moe.edu.tw/dictView.jsp?ID=152747&la=0&powerMode=0", title="教育部《重编国语辞典修订本》‘業火’ID=152747", date="2026-10-04", kind="dictionary", lineage="chinese-buddhist", claim_type="established-sense", fact="辞书记录恶业所招地狱火义并转引《大佛顶首楞严经》卷八；只保辞书所载佛教义域，不称亲校经本或小说全机制。", publisher="台湾教育部", tier="authoritative-reference", authority="institutional", qualification="引经为辞书转引；不把小说执念火等同受地狱刑罚。")],
    "BB-E3": [dict(url="https://www.cyut.edu.tw/~fmlee/To_become_Buddha/T1564/T1564_24.html", title="朝阳科技大学个人目录《中论观四谛品第二十四》整理／转录页", date="2026-10-04", kind="classical-text", lineage="chinese-buddhist", claim_type="historical-sense", fact="所读个人整理页分列论颂、科判、解释与讲记；可作有限文本参照，不证明逐字转自特定CBETA版本或官方正文。", publisher="朝阳科技大学个人目录（个人整理页）", tier="primary-source", authority="primary", qualification="仅据个人整理／转录页及其上下文；未直接核CBETA官方正文或底本影像，讲记不与古代论颂混同。")],
    "BB-E4": [dict(url="https://www.zgfxy.cn/yjcg/zgx/fy/40znxqjnc/content_979", title="理净《简述〈中论〉空的思想》", date="2026-10-04", kind="institutional-reference", lineage="chinese-buddhist", claim_type="historical-sense", fact="文章提醒诸宗解释不同，并以条件、因缘及无自性解释空；仅作理净解释的辅助，不代表各派共义。", publisher="中国佛学院网站", tier="authoritative-reference", authority="scholarly", qualification="学术解释辅助；不提升为全佛教共同定义或E3逐字准确性的证明。")],
    "BB-E5": [dict(url="https://zh.wikisource.org/zh-hans/%E9%81%93%E5%BE%B7%E7%B6%93_(%E7%8E%8B%E5%BC%BC%E6%9C%AC)#%E5%9B%9B%E5%8D%81%E7%AB%A0", title="维基文库《道德经（王弼本）》第四十章", date="2026-10-04", kind="classical-text", lineage="daoist-philosophical", claim_type="historical-sense", fact="所核章文及注文载万物、有、无的生成表述及以无为本的解释；仅描述该传本文本，不替小说统一有／无／空义。", publisher="维基文库协作转录", tier="primary-source", authority="primary", qualification="受传文本电子转录；非出土本、影像校勘或作者取材版本证明。")],
    "LR-C11": [dict(url="https://ctext.org/zhuangzi/great-and-most-honoured-master/zh", title="中国哲学书电子化计划《庄子·大宗师》泉涸鱼陆段", date="2026-10-04", kind="classical-text", lineage="classical", claim_type="allusion", fact="泉涸时鱼相濡以湿、相呴以湿与相忘于江湖构成对照；只用于TP-223双鱼画的有限张力，不补画作变化或作者直接取材史。", publisher="中国哲学书电子化计划", tier="primary-source", authority="primary", qualification="按本C实际读取的具名中文段落；不作古本校勘或作者直接借用证明。")],
}

FC_URLS = {
    "FC-S1": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=8929&la=0&powerMode=0", "教育部辞典‘杉’ID=8929", "杉 shān 与语音 shā、植物义；只支持红杉子称名双关，不定植物种属。"),
    "FC-S2": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=8930&q=1&word=%E8%A1%AB", "教育部辞典‘衫’ID=8930", "衫读shān并列衣物义；衣物字面与血衣效果仍由小说承担。"),
    "FC-S3": ("https://dict.variants.moe.edu.tw/dictView.jsp?ID=25505&la=0", "教育部异体字字典火A02383", "字样及义域包括光焰／燃烧；不证明小说霸道或归一法则。"),
    "FC-S4": ("https://dict.variants.moe.edu.tw/dictView.jsp?ID=25583&la=1", "教育部异体字字典炎A02390", "双火字样及上腾、燃烧、酷热义；另列通焰用法，辞书义域与小说论述分层。"),
    "FC-S5": ("https://dict.variants.moe.edu.tw/dictView.jsp?educode=A02415&powerMode=2", "教育部异体字字典焰A02415", "焰读yàn，火旁及光热义；页面明言《说文》不录焰，不补造古籍词条。"),
    "FC-S6": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=10908&la=0&powerMode=0", "教育部辞典‘由’ID=10908", "由读yóu并有原因等义；只支持原字转读背景，不强套通常句法。"),
    "FC-S7": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=10929&la=0&powerMode=0", "教育部辞典‘有’ID=10929", "有读yǒu的存在义与yòu通又分列；不能消掉由／有声调差。"),
    "FC-S8": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=724&la=0&powerMode=0", "教育部辞典‘判’ID=724", "判读pàn，列分辨、决断等义；与叛同音不增司法背景。"),
    "FC-S9": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=727&la=0&powerMode=0", "教育部辞典‘叛’ID=727", "叛读pàn，背离、违反义；与判同音而分义。"),
    "FC-S10": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=10114&la=0&powerMode=0", "教育部辞典‘速’ID=10114", "速读sù、快急义；不另造小说凭证的通顺解释。"),
    "FC-S12": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=5719&la=0&powerMode=0", "教育部辞典‘九’ID=5719", "九读jiǔ，数九义；保小说明确次数，不以泛多义冲淡。"),
    "FC-S13": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=5720&la=0&powerMode=0", "教育部辞典‘久’ID=5720", "久读jiǔ，时间长远义；不从字义推出无限寿命。"),
    "FC-S14": ("https://dict.variants.moe.edu.tw/dictView.jsp?educode=A01309", "教育部异体字字典忘A01309", "页面转引字形与亡在上、心在下及所录读音；不称亲校说文原书或古文字全史。"),
    "FC-S15": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=11548&q=1&word=%E4%BA%A1", "教育部辞典‘亡’ID=11548", "亡列失去、死去、通忘等义；只作语义邻接，异义异音不混用。"),
    "FC-S16": ("https://dict.revised.moe.edu.tw/dictView.jsp?ID=19166&la=0&powerMode=0", "教育部辞典‘变数’ID=19166", "词级拼音biàn shù；只补实通常shù，不增数学设定或命运论。"),
}
for key, (url, title, fact) in FC_URLS.items():
    DIRECT[key] = [dict(url=url, title=title, date="2026-10-04", kind="dictionary" if "variants.moe" not in url else "dictionary", lineage="modern", claim_type="form", fact=fact, publisher="台湾教育部／教育部异体字字典", tier="authoritative-reference", authority="institutional", qualification=fact)]

CHAIN_TASKS = {
    "screening_one": {
        "producer": ("01a1025c-a71d-76e0-ae5a-740b991f3ce5", "data/nomenclature/discovery/r1-20261004-tp-001-213-external-screening.producer.md", "94B87F8CBD6AA89782A77B206B44764145B9ADA6987DF6F2403CB587DC1FC5A9"),
        "counter_review": ("01a10286-aac7-7943-9a97-f51c2b2b4fe4", "data/nomenclature/discovery/r1-20261004-tp-001-213-external-screening.counter-review.md", "33B891D29011096E474E802A78E3211CAC81A799DA98EB983CDE48DD59621E1F"),
        "adjudication": ("01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "data/nomenclature/discovery/r1-20261004-tp-external-screening.adjudication.md", "6EB57910D4573507DF1331C8DD8BA7911BFA034919BE424C00FCA8993C0E57DF"),
    },
    "screening_two": {
        "producer": ("01a1025c-a733-7d42-ad8b-a837e9ad9da3", "data/nomenclature/discovery/r1-20261003-tp-214-427-external-screening.producer.md", "28911A4FF5334D3FAAD45E8D745E655E22AC3D9AF74A09C53CEF5F2F3B7A1CB2"),
        "counter_review": ("01a10280-d88d-7f41-ba04-b62e9a50873d", "data/nomenclature/discovery/r1-20261004-tp-214-427-external-screening.counter-review.md", "45EE6381A32B9BBB6855D8FE7E8C95587F3D65D82E1F0FCC71B42167BB044A1D"),
        "adjudication": ("01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "data/nomenclature/discovery/r1-20261004-tp-external-screening.adjudication.md", "6EB57910D4573507DF1331C8DD8BA7911BFA034919BE424C00FCA8993C0E57DF"),
    },
}
CHAIN_NAMES = {
    "new_three": ("screen_c1", "new_three_c", "new_three_a", "01a10286-aac7-7943-9a97-f51c2b2b4fe4", "01a102e1-3571-7d43-94ad-7829482f9f4a", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
    "literary_two": ("literary_two_p", "literary_two_c", "literary_two_a", "01a102c4-b7e3-7653-84b7-f698a667b112", "01a102d1-62cb-7611-abf6-bab7d015b82a", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
    "literary_motifs": ("literary_motifs_p", "literary_motifs_c", "literary_motifs_a", "01a102e1-5d52-7a33-b20e-679fcefc7792", "01a10303-dfa2-7922-9d7c-f609b332d485", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
    "buddhist_bounded": ("buddhist_bounded_p", "buddhist_bounded_c", "buddhist_bounded_a", "01a102c7-ccaf-7c12-93ed-6ff3ea388d18", "01a102ef-5178-7b41-b46a-104b456a5a3f", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
    "five_relations": ("five_relations_p", "five_relations_c", "five_relations_a", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85", "01a10288-7100-7940-8edc-13db6b9f5aa1", "01a102c4-dfea-7350-a665-db509f9a38ef"),
    "literary_remaining": ("literary_remaining_p", "literary_remaining_c", "literary_remaining_a", "01a10366-3442-71d3-9c9d-bf14b2ef9b70", "01a1038f-51f2-7da3-8106-96aea3707d00", "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest().upper()


def ref(path: Path) -> dict[str, str]:
    return {"path": path.resolve().relative_to(ROOT.resolve()).as_posix(), "sha256": sha(path)}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_tsv(path: Path, header: tuple[str, ...], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=header, delimiter="\t", lineterminator="\n", extrasaction="raise")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in header})


def md_links(text: str) -> list[tuple[str, str]]:
    out = []
    for m in re.finditer(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", text):
        out.append((m.group(1), m.group(2)))
    return out


def clean(text: str) -> str:
    return " ".join(text.split())


def first_line_with(lines: list[str], token: str, *, prefer_table: bool = True) -> tuple[int, str]:
    hits = [(i + 1, line) for i, line in enumerate(lines) if token in line]
    if not hits:
        raise ValueError(f"no exact line contains {token}")
    if prefer_table:
        for hit in hits:
            if hit[1].lstrip().startswith("|"):
                return hit
    return hits[0]


def section_links(text: str, key: str) -> list[tuple[str, str]]:
    pattern = re.compile(r"\*\*" + re.escape(key) + r"\b")
    m = pattern.search(text)
    if not m:
        return []
    nxt = re.search(r"\*\*F\d{2}\b", text[m.end():])
    block = text[m.start():m.end() + nxt.start()] if nxt else text[m.start():]
    return md_links(block)


def section_text(text: str, key: str) -> str:
    m = re.search(r"\*\*" + re.escape(key) + r"\b", text)
    if not m:
        return ""
    nxt = re.search(r"\*\*F\d{2}\b", text[m.end():])
    return text[m.start():m.end() + nxt.start()] if nxt else text[m.start():]


def source_defaults(url: str) -> dict[str, str]:
    if "dict.revised.moe.edu.tw" in url:
        return dict(tier="authoritative-reference", language="zh", source_kind="dictionary", authority_level="institutional", publisher_or_owner="台湾教育部", root="https://dict.revised.moe.edu.tw/", lineage="modern", claim_type="established-sense")
    if "dict.variants.moe.edu.tw" in url:
        return dict(tier="authoritative-reference", language="zh", source_kind="dictionary", authority_level="institutional", publisher_or_owner="台湾教育部教育部异体字字典", root="https://dict.variants.moe.edu.tw/", lineage="modern", claim_type="form")
    if "zh.daoinfo.org" in url:
        return dict(tier="authoritative-reference", language="zh", source_kind="institutional-reference", authority_level="scholarly", publisher_or_owner="蓬瀛仙馆道教文化资料库", root="https://zh.daoinfo.org/", lineage="daoist-religious", claim_type="established-sense")
    if "ctext.org" in url:
        return dict(tier="primary-source", language="zh", source_kind="classical-text", authority_level="primary", publisher_or_owner="中国哲学书电子化计划", root="https://ctext.org/", lineage="classical", claim_type="allusion")
    if "wikisource.org" in url:
        return dict(tier="primary-source", language="zh", source_kind="classical-text", authority_level="primary", publisher_or_owner="维基文库协作转录", root="https://zh.wikisource.org/", lineage="classical", claim_type="allusion")
    if "buddhism.lib.ntu.edu.tw" in url:
        return dict(tier="primary-source", language="zh", source_kind="scripture-edition", authority_level="primary", publisher_or_owner="国立台湾大学佛学数字图书馆（托管CBETA电子书）", root="https://buddhism.lib.ntu.edu.tw/", lineage="chinese-buddhist", claim_type="allusion")
    if "cyut.edu.tw" in url:
        return dict(tier="primary-source", language="zh", source_kind="classical-text", authority_level="primary", publisher_or_owner="朝阳科技大学个人目录（个人整理页）", root="https://www.cyut.edu.tw/", lineage="chinese-buddhist", claim_type="historical-sense")
    if "zgfxy.cn" in url:
        return dict(tier="authoritative-reference", language="zh", source_kind="institutional-reference", authority_level="scholarly", publisher_or_owner="中国佛学院网站", root="https://www.zgfxy.cn/", lineage="chinese-buddhist", claim_type="historical-sense")
    if "shidianguji.com" in url:
        return dict(tier="authoritative-reference", language="zh", source_kind="institutional-reference", authority_level="scholarly", publisher_or_owner="识典古籍", root="https://www.shidianguji.com/", lineage="chinese-buddhist", claim_type="allusion")
    if "gushiwen.cn" in url:
        return dict(tier="primary-source", language="zh", source_kind="literary-text-transcription", authority_level="primary", publisher_or_owner="古诗文网／现古文岛", root="https://www.gushiwen.cn/", lineage="classical", claim_type="allusion")
    return dict(tier="authoritative-reference", language="zh", source_kind="institutional-reference", authority_level="institutional", publisher_or_owner="来源页面所示机构", root=url.split("/", 3)[0] + "//" + url.split("/", 3)[2] + "/", lineage="other-external-upstream", claim_type="established-sense")


def main() -> None:
    from scripts import novel_pipeline as pipe

    started = json.loads((JOB / "stdout.jsonl").read_text(encoding="utf-8").splitlines()[0])
    if started != {"type": "thread.started", "thread_id": TASK_ID}:
        raise SystemExit("thread.started identity does not match this task")
    six_a = ROOT / "data/nomenclature/discovery/r1-20261004-six-local-interfaces.adjudication.md"
    six_c = ROOT / "data/nomenclature/discovery/r1-20261004-six-local-interfaces.counter-review.md"
    locks = {"map": MAP, "items": CURRENT / "items.tsv", "forms": CURRENT / "forms.tsv", "pipeline": ROOT / "scripts/novel_pipeline.py", "six_a": six_a, "six_c": six_c}
    for key, path in locks.items():
        if sha(path) != EXPECTED[key]:
            raise SystemExit(f"locked input drift {key}: {sha(path)}")

    mapping = load_json(MAP)
    records = mapping["inputs"]
    if len(records) != 96 or len({x["id"] for x in records}) != 96:
        raise SystemExit("TP-96 input map is incomplete or duplicated")
    map_locks = {}
    for key, value in mapping["locks"].items():
        path = ROOT / value["path"]
        actual = sha(path)
        if actual != value["sha256"]:
            raise SystemExit(f"attachment-map lock drift {key}: {actual}")
        map_locks[key] = {"path": value["path"], "sha256": actual}

    item_rows = load_tsv(CURRENT / "items.tsv")
    item_by_id = {row["item_id"]: row for row in item_rows}
    form_rows = load_tsv(CURRENT / "forms.tsv")
    for row in records:
        for item_id in row.get("target_item_ids", []):
            if item_id not in item_by_id:
                raise SystemExit(f"mapped current owner missing: {row['id']} {item_id}")
    target_ids = sorted({item for row in records for item in row.get("target_item_ids", [])})
    target_owners = {item_id: item_by_id[item_id] for item_id in target_ids}

    # Resolve all original chain documents by the attachment-map's locked paths.
    lock_doc = {key: ROOT / value["path"] for key, value in mapping["locks"].items()}
    p1 = ROOT / "data/nomenclature/discovery/r1-20261004-tp-001-213-external-screening.producer.md"
    p2 = ROOT / "data/nomenclature/discovery/r1-20261003-tp-214-427-external-screening.producer.md"
    if sha(p1) != CHAIN_TASKS["screening_one"]["producer"][2] or sha(p2) != CHAIN_TASKS["screening_two"]["producer"][2]:
        raise SystemExit("original screening producer lock drift")
    chain_docs: dict[str, dict[str, tuple[str, Path, str]]] = {}
    for chain_name, spec in CHAIN_TASKS.items():
        chain_docs[chain_name] = {role: (task, ROOT / path, digest) for role, (task, path, digest) in spec.items()}
    for chain_name, (pk, ck, ak, pt, ct, at) in CHAIN_NAMES.items():
        chain_docs[chain_name] = {
            "producer": (pt, lock_doc[pk], mapping["locks"][pk]["sha256"]),
            "counter_review": (ct, lock_doc[ck], mapping["locks"][ck]["sha256"]),
            "adjudication": (at, lock_doc[ak], mapping["locks"][ak]["sha256"]),
        }
    for chain_name, roles in chain_docs.items():
        for role, (_, path, expected) in roles.items():
            if sha(path) != expected:
                raise SystemExit(f"P/C/A lock drift {chain_name}/{role}: {sha(path)}")

    p1_text = p1.read_text(encoding="utf-8")
    p2_text = p2.read_text(encoding="utf-8")
    screen_c1_text = lock_doc["screen_c1"].read_text(encoding="utf-8")
    screen_c2_text = lock_doc["screen_c2"].read_text(encoding="utf-8")
    screen_a_text = lock_doc["screen_a"].read_text(encoding="utf-8")
    six_a_text = six_a.read_text(encoding="utf-8")
    origins_old = load_tsv(ROOT / "data/nomenclature/chinese-origins.tsv")
    old_claims = {row["claim_id"]: row for row in origins_old}
    base_sources = {row["source_id"]: row for row in load_tsv(ROOT / "data/research/sources.tsv")}
    old_claim_by_url: dict[str, list[dict[str, str]]] = {}
    for claim in origins_old:
        locator = claim.get("locator", "")
        if locator.startswith("http"):
            old_claim_by_url.setdefault(locator.split(" | ", 1)[0], []).append(claim)

    # The 14 F families are source-key summaries. Select only the source page
    # whose named subject matches the exact original P row; a no-match fallback
    # is recorded in source-audit and remains bounded by the locked C/A row.
    f_aliases = {
        "F01": {"修仙": ["修仙"], "修真九要": ["修真", "内丹", "修真国"], "修道": ["修道"]},
        "F02": {"元神": ["元神"], "金丹": ["金丹", "丹药", "血魂丹", "废丹", "兽丹"], "金丹四百字": ["金丹四百字", "内丹", "胎婴", "结丹"], "内丹学": ["内丹"], "筑基": ["筑基"], "炼气化神": ["化神", "炼气", "婴变"], "悟道录": ["婴变", "元婴"]},
        "F03": {"灵气": ["灵气"], "神识": ["神识", "元神"], "《增壹阿含经》卷七": ["佛典", "心识", "神识"]},
        "F04": {"玉简": ["玉简"]},
        "F05": {"阵法": ["阵法"], "禁制": ["禁制"]},
        "F06": {"意境": ["意境"], "本源": ["本源", "根源"], "《左传·宣公三年》": ["问鼎", "九鼎"]},
        "F07": {"轮回": ["轮回", "转生"], "因果": ["因果"], "黄泉": ["黄泉"]},
        "F08": {"五行": ["五行", "金灵根"], "乾坤": ["乾坤"]},
        "F09": {"丹房鼎器": ["炉鼎", "丹炉", "器物"], "偃月炉": ["身体", "内炼", "炉鼎"]},
        "F10": {"刻": ["刻"], "丈": ["丈"], "一炷香": ["炷香", "香"], "甲子": ["甲子"]},
        "F11": {"言出法随": ["言出法随"], "朝闻道，夕死可矣": ["朝问道", "朝生夕死", "闻道"], "旧检索页": ["朝生夕死", "短生"], "风声鹤唳": ["风声鹤唳"], "草木皆兵": ["草木皆兵"]},
        "F12": {"孤": ["大漠孤烟", "孤烟", "王维"], "固定版本诗文": ["大漠孤烟", "王维", "使至塞上"]},
        "F13": {"道心": ["道心"], "道德经": ["道", "天道"], "系辞上": ["本原", "生成", "道"]},
        "F14": {"法宝": ["法宝"], "法器": ["法器", "玉印", "令牌"]},
    }
    f_dates = {"F01": "2026-08-10", "F02": "2026-08-10", "F03": "2026-08-10", "F04": "2026-08-10", "F05": "2026-08-10", "F06": "2026-08-10", "F07": "2026-08-28", "F08": "2026-08-28", "F09": "2026-08-28", "F10": "2026-08-10", "F11": "2026-08-10", "F12": "2026-08-10", "F13": "2026-08-10", "F14": "2026-08-10"}
    f_a_rows = {}
    for key in [f"F{i:02}" for i in range(1, 15)]:
        f_a_rows[key] = next((line for line in screen_a_text.splitlines() if line.startswith(f"| {key} |")), "")

    p2_r_rows = {}
    for line in p2_text.splitlines():
        m = re.match(r"\|\s*(R\d{2})\s*\|", line)
        if m:
            p2_r_rows[m.group(1)] = line

    def f_specs(key: str, row: dict, producer_line: str) -> list[dict[str, str]]:
        links = section_links(p1_text, key)
        if not links:
            return []
        aliases = f_aliases.get(key, {})
        text = producer_line + " " + row.get("non_nomenclature_guidance", "")
        ranked = []
        for label, url in links:
            terms = aliases.get(label, [label])
            score = sum(1 for term in terms if term and term in text)
            ranked.append((score, label, url))
        best = max(x[0] for x in ranked)
        if row["id"] == "TP-196" and key == "F12":
            # The locked P/C/A expressly retains both the dictionary-backed
            # chapter-title owner and the fixed poem page for the distinct
            # candidate technique/image owner.
            selected = ranked
        else:
            selected = [x for x in ranked if x[0] == best and best > 0]
        fallback = not selected
        if fallback:
            selected = [ranked[0]]
        section = clean(section_text(p1_text, key))
        summary = clean(f_a_rows.get(key, ""))
        result = []
        for _, label, url in selected:
            matching = old_claim_by_url.get(url, [])
            old = next((x for x in matching if x["status"] == "supported" and x["claim_type"] != "novel-sense"), None)
            defaults = source_defaults(url)
            date = old["accessed_at"] if old else f_dates[key]
            if key == "F12" and "wikisource" in url:
                date = "2026-10-03"
            elif key == "F12" and "dict.revised.moe.edu.tw" in url:
                date = "2026-08-10"
            spec = dict(defaults)
            spec.update({
                "key": key, "url": url, "title": label, "accessed_at": date,
                "claim_type": old["claim_type"] if old else defaults["claim_type"],
                "lineage": old["lineage"] if old else defaults["lineage"],
                "fact": clean(old["evidence_excerpt_or_fact"] if old else f"P1所列{label}页面；对应C/A接受范围为：{summary}"),
                "qualification": clean(mapping["source_definitions"].get(key, {}).get("limit", "") + " " + summary),
                "source_row": section, "fallback": str(fallback).lower(),
            })
            result.append(spec)
        return result

    def r_specs(key: str) -> list[dict[str, str]]:
        line = p2_r_rows.get(key, "")
        if not line:
            return []
        links = md_links(line)
        claim_ids = re.findall(r"ZHOR-\d{6}", line)
        result = []
        used_urls = set()
        for claim_id in claim_ids:
            old = old_claims.get(claim_id)
            if not old:
                continue
            url = old["locator"].split(" | ", 1)[0]
            meta = base_sources.get(old["source_id"], {})
            defaults = source_defaults(url)
            if meta:
                meta_root = meta["locator"] if meta["locator"].endswith("/") else defaults["root"]
                defaults.update({"tier": meta["tier"], "language": meta["language"], "source_kind": meta["source_kind"], "authority_level": meta["authority_level"], "publisher_or_owner": meta["publisher_or_owner"], "root": meta_root})
            spec = dict(defaults)
            spec.update({"key": key, "url": url, "title": next((t for t, u in links if u == url), key), "accessed_at": old["accessed_at"], "claim_type": old["claim_type"], "lineage": old["lineage"], "fact": old["evidence_excerpt_or_fact"], "qualification": old["notes"], "source_row": line, "exact_claim_locator": old["locator"]})
            if key == "R12":
                correction = next((entry for entry in screen_c2_text.splitlines() if "R12来源描述修正" in entry), "")
                if not correction:
                    raise ValueError("R12 current-page correction is missing from locked C2")
                spec.update({
                    "title": "教育部《重编国语辞典修订本》“浮生若梦”现页",
                    "accessed_at": "2026-10-04",
                    "fact": "现页释义为人生短暂梦幻，所列书证为《初刻拍案惊奇》卷二八；不沿旧庄子／李白书证标签。",
                    "qualification": "只采用现页短梦义及《初刻拍案惊奇》卷二八书证；不替代TP-274李白序文句组，不判断旧页面版本。",
                    "source_row": correction,
                    "exact_claim_locator": url + " | 教育部“浮生若梦”现页：人生短暂梦幻义；书证《初刻拍案惊奇》卷二八",
                })
            result.append(spec)
            used_urls.add(url)
        # TP-owned source texts and bounded R24 references are not represented
        # by an old ZHOR row; carry only the exact link and P2/C2 accepted scope.
        for title, url in links:
            if url in used_urls:
                continue
            defaults = source_defaults(url)
            date_match = re.search(r"20\d\d-\d\d-\d\d", line)
            date = date_match.group(0) if date_match else "2026-10-03"
            if key == "R24":
                fact = "R24已裁只支持森罗邻形多义背景；不确认当地繁列义、整式古源或冥火身份。"
            elif key == "R22":
                fact = "TP-333自带《饮酒》其五转录及已核文本呼应；只承接所列文本与改写限制，不补缺句、实地或朗诵者。"
            else:
                fact = clean(line)
            spec = dict(defaults)
            spec.update({"key": key, "url": url, "title": title, "accessed_at": date, "claim_type": defaults["claim_type"], "lineage": defaults["lineage"], "fact": fact, "qualification": clean(line), "source_row": line})
            result.append(spec)
        return result

    # Current corpus text supplies local anchor digests; TP input anchors come
    # from the standard census, not from the attachment map's descriptive prose.
    _, _, _, _, corpus, current_critical = pipe._current_corpus_for_assembly()
    context_anchors = {entry.paragraph_id: entry.zh_critical for entry in [*corpus.paratext_paragraphs, *corpus.paragraphs]}
    context_anchors.update({f"{entry.volume_id}#heading": entry.heading_critical for entry in corpus.volumes})
    context_anchors.update({f"{entry.source_unit_id}#heading": entry.heading_critical for entry in corpus.units})
    if current_critical != sha(ROOT / "build/zh-critical.txt"):
        raise SystemExit("pipeline current corpus hash differs from declared D758 build")
    full_census = pipe.m2_external_input_census(target_owners)
    tp_census = {row["id"]: full_census[row["id"]] for row in records}
    for row in records:
        if tp_census[row["id"]]["anchor"] not in context_anchors:
            raise SystemExit(f"current D758 anchor missing: {row['id']} {tp_census[row['id']]['anchor']}")
        for item_id in row.get("target_item_ids", []):
            anchor = item_by_id[item_id]["context_anchor"]
            if anchor not in context_anchors:
                raise SystemExit(f"current NOM anchor missing: {row['id']} {item_id} {anchor}")

    def chain_for(row: dict) -> str:
        if row["id"] == "TP-327":
            return "screening_two"  # R02 is the positive claim; G16 is a bounded interface.
        if "literary_chain" in row:
            return row["literary_chain"]
        return "screening_one" if int(row["id"][3:]) < 214 else "screening_two"

    def chain_refs(name: str) -> dict[str, tuple[str, Path, str]]:
        return chain_docs[name]

    def evidence_for(row: dict, name: str) -> list[dict[str, str]]:
        selected = OrderedDict()
        for role_ref in chain_refs(name).values():
            _, path, digest = role_ref
            selected[(path.resolve(), digest)] = {"path": path.resolve().relative_to(ROOT.resolve()).as_posix(), "sha256": digest}
        selected[(MAP.resolve(), EXPECTED["map"])] = {"path": MAP.relative_to(ROOT).as_posix(), "sha256": EXPECTED["map"]}
        # Preserve later adjudicated corrections that are not the primary chain.
        extra_names = []
        if row["id"] in {"TP-271", "TP-282"}:
            extra_names = ["literary_remaining_p", "literary_remaining_c", "literary_remaining_a"]
        if row["id"] == "TP-327":
            extra_names = ["buddhist_bounded_p", "buddhist_bounded_c", "buddhist_bounded_a"]
        if row["id"] in {"TP-067", "TP-178"}:
            extra_names = ["six_a", "six_c"]
        for key in extra_names:
            path = lock_doc[key] if key in lock_doc else (six_a if key == "six_a" else six_c)
            digest = EXPECTED[key] if key in EXPECTED else mapping["locks"][key]["sha256"]
            selected[(path.resolve(), digest)] = {"path": path.resolve().relative_to(ROOT.resolve()).as_posix(), "sha256": digest}
        return list(selected.values())

    def find_c_scopes(row: dict, chain_name: str) -> list[tuple[dict[str, str], str]]:
        roles = chain_refs(chain_name)
        c_path = roles["counter_review"][1]
        c_hash = roles["counter_review"][2]
        lines = c_path.read_text(encoding="utf-8").splitlines(keepends=True)
        token = row["id"]

        def locked_range(first: int, last: int) -> tuple[dict[str, str], str]:
            if not 1 <= first <= last <= len(lines):
                raise ValueError(f"C scope line range outside {c_path.name}: {first}-{last}")
            text = "".join(lines[first - 1:last])
            return ({"artifact": {"path": c_path.resolve().relative_to(ROOT.resolve()).as_posix(), "sha256": c_hash},
                     "start_line": first, "end_line": last, "sha256": sha_text(text)}, text.rstrip("\r\n"))

        # Prefer the attachment map's explicit reviewed anchor. This prevents
        # a TP mention in a file-wide summary from masquerading as the exact
        # source/member scope selected for this input.
        marker = f"{chain_name}_c#"
        for part in row.get("literary_ref", "").split(";"):
            part = part.strip()
            if marker not in part:
                continue
            selector = part.split(marker, 1)[1].strip()
            if selector.startswith("L"):
                ranges = []
                for raw in selector.split(","):
                    match = re.fullmatch(r"L(\d+)(?:-(\d+))?", raw.strip())
                    if match:
                        first = int(match.group(1)); last = int(match.group(2) or first)
                        ranges.append((first, last))
                if ranges:
                    return [locked_range(first, last) for first, last in ranges]
            if selector.startswith("§"):
                anchor = selector[1:]
                heading_index = next((i for i, line in enumerate(lines)
                                      if line.lstrip().startswith("#") and anchor in line), None)
                if heading_index is not None:
                    heading = re.match(r"^\s*(#+)", lines[heading_index])
                    level = len(heading.group(1)) if heading else 6
                    end = next((i for i in range(heading_index + 1, len(lines))
                                if (match := re.match(r"^\s*(#+)\s", lines[i])) and len(match.group(1)) <= level), len(lines))
                    section = locked_range(heading_index + 1, end)
                    if token in section[1]:
                        return [section]
                    scoped_hits = [(i + 1, line) for i, line in enumerate(lines[heading_index:end]) if token in line]
                    if scoped_hits:
                        line_no, _ = scoped_hits[0]
                        return [locked_range(line_no, line_no)]

        if chain_name.startswith("screening_"):
            selector = row["screening_ref"]["c"]
            m = re.search(r"#L(\d+)", selector)
            if m:
                line_no = int(m.group(1))
                if 1 <= line_no <= len(lines) and token in lines[line_no - 1]:
                    return [locked_range(line_no, line_no)]
                else:
                    matches = [(i + 1, line) for i, line in enumerate(lines) if token in line]
                    if not matches:
                        raise ValueError(f"C1/C2 has no reviewed row for {token}")
                    start, _ = matches[0]
                    return [locked_range(start, start)]
            else:
                matches = [(i + 1, line) for i, line in enumerate(lines) if token in line]
                if not matches:
                    raise ValueError(f"C1/C2 has no reviewed row for {token}")
                start, _ = matches[0]
                return [locked_range(start, start)]
        else:
            matches = [(i + 1, line) for i, line in enumerate(lines) if token in line]
            exact_rows = [(i, line) for i, line in matches if re.match(rf"^\s*\|\s*{re.escape(token)}\s*\|", line)]
            preferred = exact_rows or [(i, line) for i, line in matches if line.lstrip().startswith("#")]
            if not preferred:
                group = row.get("research_group", "")
                preferred = [(i, line) for i, line in enumerate(lines, 1)
                             if group and re.search(rf"(?<![A-Z0-9]){re.escape(group)}(?![A-Z0-9])", line)]
            if not preferred:
                raise ValueError(f"successor C has no exact reviewed scope for {token}")
            start, _ = preferred[0]
            return [locked_range(start, start)]
        raise ValueError(f"no resolvable reviewed scope for {token} in {chain_name}")

    def find_c_scope(row: dict, chain_name: str) -> tuple[dict[str, str], str]:
        scopes = find_c_scopes(row, chain_name)
        return scopes[0]

    def a_excerpt(row: dict, chain_name: str) -> str:
        a_path = chain_refs(chain_name)["adjudication"][1]
        text = a_path.read_text(encoding="utf-8")
        token = row["id"]
        hits = [line for line in text.splitlines() if token in line and any(word in line for word in ("采用", "继承", "限缩", "限改", "可用", "保留"))]
        if hits:
            return hits[0].strip()
        for item_id in row.get("target_item_ids", []):
            hits = [line for line in text.splitlines() if item_id in line]
            if hits:
                return hits[0].strip()
        # Later bounded P/C/A chains may adjudicate a source-key or named TP
        # section without repeating the original TP token in the A prose.
        # Resolve the exact A anchor declared by the attachment map and retain
        # that locked section verbatim as the adjudication excerpt.
        marker = f"{chain_name}_a#§"
        a_anchor = next((part.split(marker, 1)[1].strip() for part in row.get("literary_ref", "").split(";") if marker in part), "")
        if a_anchor:
            a_lines = text.splitlines()
            heading_index = next((i for i, line in enumerate(a_lines) if (line.lstrip().startswith("#") or line.lstrip().startswith("**")) and a_anchor in line), None)
            if heading_index is not None:
                if a_lines[heading_index].lstrip().startswith("**"):
                    return a_lines[heading_index].strip()
                end = next((i for i in range(heading_index + 1, len(a_lines)) if re.match(r"^#{1,6}\s", a_lines[i])), len(a_lines))
                excerpt = "\n".join(a_lines[heading_index:end]).strip()
                if excerpt:
                    return excerpt
        selector = row.get("screening_ref", {}).get("a", "")
        selector_keys = [part.strip() for part in selector.rsplit("/", 1)[-1].split(",") if part.strip()]
        if selector_keys and all(re.fullmatch(r"[A-Z][A-Z0-9-]*", key) for key in selector_keys):
            for line in screen_a_text.splitlines():
                if not line.lstrip().startswith("|"):
                    continue
                cells = line.strip().strip("|").split("|")
                first_cell = cells[0].strip() if cells else ""
                normalized_members = []
                member_prefix = ""
                for raw_member in re.split(r"[、,，\s]+", first_cell):
                    named_member = re.fullmatch(r"([A-Z]+)(\d+)", raw_member)
                    if named_member:
                        member_prefix = named_member.group(1)
                        normalized_members.append(raw_member)
                    elif raw_member.isdigit() and member_prefix:
                        normalized_members.append(member_prefix + raw_member)
                matches_selector = False
                for selector_key in selector_keys:
                    prefix_match = re.fullmatch(r"([A-Z]+)(\d+)", selector_key)
                    in_group = bool(prefix_match and selector_key in normalized_members)
                    if first_cell == selector_key or in_group or re.search(rf"(?<![A-Z0-9]){re.escape(selector_key)}(?![A-Z0-9])", first_cell):
                        matches_selector = True
                        break
                if matches_selector:
                    return line.strip()
        # Family dispositions are exact table rows in the original screening A.
        screen_a = screen_a_text.splitlines()
        for key in row.get("source_keys", []):
            hit = next((line.strip() for line in screen_a if line.startswith(f"| {key} |")), None)
            if hit:
                return hit
        raise ValueError(f"no exact A disposition excerpt for {token} in {chain_name}")

    def p_input_line(row: dict, chain_name: str) -> str:
        p_path = chain_refs(chain_name)["producer"][1]
        text = p_path.read_text(encoding="utf-8")
        token = row["id"]
        line = next((line.strip() for line in text.splitlines() if token in line and line.lstrip().startswith("|")), "")
        if not line:
            line = next((line.strip() for line in text.splitlines() if token in line), "")
        return line

    # R keys reuse the exact already-reviewed source claim and locator in P2;
    # F keys select the narrowest named page appearing in P1 for this input.
    specs_cache: dict[tuple[str, str], list[dict[str, str]]] = {}
    def selected_sources(row: dict, producer_line: str) -> list[dict[str, str]]:
        keys = list(row.get("source_keys", []))
        if row["id"] == "TP-230":
            keys = ["L2-A"]
        elif row["id"] == "TP-271":
            keys = ["LM-S1"]
        elif row["id"] == "TP-275":
            keys = ["BB-E1"]
        elif row["id"] == "TP-282":
            keys = ["LM-S3", "LM-S5"]
        elif row["id"] == "TP-327":
            keys = ["R02"]
        elif row["id"] == "TP-381":
            keys = [key for key in keys if key != "FC-S11"]
        # Duplicated/derivative interfaces remain in audit but do not create a
        # positive source claim.
        keys = [key for key in keys if key not in {"Q09", "LM-S2", "LM-S4", "LR-S28", "LR-S29", "BB-E2"}]
        out = []
        for key in keys:
            cache_key = (row["id"], key)
            if cache_key in specs_cache:
                out.extend(specs_cache[cache_key]); continue
            if key.startswith("F") and key[1:].isdigit():
                found = f_specs(key, row, producer_line)
            elif key.startswith("R") and key[1:].isdigit():
                found = r_specs(key)
            elif key == "B04":
                url = "https://dict.revised.moe.edu.tw/dictView.jsp?ID=138695&la=0&powerMode=0"
                spec = source_defaults(url)
                spec.update({"key": key, "url": url, "title": "教育部辞典‘造化’旧B04有限采用义", "accessed_at": "2026-08-28", "claim_type": "established-sense", "lineage": "modern", "fact": "旧B04仅采用造化的福分／运数义；TP-162不由此获得辞书第三义或执网者新读法。", "qualification": "只沿原B04运数义；后出W03单独补入化育万物／福气幸运两义。", "source_row": screen_c1_text})
                found = [spec]
            else:
                found = [dict(key=key, **spec) for spec in DIRECT.get(key, [])]
            if not found:
                raise ValueError(f"no source resolution for selected key {key} on {row['id']}")
            normalized = []
            for spec in found:
                if "key" not in spec:
                    spec = {"key": key, **spec}
                # Preserve a successful exact legacy locator and original date.
                spec.setdefault("accessed_at", spec.get("date", "2026-10-04"))
                spec.setdefault("source_row", "")
                normalized.append(spec)
            specs_cache[cache_key] = normalized
            out.extend(normalized)
        return out

    current_claims: list[dict[str, str]] = []
    source_rows_by_bundle: OrderedDict[str, dict[str, str]] = OrderedDict()
    source_ids: dict[str, str] = {}
    source_audit = []
    audit_rows = []
    groups = []
    identity = 19252

    def register_source(spec: dict[str, str], input_id: str) -> str:
        url = spec["url"]
        defaults = source_defaults(url)
        defaults.update({k: v for k, v in spec.items() if k in {"tier", "language", "source_kind", "authority_level", "publisher_or_owner", "lineage", "claim_type"}})
        root_url = spec.get("root", defaults["root"])
        # Use a source key per exact public locator/date and accepted use.
        bundle_key = json.dumps({"url": url, "date": spec["accessed_at"], "qualification": spec.get("qualification", ""), "title": spec.get("title", "")}, ensure_ascii=False, sort_keys=True)
        if bundle_key in source_ids:
            return source_ids[bundle_key]
        sid = f"SRC-M2-TP96-{len(source_ids)+1:03d}"
        base_note = f"TP96受控投影；原来源键 {spec['key']}；访问日沿锁定P/C记录为{spec['accessed_at']}；首个关联输入 {input_id}。未将登记提升为超出C/A所见的版本、机构认证、同行评审或源流结论。"
        row = {
            "source_id": sid, "tier": defaults["tier"], "language": defaults.get("language", "zh"),
            "source_kind": defaults["source_kind"], "authority_level": defaults["authority_level"],
            "title": spec.get("title", spec["key"]), "publisher_or_owner": spec.get("publisher_or_owner", defaults["publisher_or_owner"]),
            "locator": root_url, "accessed_at": spec["accessed_at"],
            "allowed_use": clean(spec.get("qualification", "") + " " + spec.get("fact", "")), "notes": base_note,
        }
        source_ids[bundle_key] = sid
        source_rows_by_bundle[bundle_key] = row
        source_audit.append({"source_id": sid, "input_id": input_id, "source_key": spec["key"], "source_url": url, "registry_locator": root_url, "accessed_at": spec["accessed_at"], "source_row": spec.get("source_row", ""), "selection_fallback": spec.get("fallback", "false")})
        return sid

    def make_tp_claim(row: dict, spec: dict[str, str], source_id: str, scope_line: str, a_line: str) -> dict[str, str]:
        url = spec["url"]
        locator = spec.get("exact_claim_locator", url + (" | " + spec.get("title", "") if spec.get("title") else ""))
        return {
            "claim_type": spec.get("claim_type", "established-sense"),
            "lineage": spec.get("lineage", source_defaults(url)["lineage"]),
            "claim_text": clean(f"TP输入{row['id']}仅承接{spec['key']}在锁定C/A确认的有限中文外部背景；适用句面与声音、条件、身份界限仍由原TP及本组锁定C/A承担。"),
            "source_id": source_id, "locator": locator,
            "evidence_excerpt_or_fact": clean(spec.get("fact", "")), "accessed_at": spec["accessed_at"],
            "notes": clean(f"输入{row['id']}；来源键{spec['key']}；C审行：{scope_line}；A限句：{a_line}；不推广至同名对象或未采分义。"),
        }

    # `source_specs` by map category are generated from the exact locked rows;
    # accepted claims are never copied from an unrelated target or interface.
    for n, row in enumerate(records, start=1):
        input_id = row["id"]
        chain_name = chain_for(row)
        chain = chain_refs(chain_name)
        reviewed_scopes = find_c_scopes(row, chain_name)
        scope, scope_line = reviewed_scopes[0]
        scope_rationale = " ".join(clean(text) for _, text in reviewed_scopes)
        a_line = a_excerpt(row, chain_name)
        p_line = p_input_line(row, chain_name)
        src_specs = selected_sources(row, p_line)
        own_claim_ids = []
        own_external_claims = []
        own_source_ids = []
        target_claims = []
        target_specs = []
        target_tp_only_specs = []
        target_tp_only_claims = []

        def append_target_claim(item_id: str, spec: dict[str, str]) -> None:
            nonlocal identity
            sid = register_source(spec, input_id)
            cid = f"ZHOR-{identity:06d}"
            identity += 1
            local_fact = spec.get("fact", "")
            if input_id == "TP-196" and item_id == "NOM-000890":
                local_fact = "辞书所录王维‘大漠孤烟直’书证支持题名层互文；不把荒漠场景叙述移为当前意义，也不并入候选术图owner。"
            elif input_id == "TP-196" and item_id == "NOM-002027":
                local_fact = "固定诗文与王维四字截句意象支持候选术／图名层；保owner、sense、锚差别，绿轴仍是人物推想。"
            elif input_id == "TP-223":
                local_fact = "《庄子·大宗师》泉涸鱼陆段并置救济与相忘，供干鱼画有限张力；对象李倩梅，不沿旧误名，不补画史或作者直借。"
            elif input_id == "TP-271":
                local_fact = "识典所录禅林三段山水语汇可与小说三层骗术比较；当前应用仍在梦境，不称梦后、实修或普遍心理理论。"
            elif input_id == "TP-274":
                local_fact = "教育部现页记录浮生若梦人生短暂如梦义及《初刻拍案惊奇》卷二八；不沿旧庄子／李白书证标签。"
            elif input_id == "TP-275":
                local_fact = "教育部辞书所载恶业所招地狱火为文化背景；小说的主动执念火及风险独由小说承担。"
            elif input_id == "TP-282" and spec["key"] == "LM-S3":
                local_fact = "经文完整说法层中的猴群误认井中月影、捞取及坠水提供比较背景；不声称作者有意翻转，月球未真落井。"
            elif input_id == "TP-282" and spec["key"] == "LM-S5":
                local_fact = "教育部辞书支持水／海中捞月的徒劳义；不据此命名小说术法或替代经文故事层次。"
            elif input_id in {"TP-305", "TP-409"}:
                local_fact = spec["fact"]
            elif input_id == "TP-422" and spec["key"] == "R25":
                local_fact = "只支持‘无量劫’不可计量劫时；不认证‘无量劫经’为《法华经》名，保吼辞声源及传闻条件。"
            elif input_id == "TP-422" and spec["key"] == "R03":
                local_fact = "只支持轮回／生死转生构件；不认证‘无量劫经’为佛典标题，保当地疑问声源与传闻条件。"
            claim = {
                "claim_id": cid, "item_id": item_id, "claim_type": spec.get("claim_type", "established-sense"),
                "lineage": spec.get("lineage", source_defaults(spec["url"])["lineage"]),
                "claim_text": clean(f"仅采用TP96锁链确认的本项有界中文背景：{local_fact}"),
                "source_id": sid, "locator": spec.get("exact_claim_locator", spec["url"] + " | " + spec.get("title", "")),
                "evidence_excerpt_or_fact": clean(local_fact), "accessed_at": spec["accessed_at"],
                "evidence_receipt_id": "", "status": "supported",
                "notes": clean(f"TP输入{input_id}；锁定来源键{spec['key']}；不批准完整旧条目或同名对象."),
            }
            if input_id == "TP-223":
                claim["notes"] += " LR-C11同页后出C/A只复核NOM-003060适用性，与R01不重复立独立源claim。"
            if input_id == "TP-422":
                claim["notes"] += " 保吼辞的疑问／传闻声源；不宣告经名身份或确定佛典出处。"
            current_claims.append(claim)
            own_claim_ids.append(cid)
            target_claims.append(claim)
            target_specs.append(spec)
            own_source_ids.append(sid)

        if row.get("target_item_ids"):
            # The target set is owned by the attachment map and the exact A/C
            # chain. Use qualified per-item claims; never collapse owners.
            for item_id in row["target_item_ids"]:
                if input_id == "TP-196":
                    chosen = [s for s in src_specs if s["key"] == "F12"]
                    item_specs = [next((s for s in chosen if (item_id == "NOM-000890") == ("dict.revised.moe" in s["url"])), chosen[0])]
                elif input_id == "TP-223":
                    item_specs = [next((s for s in src_specs if s["key"] == "R01"), src_specs[0])]
                elif input_id == "TP-271":
                    item_specs = [next((s for s in src_specs if s["key"] == "LM-S1"), src_specs[0])]
                elif input_id == "TP-274":
                    item_specs = [next((s for s in src_specs if s["key"] == "R12"), src_specs[0])]
                    target_tp_only_specs = [s for s in src_specs if s["key"] == "L2-C"]
                elif input_id == "TP-275":
                    item_specs = [next((s for s in src_specs if s["key"] == "BB-E1"), src_specs[0])]
                elif input_id == "TP-282":
                    item_specs = [s for key in ("LM-S3", "LM-S5") for s in src_specs if s["key"] == key]
                elif input_id == "TP-305":
                    item_specs = [s for key in ("FC-S1", "FC-S2") for s in src_specs if s["key"] == key]
                elif input_id == "TP-409":
                    item_specs = [s for key in ("FC-S12", "FC-S13") for s in src_specs if s["key"] == key]
                elif input_id == "TP-422":
                    item_specs = [s for key in ("R25", "R03") for s in src_specs if s["key"] == key]
                else:
                    item_specs = [src_specs[0]]
                if not item_specs:
                    raise ValueError(f"no selected qualified sources for current owner {input_id}/{item_id}")
                if input_id == "TP-196" and item_id == "NOM-002027":
                    selected = next((s for s in src_specs if "wikisource.org" in s["url"]), None)
                    if selected is None:
                        raise ValueError(f"TP-196 lacks the fixed poem page in selected F12 evidence: {[(s.get('title'), s.get('url')) for s in src_specs]}")
                    item_specs = [selected]
                for spec in item_specs:
                    append_target_claim(item_id, spec)
            mode = "reuse"
            external_claims = []
        else:
            mode = "reuse" if src_specs else "no-additional-external"
            for spec in src_specs:
                sid = register_source(spec, input_id)
                own_source_ids.append(sid)
                own_external_claims.append(make_tp_claim(row, spec, sid, scope_rationale, a_line))
            external_claims = own_external_claims

        # Exact current D758 text anchors for the input and each mapped active owner.
        anchor_ids = [tp_census[input_id]["anchor"]]
        for item_id in row.get("target_item_ids", []):
            anchor_ids.append(item_by_id[item_id]["context_anchor"])
        anchor_locks = []
        for anchor in dict.fromkeys(anchor_ids):
            anchor_locks.append({"anchor": anchor, "sha256": pipe.sha256_text(context_anchors[anchor])})

        source_key_limits = [mapping["source_definitions"].get(key, {}).get("limit", "") for key in row.get("source_keys", [])]
        exclusions = []
        if row.get("interfaces"):
            exclusions.append("共享筛选接口只作路由，不登记为独立正向来源结论。")
        if input_id == "TP-162":
            exclusions.append("B04原运数义与W03新核双义分列；不造第三义、不用人物推想改写。")
        if input_id == "TP-223":
            exclusions.append("R01／LR-C11只支持相濡相忘有限背景；不扩成画史或作者直借。")
        if input_id == "TP-271":
            exclusions.append("S2与LR-S28/S29为后世转录／重复接口，不作为独立源；保梦中应用。")
        if input_id == "TP-275":
            exclusions.append("E2只助分义，不登记为业火火象或完整因果机制证据。")
        if input_id == "TP-282":
            exclusions.append("S4为同故事辞书节引，不作独立古典源。")
        if input_id == "TP-327":
            exclusions.append("G16仅作缘／空辨界；R02因果与缘过程分开，不认证手印、师承或王林讲授。")
        if input_id == "TP-381":
            exclusions.append("S11数珠sù只保分义限制，不反向赋给变数；S16支持通常shù。")
        if input_id in {"TP-067", "TP-178"}:
            six_adjudication = next((line.strip() for line in six_a_text.splitlines() if line.startswith(f"| {input_id} |")), "")
            if not six_adjudication:
                raise ValueError(f"six-interface A has no exact adjudication row for {input_id}")
            exclusions.append("后出六接口A/C的本地差分：" + six_adjudication)
        if target_tp_only_specs:
            for spec in target_tp_only_specs:
                sid = register_source(spec, input_id)
                claim = make_tp_claim(row, spec, sid, scope_rationale, a_line)
                claim["claim_text"] = clean("TP-274的李白序文连续句组仅作独立文学回声，四处人物声源不合并；不采用《唐文粹》异题断言。")
                claim["evidence_excerpt_or_fact"] = clean(spec["fact"])
                claim["notes"] += " 此为同一TP输入中的TP-only文学背景，不生成NOM或人物来源合并；因标准fragment单输入成员限制，暂记旁证审查包而未投影为fragment external_claims。"
                target_tp_only_claims.append(claim)
                own_source_ids.append(sid)
            exclusions.append("G10李白完整句组已独立采用并列作八字段TP-only审查包；现行fragment一个输入只能对应一个继承成员，且NOM成员不能带TP-only external_claims，故本项不混挂于NOM-001154。详见input-audit中的unprojected_tp_only_claims。")
        rationale = clean(f"按附件图将{input_id}单独处置；原映射状态={row['disposition']}。C：{scope_rationale} A：{a_line} " + " ".join(exclusions))
        group = {
            "group_id": f"M2-SCREEN-TP96-{n:04d}", "input_ids": [input_id], "mode": mode,
            "item_ids": row.get("target_item_ids", []), "required_claim_ids": own_claim_ids,
            "rationale": rationale,
            "in_book_interpretation": clean(p_line + " " + row.get("non_nomenclature_guidance", "")),
            "limits": clean("；".join([str(x) for x in source_key_limits if x] + exclusions + [str(row.get("a_delta") or "")])),
            "evidence": evidence_for(row, chain_name), "local_anchors": anchor_locks,
            "destination": None, "later_translation_guidance": row.get("non_nomenclature_guidance", ""),
            "identity_change": False,
        }

        # TP-only positive claims use the true old chain and a current standard
        # projection. NOM owners stay attached by real ZHOR claims; no invented
        # one-to-many inherited member is emitted for TP-196.
        if external_claims:
            roles = chain_refs(chain_name)
            chain_doc = {}
            for role, (task, path, digest) in roles.items():
                artifact = {"path": path.resolve().relative_to(ROOT.resolve()).as_posix(), "sha256": digest}
                chain_doc[role] = {"task_id": task, "artifact": artifact}
            chain_doc["counter_review"]["locks_producer_sha256"] = chain_doc["producer"]["artifact"]["sha256"]
            chain_doc["adjudication"].update({
                "locks_counter_review_sha256": chain_doc["counter_review"]["artifact"]["sha256"],
                "disposition": "adopted-with-limits", "disposition_excerpt": a_line,
            })
            attachments = []
            if chain_name == "new_three" and input_id == "TP-075":
                # C1's locked review identifies P1 by its exact hash; retain it
                # only because the adopted F11 phrase remains attached here.
                p1_ref = {"path": p1.relative_to(ROOT).as_posix(), "sha256": sha(p1)}
                parent_ref = chain_doc["producer"]["artifact"]
                if p1_ref["sha256"] in lock_doc["screen_c1"].read_text(encoding="utf-8"):
                    attachments.append({"artifact": p1_ref, "locked_by": parent_ref})
            if attachments:
                chain_doc["attachments"] = attachments
                group["evidence"].extend(x["artifact"] for x in attachments)
            member = {
                "item_id": "", "claim_ids": [], "source_ids": sorted({claim["source_id"] for claim in external_claims}),
                "name_analysis_ids": [], "local_anchors": [anchor_locks[0]],
                "adjudication_excerpt": a_line, "projection_sha256": "0" * 64,
                "input_ids": [input_id], "external_claims": external_claims, "reviewed_scope": scope,
            }
            projection = pipe._m2_external_inherited_member_projection(group, member, tables={"chinese-origins": current_claims, "name-analysis": []}, source_metadata={row["source_id"]: row for row in source_rows_by_bundle.values()})
            member["projection_sha256"] = pipe.canonical_payload_sha256(projection)
            group["inherited_chain"] = {"schema_version": 2, **chain_doc, "members": [member]}
            projection_audit = [{"item_id": "", "sha256": member["projection_sha256"], "projection": projection}]
        else:
            projection_audit = []
            # Record standard projections for each actual target separately.
            # This keeps TP-196's two existing owners distinct; the current
            # inherited-chain contract cannot map one input to two members.
            for item_id in row.get("target_item_ids", []):
                cids = [claim["claim_id"] for claim in target_claims if claim["item_id"] == item_id]
                specs = [claim for claim in target_claims if claim["item_id"] == item_id]
                sidset = sorted({claim["source_id"] for claim in specs})
                member = {
                    "item_id": item_id, "claim_ids": cids, "source_ids": sidset, "name_analysis_ids": [],
                    "local_anchors": anchor_locks, "adjudication_excerpt": a_line,
                    "projection_sha256": "0" * 64, "input_ids": [input_id], "external_claims": [], "reviewed_scope": scope,
                }
                tables_now = {"chinese-origins": current_claims, "name-analysis": []}
                metadata_now = {x["source_id"]: x for x in source_rows_by_bundle.values()}
                projection = pipe._m2_external_inherited_member_projection(group, member, tables=tables_now, source_metadata=metadata_now)
                projection_audit.append({"item_id": item_id, "sha256": pipe.canonical_payload_sha256(projection), "projection": projection})
        groups.append(group)
        audit_rows.append({
            "input_id": input_id, "group_id": group["group_id"], "mapped_disposition": row["disposition"],
            "selected_source_keys": sorted({spec["key"] for spec in src_specs}), "not_adopted_keys": sorted(set(row.get("source_keys", [])) - {spec["key"] for spec in src_specs}),
            "original_chain": {role: {"task_id": task, "path": path.relative_to(ROOT).as_posix(), "sha256": digest} for role, (task, path, digest) in chain.items()},
            "counter_review_scope": {**scope, "text": scope_line},
            "counter_review_scopes": [{**ref, "text": text} for ref, text in reviewed_scopes],
            "adjudication_excerpt": a_line,
            "input_record_sha256": tp_census[input_id]["record_sha256"], "input_anchor": tp_census[input_id]["anchor"],
            "input_anchor_sha256": next(x["sha256"] for x in anchor_locks if x["anchor"] == tp_census[input_id]["anchor"]),
            "item_targets": [{"item_id": item_id, "anchor": item_by_id[item_id]["context_anchor"], "anchor_sha256": next(x["sha256"] for x in anchor_locks if x["anchor"] == item_by_id[item_id]["context_anchor"])} for item_id in row.get("target_item_ids", [])],
            "external_claim_count": len(external_claims), "claim_ids": own_claim_ids, "standard_projection": projection_audit,
            "bounded_exclusions": exclusions, "unprojected_tp_only_claims": target_tp_only_claims,
            "projection_limit": "TP-274的G10李白句组为A已采用的独立TP-only背景；标准fragment不能在保有同一输入NOM成员时另投影第二空item成员。八字段claim及source row已保存在审计附件，待下游兼容表示，不是撤挂或拒绝接受。" if target_tp_only_claims else "",
        })

    PAYLOAD.mkdir(exist_ok=True)
    fragment = {
        "schema_version": 2,
        "source_critical_sha256": sha(ROOT / "build/zh-critical.txt"),
        "input_locks": list(pipe.M2_EXTERNAL_INPUT_LOCKS),
        "tp_source_migration": {
            "from_critical_sha256": pipe.M2_EXTERNAL_TP_CRITICAL,
            "to_critical_sha256": sha(ROOT / "build/zh-critical.txt"),
            "rationale": "沿已锁M1/C/A的AF047→当前D758迁移；只更新当前局部锚，不重开TP准备或筛选结论。",
            "evidence": [ref(lock_doc[key]) for key in ("screen_c1", "screen_c2", "screen_a")],
        },
        "prior_snapshot": None,
        "dispositions": groups,
        "notes": "TP96局部受控片段；每个TP输入恰一组。仅承接锁定P/C/A及明确差分；NOM claims为有界现有关系。不是全池PROJECT、receipt或M2接受。",
    }
    fragment_path = PAYLOAD / "input-dispositions.fragment.json"
    fragment_path.write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    origins_path = PAYLOAD / "chinese-origins.tsv"
    write_tsv(origins_path, ORIGIN_HEADER, current_claims)
    sources_path = PAYLOAD / "sources.tsv"
    write_tsv(sources_path, SOURCE_HEADER, list(source_rows_by_bundle.values()))
    (PAYLOAD / "input-audit.json").write_text(json.dumps({"task_id": TASK_ID, "map_sha256": EXPECTED["map"], "records": audit_rows}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (PAYLOAD / "source-audit.json").write_text(json.dumps(source_audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # Local standard validation narrows only the census and owner set. The
    # literary payload, source selections, and admission rules are unchanged.
    original_census = pipe.m2_external_input_census
    local_ids = {x["id"] for x in records}
    pipe.m2_external_input_census = lambda owners: {key: value for key, value in original_census(owners).items() if key in local_ids}
    current_tables = {"items": item_rows, "forms": form_rows, "chinese-origins": current_claims, "name-analysis": []}
    local_anchors = {anchor: context_anchors[anchor] for anchor in {x["anchor"] for g in groups for x in g["local_anchors"]}}
    manifest = {
        "schema_version": 2, "acceptance_profile": pipe.M2_EXTERNAL_PROFILE,
        "screening_evidence": {"path": fragment_path.relative_to(ROOT).as_posix(), "sha256": sha(fragment_path)},
        "source_critical_sha256": sha(ROOT / "build/zh-critical.txt"),
    }
    report = pipe.validate_m2_external_screening(manifest, manifest["source_critical_sha256"], item_owners=target_owners, tables=current_tables, context_anchors=local_anchors, research_sources_path=sources_path, receipts=None)
    local_result = {key: (sorted(value) if isinstance(value, set) else value) for key, value in report.items()}
    local_result["scope_note"] = "局部96 TP census + 9实际target owners；不是全池complete或M2接受。"
    (PAYLOAD / "local-validation.json").write_text(json.dumps(local_result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (PAYLOAD / "local-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (PAYLOAD / "provenance.json").write_text(json.dumps({"task_id": TASK_ID, "map_sha256": EXPECTED["map"], "items_sha256": EXPECTED["items"], "forms_sha256": EXPECTED["forms"], "pipeline_sha256": EXPECTED["pipeline"], "input_count": len(records), "target_item_count": len(target_ids), "groups": len(groups), "source_rows": len(source_rows_by_bundle), "nom_claims": len(current_claims), "local_validation_valid": report["valid"], "local_validation_complete": report["complete"], "global_pool_complete": False}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    print(json.dumps({"task_id": TASK_ID, "inputs": len(records), "groups": len(groups), "tp_only_positive_groups": sum(bool(g.get("inherited_chain")) for g in groups), "nom_claims": len(current_claims), "sources": len(source_rows_by_bundle), "local_valid": report["valid"], "local_complete": report["complete"], "errors": report["errors"][:25]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
