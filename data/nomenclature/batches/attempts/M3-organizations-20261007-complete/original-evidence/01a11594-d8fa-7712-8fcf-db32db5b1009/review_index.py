"""Mechanical review index/QA only; no naming choices or formal table projection."""
import csv, json, hashlib, re
from pathlib import Path
from collections import Counter

J = Path(__file__).resolve().parent
P = Path('./build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01')
C = '01a11594-d8fa-7712-8fcf-db32db5b1009'
def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

# These memberships and exception opinions were authored by C after full reading.
# Code only expands the explicit lists and copies the already-locked P name field.
groups = {
'G01': '24 71 83 89 155 165 166 246 254 314 324 325 330 364 366 387 396 423 548 688 811 863 931 933 945 946 961 964 977 978 980 989 1028 1029 1030 1031 1038 1043 1066 1097 1250 1265 1281 1292 1304 1318 1341 1392 1480 1487 1517 1537 1543 1547 1689 1897 1916 1918 2238 2604 2615 2688 2727 2812 2843 2926 2969 3154 3321',
'G02': '84 162 213 310 395 962 1027 1037 1099 1270 1387 1391 1393 1397 1409 1423 1519 1559 1728 2626 2634 2693 2956 2967 3115 3149',
'G03': '128 200 313 662 803 872 1214 1424 1425 1814 1922 2230 2420 2870 3148',
'G04': '639 648 654 707 710 722 724 742 788 1221 1596 1819 1936 1973 2015 2261 2264 2282 2284 2355 2356 2357 2358 2359 2360 2361 2362 2363 2364 2371 2654',
'G05': '810 833 873 1003 1005 1011 1013 1014 1022 1089 1113 1123 1127 1133 1146 1147 1177 1182 1197 1211 1213 1257 1259 1312 1434 2209 2841 3017 3029 3037 3162 3163 3208',
'G06': '680 918 1225 1284 1287 1288 1446 1463 3008',
'G07': '665 869 896 898 899 2412',
'G08': '98 241 378 613 823 831 847 880 1126 2142 2401 2596 3100 3251 1815',
'G09': '189 446 878 1550',
}
group_for = {}
groups['G01'] += ' 1233'
groups['G02'] += ' 960 1917'
for group, text in groups.items():
    for number in text.split():
        item = f'NOM-{int(number):06d}'
        assert item not in group_for, item
        group_for[item] = group

