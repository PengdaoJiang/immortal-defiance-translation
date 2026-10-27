"""Correct the locked failed mechanical draft; write only this job or a fresh child.

No web research, literary re-signing, receipts, or repository mutations.  The
original code remains byte-identical in build_payload.base.py. Explicit source
selections below supersede its lexical selection heuristics, not the locked C/A.
"""
from __future__ import annotations

import argparse
import csv
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = Path('.')
OLD_REL = 'build/cli-construction/resume-m2-middle391-payload-20261004-e/job-01/build_payload.py'
OLD_SHA = 'AEE9F930ADB80C6A92741B74EB385CCD7787BCFD7DA3975560BD372468598FA8'
SELF_TASK = '01a104ae-df60-7dd1-8977-92286cf8dc4a'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()

def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')

def clean(value):
    return ' '.join(value.split())

def markdown_links(value):
    """Keep balanced parentheses inside the exact locked Markdown URL."""
    found = []
    for match in re.finditer(r'\[([^\]]+)\]\((https?://)', value):
        begin = match.start(2)
        level, end = 1, begin
        while end < len(value) and level:
            if value[end] == '(':
                level += 1
            elif value[end] == ')':
                level -= 1
            if level:
                end += 1
        assert level == 0, value
        found.append((match.group(1), value[begin:end]))
    return found

# These bounded paraphrases only separate what the already locked combined
# source row attributes to each locator; the entire original remains in notes.
SOURCE_FACT = {
    'cosmology:S07@0': '辞书太初义1—4中，元气之始、本源义可用，年号义只供消歧。1235／TP395保起始、本源背景；1663只到名称构件，不能认与后来太初本源同一机制。',
    'cosmology:S07@1': 'C直接读《列子·天瑞》固定版2269059“昔者圣人因阴阳以统天地”起段，太初为气之始，与太易、太始、太素分列。只供起始、本源背景，不用网页题署定成书年代，不认1663符文与后来太初本源同一机制。',
    'cosmology:S08@0': '太阴词条49901义2为月，义4为纯阴。这里只保竞争义消歧，不选定本书1663或492的确定所指；不以十二星辰证月义，也不以无月明文反证纯阴。',
    'cosmology:S08@1': '太阴之象49905仅加强月的传统用法，不选择本书太阴所指，不独立证明纯阴义。1663／492的月与纯阴竞争义仍保留。',
    'cosmology:S11@0': '教育部六欲条转引色欲、形貌欲、威仪姿态欲、言语音声欲、细滑欲、人相欲六项。古籍是辞书转引；该对治表与本书欲念集合分开。',
    'cosmology:S11@1': 'deerpark卷九“二、明九想对治者”后段细释肤色、容貌、动作、声音、柔软身体及特定所爱之人的爱著；人相不简化成抽象人性，细滑不泛作六根触感，后释杂欲不添为第七项。该对治表与本书欲念集合分开；站方版本标注不等于核过官方全卷同字。',
    'talisman-banner:S2b@0': '〈詛〉9620兼恶言／祈祸、起誓及誓言；本项只取咒害语义，不挂誓约义，不担保血脉侵魂仪式有效。',
    'talisman-banner:S2b@1': '〈詛咒〉139333释诅骂／求降祸；只供诅术的咒害语义，不担保血脉侵魂仪式有效。',
    'talisman-banner:S8@1': '〈魂魄〉86056按前S32已裁最低精神生命／魂体背景继承；旧claim访问2026-08-28，前C实际复读2026-10-04，本轮是查锁稿。不能据此证明小说拘魂、炼魂、分股、寄器及主副魂等级，不泛挂神识或元神义。',
    'talisman-banner:S8@2': '〈靈魂〉65603按前S32已裁最低精神生命与离体魂体背景继承；旧claim访问2026-08-28，前C实际复读2026-10-04，本轮是查锁稿。不能据此证明小说拘魂、炼魂、分股、寄器及主副魂等级，不泛挂神识或元神义。',
    'incense-oath:E4@0': '〈盟誓〉正文支持约盟发誓；只供一般承诺／集体盟誓语义，不证明本源、誓道、族印、誓符整式来自现实宗教。2717是蓝梦提出服果发誓条件，3012以连道非说明为声源；3042无血仪不加血礼。',
    'incense-oath:E4@1': '〈誓愿〉正文支持立誓决心及盟誓心愿；不证明本源、誓道、族印、誓符整式来自现实宗教。2717是蓝梦提出条件，3012以连道非说明为声源；3042无血仪不加血礼。',
    'incense-oath:E7@0': '〈狼烟〉可供烽烟示警／战乱转喻的词义背景；1160P0050直写浓烟如狼烟，只保烟柱形象，不加真实战争、通讯程序、狼粪材料或关隘信号剧情。',
    'incense-oath:E7@1': '〈烽火〉可供烽烟示警／战乱转喻的词义背景；1160只保如狼烟的烟柱形象，不加真实战争、通讯程序、狼粪材料或关隘信号剧情。',
    'yinyang-elements:F5@1': 'C从简体展示页进入固定版2084483，版本2021-10-27；实读素问卷十〈疟论三十五〉相关段，展示164行见“則陰虛而陽實，故先熱而渴”。这是未校书影的协作录文，只支持同形表述，不证明作者取用、现代诊断或小说境阶的医理机制。没有认证旧CTEXT OCR。',
    'yinyang-elements:F5@2': 'C实际读劝学网〈疟论〉正文，39行见“則陰虛而陽實，故先熱而渴”及寒热往复上下文；URL suwen36而正文题第35章。现代转录未校书影，与维基相合不证传本独立；只支持同形表述，不证明作者取用、现代诊断或小说境阶医理机制。',
}