exceptions = {
1011: ('R1', '主选Moon-Devouring与备选Moon-Eater错把月当受事；仅共享词根及依赖构式由P返修，族属/声源/ID限制保留。'),
3029: ('R1', '与1011同根返修；不私并正式ID，930上层关系另见R2。'),
833: ('R2', 'Immortal Clan/Primordial Immortal Clan主形保；930自报关系句复数among须修为单一上层支系；后段范围仍未决。'),
1147: ('R3', 'River Clan主名保；FORM-000112已存在，撤1313河族未登记/表外假前提，限既有链。'),
1918: ('R4', 'Rendaoxian School主名保；FORM-000219已登记同段倒置，确认同一对象的英语表层，不再称FORM unresolved。'),
1304: ('', '按当前P覆盖保梦障/遗址及1935前后披露；不认证梦内门籍为活人。'),
1318: ('', '保龙名象而保功法非龙的否定；山门毁灭不等全宗消灭，兼职不等并宗。'),
1341: ('', 'Daomo School主名保；1906P28可局部the head，1911P53宗主/老祖冲突仍留。'),
1434: ('', 'Mourning Clan和1984拆词在完整解释中可保；1982P26族属英语提案限当句，不改祖字。'),
1225: ('', 'Daogu lineage保；2025古道一脉局部解释有相邻道古支持，不改变古道个人名。'),
1446: ('', 'imperial family只皇室；2021三脉皇族采用局部整体解释建议，保源表层张力，不吞另两脉。'),
722: ('', 'Xu clan of Donglin保；与2371同英语不签身份合并。'),
2371: ('', 'Xu clan of Donglin保；与722同英语不签身份合并。'),
1030: ('', 'Boundless School保；后期同形无极不能自动接本项，需保持场域/接口限制。'),
2870: ('', '19新选之一；Poison King关系与FORM魔宫正确；313/2870仍保正式双ID。'),
3017: ('', '19新选之一；tribe组织和settlement驻处分别表达，不视为联盟改名。'),
2412: ('', '19新选之一；Vermilion Bird lineage独立于896机构，早期归属说保人物声源。'),
2596: ('', '二十亿/余十五亿数和牺牲顺序已回源；followers不预设献祭自愿，不与神宗门籍合并。'),
878: ('', '部落/后宗阶段及546/547限制可保，早期612宗字局部提案不作任意全时期替换。'),
810: ('', 'Talisman-Script Clan长形/Talisman Clan短形可保；上下层疑问、遗址层数及圣祖证词保限。'),
189: ('', '三支Soul Refining/Soul Drawing/Spirit Locking动作与371活死说明可保，不并878。'),
446: ('', '七色Branch内属及辈分/排序可保；Tianyun裸名的个人/星/运势不能自动入组织。'),
1936: ('', 'clan/home/residence与血亲/供奉/控魂分别表达，灭门概括保幸存与限定范围。'),
896: ('', '圣宗、祖族、个人朱雀及神鸟不合；唯一继承候选须保前后无人再醒条件。'),
918: ('', '古体三族不是三王姓；近百用nearly a hundred正确，旧中文百余概括不作英语返修。'),
1487: ('', 'Sun and Moon School保；圣女仅视若，修为仅传闻；采用仙罡现场不回旧摘要地望。'),
1480: ('', 'Furnace Gold School保；炉金总局部字差不造新宗，转世场景不统称虚幻梦。'),
1423: ('', 'Order of the Way只1961当代所命特定组织；不追填早期泛称道门。'),
1424: ('', 'Arrow Pavilion为李府阁所，非另一武术门派；pavilion外证不决定建筑层数。'),
1425: ('', 'Hall of the Immortal Way为殿堂/广场方位关系，不作仙道教派。'),
1393: ('', 'Heaven Order与931分；十九branches及附属宗派不混总数，普通天门不吞。'),
3115: ('', '道主形和宗异形可分保；宣传/副宗主任命是喜剧声源，不保证永生或长期门籍。'),
128: ('', 'Edgeless Valley专名可保，所在地非谷的否定须保，不补blade/和平主义。'),
831: ('', 'Assembly of Elder Venerables保席位/野心/表层字差，非已任或全尊者；不代接境界包。'),
847: ('', 'the Chendao Three限三人组合，不造尘道教派。'),
98: ('', '机构与星域/阵营转喻分用，不吸全区域成员；昆虚旧地名不等863改名。'),
378: ('', 'Alliance of Five Schools主名保；原四/五叙述张力不机械校数字。'),
710: ('', 'Zhan clan与受限罗天战族可同根，不把一般善战者或全部罗天势力并入。'),
423: ('', 'Daluo Sword School/局部Daluo School按248/213受限形式保，不造Great Canopy外证。'),
962: ('', 'Mocongdao保稳定主根与魔从竞争表层，不裁丛/从讹误方向。'),
1005: ('', 'Flamebird短形仅族称/成员/属地链，不并朱雀与一般火鸟。'),
1066: ('', 'Seasoul School保海魂宗/派局部关系，排跨词海魂飞魄散。'),
1973: ('', 'Qian clan经姓义qián核读音，非Gan亦非乾坤哲学整词。'),
1409: ('', 'Cloud Order保；little仅蔑称，I am not of...的否定不吞。'),
1292: ('', 'Daoyi School保；almost死宗、屠宗威胁和未发生毁灭均有条件。'),
1547: ('', 'Tiangang School保此独立项，与2843不能因同英文合ID。'),
2843: ('', 'Tiangang School保此独立项，与1547不能因同英文合ID。'),
313: ('', 'Poison Demon Palace保原形；2870局部同指提案不使双ID无条件合并。'),
1550: ('', 'Pill-Refining Branch保洛河内部层级，非独立宗亦非泛炼丹动作。'),
}

choices = rows(P/'choices.tsv')
ids = {r['item_id'] for r in choices}
assert len(choices) == len(ids) == 211
assert ids == set(group_for), {'missing': sorted(ids-set(group_for)), 'extra': sorted(set(group_for)-ids)}
out = []
for r in choices:
    num = int(r['item_id'][4:])
    issue, note = exceptions.get(num, ('', '主选及已交共享/真实例外构式可保；具体语义、生态、声音、形态、语域与误联想判断见该共享组，沿P原有条件。'))
    out.append({
        'item_id': r['item_id'], 'zh_form': r['zh_form'],
        'reviewed_P_selection': r['explicit_selected_name_and_variants'],
        'P_literary_ref': r['literary_judgment_ref'],
        'C_group_ref': 'group-opinions.md#'+group_for[r['item_id']],
        'C_disposition': 'targeted-rework' if issue else 'retain-with-stated-conditions',
        'C_issue': issue, 'C_reason': note, 'counter_task_id': C,
    })