SOURCE_TITLE = {
    'titles:S06@1': '中国文化研究院《中国名剎》www入口PDF，第27页藏经楼',
    'talisman-banner:S1@0': '道教文化中心〈符籙法術〉wiki正文（页尾标11621）',
    'talisman-banner:S5@0': '参考网转载王铭〈菩萨引路：唐宋时期丧葬仪式中的引魂幡〉相关正文',
    'talisman-banner:S5@1': '台大书目708359：赵雅辞〈佛道交涉背景下的引路菩萨图像研究——以幡为中心〉中文摘要',
    'yinyang-elements:F1@0': '教育部《重编国语辞典修订本》〈五行〉159597',
    'yinyang-elements:F1a@0': '维基文库《尚书·洪范》固定版10641192',
    'yinyang-elements:F2@0': '中华思想文化术语〈一阴一阳之谓道〉中文释文4683',
    'yinyang-elements:F3@1': '维基文库《淮南子·天文训》固定版7909148',
    'yinyang-elements:F4@0': '北京中医药大学转载翟双庆六气报文（2012-06-18）',
    'yinyang-elements:F5@1': '维基文库《素问》卷十〈疟论三十五〉固定版2084483',
    'yinyang-elements:F5@2': '劝学网《素问》〈疟论三十五〉电子转录',
    'buddhist-stages:S3@0': '教育部《重编国语辞典修订本》〈涅槃〉57644',
}

def nom(number):
    return f'NOM-{number:06d}'

# Each entry is a correction against the displayed original selector result.
# Unchanged entries were checked against every full member row of the locked C.
OVERRIDES = {}
def choose(ids, family, keys, reason):
    for i in ids:
        i = nom(i) if isinstance(i, int) else i
        OVERRIDES[i] = ([family+':'+k for k in keys.split()] if keys else [], reason)

choose([1560], 'middle', '', 'C/A整项撤冥字毒功的黄泉、炼狱泛挂。')
choose([1857], 'middle', 'W09', 'C明确用幽冥直接分义替代W02等异词泛证。')
choose([1698], 'titles', '', '本书限定；C明确不用S14旁借仙王品阶。')
choose([1603], 'cosmology', '', 'C/A明确四欲不挂佛典六欲表。')
choose([187,470,477,1723,1925,1926,1929,'TP-063'], 'talisman-banner', 'S4a S4b S4c S5 S8', '展开C采用的S4a—c；TP063按子对象分配，独立禁幡仅S4a。')
choose([1725], 'talisman-banner', 'S4b S4c S5 S8', '展开S4b/c；裸引魂术不补S4a旗形。')
choose([1714], 'talisman-banner', 'S6', '限保S6、不挂S6a；原正则误将撤S6a当撤S6。')
choose([1729], 'talisman-banner', '', '本输入保历史及当前字段，文化背景经878消费；不新挂活动1729。当前状态与旧退出指针须PROJECT具体核对。')
choose([503,963,1054,1055], 'buddhist-stages', '', '境阶/丹名仅留组级整词辨义提示，不给单涅/空字逐项挂宗教来源。')
choose([952], 'buddhist-stages', 'S1', 'C明确限用劫难构件，来源由R1/S1支持；原map未展开隐含键。')
choose([993], 'buddhist-stages', 'S1', '长时段对照采用S1；S8无量劫仅留辨义提示，不证量劫单位。')
choose([1165], 'buddhist-stages', 'S10-inherited', 'A/C采用原0046有限五衰背景；不把本轮失败S10登记为新访。')
choose([1245,1247,2151], 'buddhist-stages', 'S1 S2', 'C逐行限用灾劫/类型考验；按R1明确来源展开，不以无键漏掉采用。')
choose([1377], 'buddhist-stages', 'S2', 'C只限用类型考验背景；不以劫时换算十息。')
choose([1476], 'buddhist-stages', 'S8', 'A明确只采用维基固定转录；S9未核旧定位不生成claim或来源行。')
choose(['TP-251'], 'four-beasts', 'C01 C02 C03 C04 C06 C07 C08 C09 C10 C13', '展开C01—C04、C06—C07、C09—C10，分别保兽组、星象、极与易学。')
choose(['TP-310'], 'four-beasts', 'C01 C02 C03 C04 C06 C07', '展开四兽名范围。')
choose(['TP-353'], 'four-beasts', 'C01 C02 C03 C04 C07', '展开范围但只按三兽实际接收者分用。')
choose([1752,1757], 'four-beasts', 'C01 C02 C03', '展开C01—C03，保火联想和当地体质/白色限制。')

C_TASKS = {
    'talisman-banner': '01a1032f-f805-7313-8252-454dd4a18938',
    'incense-oath': '01a1032f-f805-76c3-bea1-c9d3e6e2d41d',
    'yinyang-elements': '01a10334-ef84-7023-8935-8e24446c84aa',
    'buddhist-stages': '01a1030c-1964-72d3-abdb-a9fe0229e87f',
    'four-beasts': '01a102e7-a110-7860-a204-5957482d4466',
}

# Metadata policies are exact source keys reviewed here, never title keywords or
# URL prefixes. "institutional-reference/scholarly" represents a bounded named
# scholarly reference in the existing vocabulary, not verified peer review.
POLICY = {}
def policy(keys, tier, kind, authority, publisher, limit, lineage='other-external-upstream'):
    for key in keys.split():
        POLICY[key] = dict(tier=tier, source_kind=kind, authority_level=authority,
                           publisher=publisher, qualification=limit, lineage=lineage)

policy('middle:W01 middle:W15', 'authoritative-reference', 'dictionary', 'institutional',
       '教育云／国家教育研究院（条内辞书署名照锁定C）', '机构辞书或教育词条；引古文仍为转引，不称亲校原典。')
policy('middle:W04', 'authoritative-reference', 'institutional-reference', 'institutional',
       '安徽中医药大学新安医学网', '2025-11-22思想史介绍；不是同审期刊证明，不采首次断代或医学效力。', 'medical')
policy('middle:W14', 'authoritative-reference', 'institutional-reference', 'institutional',
       '马祖日报', '地方报纸海产词形见证；只作同形排歧，非物种来源或同行评审研究。')
policy('middle:W21 middle:J07', 'authoritative-reference', 'institutional-reference', 'institutional',
       '中央纪委网站', '现代机构文章的熟语见证，不证古源；J07仅检索返回连续开首段，普通打开失败。', 'modern')
policy('middle-closure:E3', 'authoritative-reference', 'institutional-reference', 'institutional',
       '北纬网刊载，页面署来源雅安日报，陈梦儿／文', '2024-01-07采访报道；登记词汇投影为机构公开参考，不是制度原件或期刊研究。', 'modern')
policy('middle:W16 middle:W17 middle:W18 middle:W22 middle:W24 middle:W25 middle:W26 middle:W27 inherited:literary-two cosmology:S03 cosmology:S07@1 yinyang-elements:F1a yinyang-elements:F3 yinyang-elements:F5',
       'primary-source', 'classical-text', 'primary', '维基文库指定电子转录', '只采用锁定C实际所读段落或题名；未校书影，不称影印校勘本。', 'classical')