with (J/'item-opinions.tsv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(out)

forms = rows(P/'build/inputs/forms.tsv')
formal_mentions = re.findall(r'^\|(\d{6})\|', (J/'group-opinions.md').read_text(encoding='utf-8'), re.M)
assert {r['form_id'] for r in forms} == {'FORM-'+x for x in formal_mentions}
assert len(forms) == len(formal_mentions) == 15

um = rows(P/'use-map.tsv')
assert len(um) == len({r['anchor'] for r in um}) == 13678
reading_counts = Counter(r['chinese_reading_task_id'] for r in um)
index_counts = Counter(r['reading_index'][0] for r in um)
assert dict(index_counts) == {'I':10243, 'S':3304, 'T':131}
assert reading_counts['01a1146c-1b1a-7370-b96d-711e435754fe'] == 8152
assert reading_counts['01a1154b-0619-7b21-9068-17975ec2f440'] == 5526

contexts = []
for line in (J/'source-context.txt').read_text(encoding='utf-8').splitlines():
    if re.match(r'^SU-\d{6}-P\d{4} ', line):
        anchor, body = line.split(' ', 1)
        contexts.append((anchor,body))
wanted = {a for a,b in contexts}
expected = {}
all_anchors = set()
with (P/'build/inputs/paragraphs.jsonl').open(encoding='utf-8') as f:
    for raw in f:
        d = json.loads(raw); anchor = d['paragraph_id']; all_anchors.add(anchor)
        if anchor in wanted: expected[anchor] = d['zh_critical']
assert wanted <= all_anchors
assert all(expected[a] == b for a,b in contexts)
# use-map also admits real heading anchors; these are not prose paragraphs.
unfound = sorted({r['anchor'] for r in um} - all_anchors)
unexpected = [a for a in unfound if not a.endswith('#heading')]
assert not unexpected, unexpected
units = {}
with (P/'build/inputs/source-units.jsonl').open(encoding='utf-8') as f:
    for line in f:
        unit = json.loads(line); units[unit['source_unit_id']] = unit
assert all(a[:-8] in units and units[a[:-8]]['heading_critical'] for a in unfound)

verification = json.loads((J/'input-verification.json').read_text())
assert verification['all_match']
identity = json.loads((J/'stdout.jsonl').open(encoding='utf-8').readline())
assert identity['type'] == 'thread.started' and identity['thread_id'] == C
qa = {
    'counter_task_id':C, 'scope':'mechanical only, not literary acceptance',
    'locked_P_refs_match':len(verification['results']),
    '211_choices_equal_211_C_items':True,
    'group_counts':dict(Counter(group_for[r['item_id']] for r in choices)),
    'targeted_rework_items':[r['item_id'] for r in out if r['C_issue']],
    'rework_units':['R1','R2','R3','R4'], 'forms_count':len(forms),
    'P_use_map_unique_anchors':len(um), 'P_reading_attribution':dict(reading_counts),
    'P_reading_navigation_counts':dict(index_counts),
    'P_nonparagraph_heading_anchors_not_claimed_as_prose':unfound,
    'P_heading_anchors_exist_in_fixed_source_units':True,
    'P_candidate_token_rows':sum(len(rows(P/name)) for name in ('build/inherited/use-candidates.tsv','supplement-candidates.tsv','targeted-candidates.tsv')),
    'C_saved_continuous_excerpts_rows':len(contexts),
    'C_saved_unique_paragraphs':len(wanted),
    'C_saved_text_exactly_matches_fixed_critical':True,
    'C_queries':[x[4:] for x in (J/'source-context.txt').read_text(encoding='utf-8').splitlines() if x.startswith('### ')],
    'C_prose_units':sorted({x.rsplit('-P',1)[0] for x in wanted}),
    'not_verified':['literary quality by code','future formal projection or subject','M3 acceptance','all excluded mentions by new C source rereading'],
}
(J/'mechanical-qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(qa, ensure_ascii=False, indent=2))