policy('middle:W23 middle:J02 middle:J05 middle:J06', 'primary-source', 'scripture-edition', 'primary',
       '锁定C所列道书电子转录平台', '宗教文本电子转录；J仅实际返回的连续中文节录，原页普通打开失败，非通读或校影印。', 'daoist-religious')
policy('middle:J01 middle:J03 middle:J04', 'primary-source', 'classical-text', 'primary',
       '中国哲学书电子化计划所列电子转录', '仅检索接口实际返回的具名连续原站中文节录，普通打开失败；非全页、全卷实读。', 'classical')
policy('titles:S06', 'authoritative-reference', 'institutional-reference', 'institutional',
       '中国文化研究院；文件署主编罗哲文、作者崔勇／易晴', '实际www入口PDF，第27页／零基26；未定出版版次，不宣称两入口字节相同。')
policy('titles:S17', 'authoritative-reference', 'dictionary', 'scholarly',
       '佛弟子文库转录《佛光大辞典》', '第三方辞书转录；不是佛光山官方或影印，p5621仅转录标示；尚未得度不写已出家。')
policy('cosmology:S11@1', 'primary-source', 'scripture-edition', 'primary',
       'deerpark第三方CBETA文本转录阅读页', '站方自标2026.R2及2025-01-30；未核官方全卷同字，不是官方阅读器实读。', 'chinese-buddhist')
policy('talisman-banner:S1', 'authoritative-reference', 'institutional-reference', 'institutional',
       '道教文化中心资料库', '实际wiki正文页尾标11621；固定参数页失败。专业二手参考，不是亲读所列道藏。', 'daoist-religious')
policy('talisman-banner:S3', 'authoritative-reference', 'institutional-reference', 'institutional',
       '文化部典藏网／國立臺灣歷史博物館', '藏品2010.031.0314编目及实物描述；1895—1945是藏品分期，不是钱剑起源。')
policy('talisman-banner:S5@0', 'authoritative-reference', 'institutional-reference', 'scholarly',
       '参考网转载王铭〈菩萨引路〉，《敦煌研究》2014年第1期', '已读转载正文相关段，非原刊或逐段全文审读；此登记不认证同行评审程序、壁画或引文原典。')
policy('talisman-banner:S5@1', 'authoritative-reference', 'institutional-reference', 'institutional',
       '台大佛学书目平台，赵雅辞论文记录708359', '只读中文摘要、目录、书目，不是论文全文；不拼接两论文的历史先后为一致源流。')
policy('incense-oath:E9', 'authoritative-reference', 'institutional-reference', 'institutional',
       '台大佛学书目平台；所收学位论文机构为国立台湾师范大学历史研究所', '2006硕士论文书目、中文摘要及目录；非期刊、非台师大论文库、未读全文，未核全论证。')
policy('yinyang-elements:F2', 'institutional-terminology', 'institutional-reference', 'institutional',
       '中华思想文化术语传播网，页脚署外语教学与研究出版社', '仅中文释文和所引古文；未用英语部分，非亲核旧CTEXT。', 'divination')
policy('yinyang-elements:F4', 'authoritative-reference', 'institutional-reference', 'institutional',
       '北京中医药大学转载翟双庆《中国中医药报》文章', '2012-06-18转载2012-06-15报文；现代六气解释，不冒古本引句、同行评审或医学指导。', 'medical')
policy('yinyang-elements:F5@2', 'primary-source', 'classical-text', 'primary',
       '劝学网中文医籍转录', 'URL suwen36但正文为疟论三十五；未校书影，与维基相合不证独立传本。', 'medical')
policy('buddhist-stages:S2', 'authoritative-reference', 'institutional-reference', 'institutional',
       '中国作家网刊载邓韵娜中文研究，页署《中国网络文学研究》', '只读第一节相关中文段；2026-06-03回顾性类型说明，未认证同行评审，不是本书取材证据。', 'modern')
policy('buddhist-stages:S4', 'authoritative-reference', 'institutional-reference', 'institutional',
       '上海外国语大学期刊平台，罗湉论文摘要与元数据页', '只读中文摘要、刊期及书目；未读PDF或郭沫若诗集。只保现代文学语境推断，不证焚身再生传播史。')
policy('buddhist-stages:S8', 'primary-source', 'scripture-edition', 'primary',
       '维基文库《妙法莲华经》化城喻品电子转录', '固定版oldid2407344，非CBETA官方、非影印校勘。S9精确页行本轮未核，不并版本。', 'chinese-buddhist')
policy('buddhist-stages:S10-inherited', 'primary-source', 'scripture-edition', 'primary',
       'CBETA《释氏六帖》电子本（原0046链有限继承）', '原ZHOR001027访问2026-08-10；本轮S10失败。仅继承临终衰相与小说考验之别，不复述五征兆、不继承错误词切。', 'chinese-buddhist')

# Exact non-MOE URL selection. Remaining entries must be verified MOE pages or
# explicitly covered by POLICY; no fallback to "institutional" exists.
URL_PICK = {
    'titles:S06': [1], 'talisman-banner:S1': [0], 'talisman-banner:S8': [1,2],
    'yinyang-elements:F3': [1], 'yinyang-elements:F5': [1,2],
    'buddhist-stages:S3': [0],
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', help='fresh child directory; default is this unfrozen job')
    args = ap.parse_args()
    out = (HERE / args.out).resolve() if args.out else HERE
    if not out.is_relative_to(HERE) or out == ROOT:
        raise ValueError('Output must stay inside this job')
    if args.out:
        if out.exists():
            raise ValueError('Reproduction requires a fresh child')
        out.mkdir()
    elif (HERE/'freeze.json').exists():
        raise ValueError('Frozen delivery: use --out with a fresh child')
    assert sha(ROOT/OLD_REL) == sha(HERE/'build_payload.base.py') == OLD_SHA
    first = json.loads((HERE/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
    assert first == {'type':'thread.started','thread_id':SELF_TASK}
    raw = (HERE/'build_payload.base.py').read_text(encoding='utf-8')
    changes = [
        ('本组未将撤挂或仅作辨义参照的来源登记为正向claim。',
         '仅登记本项C/A明确采用的构件背景或辨义参照；撤挂来源不生成claim，所引来源不证明小说机制或整词出处。'),
        ('p.sha256_file(ROOT / "build/zh-critical.txt")', 'digest_file(ROOT / "build/zh-critical.txt")'),
        ('owner_by_id = {row["item_id"]: row for row in current_items if row["research_status"] != "deprecated"}',
         'owner_by_id = {row["item_id"]: row for row in current_items}'),
        ('local_census = make_input_census(item_owners, tp_inputs)',
         'local_census = {key: full_census[key] for key in [*(f"item:{i}" for i in sorted(item_owners)), *sorted(tp_inputs)]}'),
        ('positive_specs = [source_spec(key, middle_sources, five_sources) for key in selected_keys]',
         'positive_specs = [spec for key in selected_keys for spec in expanded_source_specs(key, middle_sources, five_sources)]'),
        ('    # Keep payload groups schema-clean; local validation uses the exact standard function.',
         '    enrich_groups(groups, rows, middle_map, five_map, owner_by_id)\n    # Keep payload groups schema-clean; local validation uses the exact standard function.'),
        ('            if not report["valid"] or not report["complete"] or report["disposed_inputs"] != 391:',
         '            write_json(JOB / "standard-local-report.json", report)\n            if not report["valid"] or not report["complete"] or report["disposed_inputs"] != 391:'),
        ('                receipts = p.validate_task_receipts()',
         '                receipts = p.validate_task_receipts()\n                assert receipts["valid"], receipts.get("errors")'),
    ]
    source = raw
    for old, new in changes:
        assert source.count(old)==1, old
        source = source.replace(old,new)
    (out/'base-corrections.diff').write_text(''.join(difflib.unified_diff(raw.splitlines(True),source.splitlines(True),fromfile=OLD_REL,tofile='in-memory corrected base')),encoding='utf-8')
    ns = {'__file__':str(HERE/'build_payload.base.py'), '__name__':'m391_corrected_base'}
    exec(compile(source,str(HERE/'build_payload.base.py'),'exec'),ns)
    ns['JOB'], ns['PAYLOAD'] = out, out/'payload'
    # Main task merged the independently adjudicated G-only successor while
    # this review was running. Bind the actual pipeline, without editing it.
    g_a = ROOT/'data/governance/incidents/legacy-assets-G-consumer-20261004.adjudication.md'
    current_pipeline = '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
    assert current_pipeline in g_a.read_text(encoding='utf-8')
    assert sha(ROOT/'scripts/novel_pipeline.py') == current_pipeline
    ns['EXPECTED']['scripts/novel_pipeline.py'] = current_pipeline
    original_read = ns['read_json']
    def read_json(path):
        d=original_read(path)
        if path==ns['MAP_FIVE']:
            for family, task in C_TASKS.items():
                lock=d['locks'][family]
                ar=ns['ref'](lock['adjudication']['path'],lock['adjudication']['sha256'])
                txt=(ROOT/ar['path']).read_text(encoding='utf-8')
                assert task in txt and '01a0b8cd-4168-7bb2-a7fd-afa33b150d85' in txt
                lock['counter_review']['task_id']=task
                lock['adjudication']['task_id']='01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
        return d
    ns['read_json']=read_json
    producer=ns['PRODUCERS']['four-beasts-tp']
    ns['PRODUCERS']['four-beasts-tp']=(*producer[:2],'271B7619CCE401BAC9F8932AC717004FA8AB9E1D6DBB6FCFCBB29A579D99DE7F')
    m,f=read_json(ns['MAP_MIDDLE']),read_json(ns['MAP_FIVE'])
    rows=ns['input_ids_from_maps'](m,f)
    ms,fs=ns['source_contexts'](m,f)
    # Materialize an auditable decision for every actual input; no external scan.
    selections={}
    audits=[]
    for r in rows:
        i,form,crow,disp,candidates=ns['get_disposition_text'](r)
        old=ns['middle_source_keys'](r,ms) if r['kind']=='middle' else ns['family_source_keys'](r,fs)
        selected,reason=OVERRIDES.get(i,(old,'原选择与完整C逐行及A差分吻合；保限制，不将来源视为整词出处。'))
        selections[i]=selected
        audits.append(dict(input_id=i,batch=r['batch'],original_selection=old,corrected_selection=selected,reason=reason,counter_row=crow))
    ns['middle_source_keys']=lambda row,_:selections[row['input_id']]
    ns['family_source_keys']=lambda row,_:selections[row['id']]
    original_text=ns['get_disposition_text']
    def disposition_text(row):
        i,form,crow,disp,keys=original_text(row)
        if row.get('closure_overlay'):
            crow=row['closure_overlay']['c_segment']
            disp=row['closure_overlay']['final_disposition']
        return i,form,crow,disp,keys
    ns['get_disposition_text']=disposition_text
    source_audit={}
    original_spec=ns['source_spec']
    def expanded_source_specs(key, middle_sources, five_sources):
        if key=='buddhist-stages:S10-inherited':
            # Source date and locator are from the ORIGINAL receipt-linked row,
            # not null-coalesced from failed S10 or the later replacement draft.
            old_claim=next(x for x in ns['read_tsv']('data/nomenclature/chinese-origins.tsv') if x['claim_id']=='ZHOR-001027')
            assert old_claim['accessed_at']=='2026-08-10'
            s=dict(key=key,urls=['https://tripitaka.cbeta.org/B13n0079_003'],title='CBETA《释氏六帖》卷3，原0046有限继承',publisher='',accessed_at=old_claim['accessed_at'],fact='原0046链支持诸天临终衰相与小说序列考验之别；只承接这项有限背景。001165当地是一代朱雀说其时代称为破空五指，非佛典五指术。',source_row=fs['buddhist-stages:S10']['locator_qualification_and_adjudicated_bounds_verbatim'][1]['text'],review_path=fs['buddhist-stages:S10']['review_record_ref']['path'])
            records=[]
        else:
            s=original_spec(key,middle_sources,five_sources)
            if key in middle_sources:
                links=markdown_links(s['source_row'])
                if links:
                    s['urls']=[url for _,url in links]
            records=[]
            if key in five_sources:
                records=five_sources[key]['locator_qualification_and_adjudicated_bounds_verbatim']
                # Keep the ENTIRE qualification, not the first matching row.
                s['fact']='\n'.join(x['text'] for x in records)
                s['source_row']=s['fact']
            if key in {'inherited:title-R','inherited:title-T'}:
                s['accessed_at']='2026-10-04'
        indexes=URL_PICK.get(key,list(range(len(s['urls']))))
        result=[]
        for idx in indexes:
            url=s['urls'][idx]
            kidx=f'{key}@{idx}'
            rule=POLICY.get(kidx,POLICY.get(key))
            if rule is None:
                assert url.startswith('https://dict.revised.moe.edu.tw/dictView.jsp?'), (key,url)
                rule=dict(tier='authoritative-reference',source_kind='dictionary',authority_level='institutional',publisher='台湾教育部《重编国语辞典修订本》',qualification='只取C指定中文义项，古籍为辞书转引；第四版按实际ver=4，不泛改版次。',lineage='other-external-upstream')
            rule=rule.copy()
            if key=='yinyang-elements:F5' and idx==1:
                rule['lineage']='medical'
            fact=s['fact']
            if key=='talisman-banner:S5':
                fact=records[idx]['text']
            if key=='incense-oath:E5':
                fact=next(line for line in s['source_row'].splitlines() if url in line)
            if key=='middle:J01':
                fact='该定位连续叙事可见完整“一字并肩王”，仅证小说爵号词例；未重验旧547537段122待遇，不采用待遇论。'
            if key=='inherited:literary-two':
                assert '784819' in (ROOT/s['review_path']).read_text(encoding='utf-8')
                rule['qualification']+=' C所读固定版本号784819；登记沿其所列入口，不另造固定版URL。'
            fact=SOURCE_FACT.get(kidx,fact)
            # Single URL per row keeps dictionary, abstracts, and transcription
            # separate. Each claim further carries the full local member scope.
            spec={**s,'key':kidx,'parent_key':key,'urls':[url],'fact':clean(fact),
                  'publisher':rule['publisher'],'policy':rule}
            if len(s['urls'])>1:
                label=(five_sources[key]['urls'][idx]['label'] if key in five_sources else markdown_links(s['source_row'])[idx][0])
                spec['title']=label
            spec['title']=SOURCE_TITLE.get(kidx,spec['title'])
            source_audit[kidx]=spec
            result.append(spec)
        return result
    ns['expanded_source_specs']=expanded_source_specs
    # Never reuse a broad old registry by URL/prefix. These rows describe the
    # exact present use and actual access date under this batch's exclusive IDs.
    def make_source_and_claim(spec,*,source_ids,existing,new_sources,local,item_id,claim_id):
        pol=spec['policy']
        assert re.fullmatch(r'\d{4}-\d{2}-\d{2}',spec['accessed_at'])
        meta=dict(tier=pol['tier'],language='zh',source_kind=pol['source_kind'],authority_level=pol['authority_level'],title=spec['title'],publisher_or_owner=spec['publisher'],locator=spec['urls'][0],accessed_at=spec['accessed_at'],allowed_use=clean(pol['qualification']+' '+spec['fact']),notes=clean('锁定C来源键：'+spec['parent_key']+'；资格原行：'+spec['source_row']+'；登记词汇不提升实际实读范围、版本、同行评审或机构认证。'))
        bundle=json.dumps(meta,ensure_ascii=False,sort_keys=True)
        sid=source_ids.get(bundle)
        if sid is None:
            sid=f'SRC-M2-M391-{len(source_ids)+1:03d}'
            source_ids[bundle]=sid
            new_sources[sid]={'source_id':sid,**meta}
        local=clean(local)
        claim=dict(claim_type='established-sense',lineage=pol['lineage'],
                   claim_text=clean('仅按本项锁定C的适用范围采用该来源，不认证整词典源或小说机制。当地适用：'+local),
                   source_id=sid,locator=spec['urls'][0],evidence_excerpt_or_fact=clean(spec['fact']),accessed_at=spec['accessed_at'],
                   notes=clean('输入'+item_id+'；来源键'+spec['key']+'；'+pol['qualification']))
        if claim_id:
            claim={'claim_id':claim_id,'item_id':item_id,**claim,'evidence_receipt_id':'','status':'supported'}
        return sid,claim
    ns['make_source_and_claim']=make_source_and_claim
    # Keep source-dependent supplemental decisions and A text as readable scope,
    # rather than substituting "按C" for omitted conditions. No literary edits.
    def enrich_groups(groups, all_rows, middle_map, five_map, owners):
        for g,row in zip(groups,all_rows,strict=True):
            i=g['_input_id']
            batch=g['_batch']
            if row.get('closure_overlay'):
                batch='middle-three-local-gaps-closure-overlay'
            lock=(five_map['locks'][batch] if batch in five_map['locks'] else next(x for x in middle_map['locks'] if x['batch']==batch))
            atxt=(ROOT/lock['adjudication']['path']).read_text(encoding='utf-8')
            ctxt=(ROOT/lock['counter_review']['path']).read_text(encoding='utf-8')
            # Full A body is a frozen, explicit batch attachment; repeated here
            # to keep its operative differences inseparable from this member.
            g['limits']+='\n本组所锁A完整采用范围（其他ID段仅限定各自输入，不作本输入事实）：\n'+atxt
            if row.get('closure_overlay'):
                scope=ns['reviewed_scope'](row,batch,ns['ref'](lock['counter_review']['path'],lock['counter_review']['sha256']),ctxt)
                g['in_book_interpretation']=row['closure_overlay']['c_segment']
            else:
                # Verify all 391 rows, including withdrawals (base only checked
                # positive rows). Exact lines + normalized hashes are recorded.
                scope=ns['reviewed_scope'](row,batch,ns['ref'](lock['counter_review']['path'],lock['counter_review']['sha256']),ctxt)
            next(x for x in audits if x['input_id']==i)['reviewed_scope']=scope
            if i in {nom(1189),nom(1199),nom(1729)}:
                assert not g['required_claim_ids'] and 'inherited_chain' not in g
                g['identity_change']=True
                current={k:owners[i][k] for k in ('zh_form','kind','research_status','canonical_owner_id')}
                g['limits']+='\n当前候选字段仅原样消费，未由本文化链批准：'+json.dumps(current,ensure_ascii=False)+'。PROJECT需核适用身份链；本片段不归并、不退出、不恢复active、不清owner。'
                if i==nom(1729):
                    g['rationale']+='\n按A/C文化背景经NOM-000878消费。本组不为1729新建独立外源claim；现候选zh-reviewed与旧历史退出指针的差异交当前PROJECT限定处理。'
            chain=g.get('inherited_chain')
            if chain and i==nom(1165):
                info={(x['artifact']['path'],x['artifact']['sha256']):(ROOT/x['artifact']['path']).read_text(encoding='utf-8') for x in (chain['producer'],chain['counter_review'],chain['adjudication'])}
                refs=[('data/nomenclature/batches/M2-N1-0046.'+suffix+'.json',value) for suffix,value in [('producer','128B15307277240DC1582ADF0B0729BC4676AA73E9A9E9E27FFEEC84AA28C0FE'),('counter-review','B75664B0EA9C17C917F1F96B68D1B7B794039255E8B3488928D77246D679674D'),('adjudication','A6D4BC5293D9D393ED97496D3208BC980C0C1F643218B04FA11A6C5F05BAEFC9')]]
                # Modern C transcribes original P hash with a missing E9; its
                # correct old A/C locks still link to the actual P. Traverse
                # A -> C -> P, never repair the frozen modern C or fabricate it.
                ns['add_attachment_chain'](chain,g['evidence'],info,list(reversed(refs)))
    ns['enrich_groups']=enrich_groups
    result=ns['build']()
    dump(out/'selection-audit.json',audits)
    dump(out/'source-audit.json',source_audit)
    summary={k:v for k,v in result.items() if k not in {'groups','source_rows'}}
    # The base's length subtraction confounds implicit/range keys and actual
    # withdrawals. Do not report it as a count of rejected source references.
    summary.pop('candidate_key_references_filtered_or_not_adopted',None)
    summary['changed_input_selections']=sum(x['original_selection']!=x['corrected_selection'] for x in audits)
    dump(out/'summary.json',summary)
    # This is the local screening manifest; source-contract verification is
    # reported separately by verify_payload.py, not asserted as whole M2 QA.
    manifest={'schema_version':2,'acceptance_profile':ns['p'].M2_EXTERNAL_PROFILE,
              'screening_evidence':{'path':(ns['PAYLOAD']/'input-dispositions.fragment.json').relative_to(ROOT).as_posix(),'sha256':sha(ns['PAYLOAD']/'input-dispositions.fragment.json')},
              'source_critical_sha256':sha(ROOT/'build/zh-critical.txt')}
    dump(out/'local-manifest.json',manifest)
    dump(out/'provenance.json',dict(task_id=SELF_TASK,failed_task_id='01a10472-95da-7f70-8438-f8b0ee72542c',original_script=OLD_REL,original_sha256=OLD_SHA,base_copy_sha256=sha(HERE/'build_payload.base.py'),generator_sha256=sha(Path(__file__)),pipeline_sha256=sha(ROOT/'scripts/novel_pipeline.py'),failed_status_unchanged=True,literary_pca_reassigned=False))
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
