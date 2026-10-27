"""Read locked F198 P; emit review amendments for apply_patch, never write files.

python -B revise_payload.py list
python -B revise_payload.py emit <file> <chunk-index>
python -B revise_payload.py verify
All mutations are explicit C proposals. Old artifacts and the pipeline stay intact.
"""
from __future__ import annotations
import copy
import csv
import hashlib
import importlib.util
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/resume-m2-middle527-split-20261004-g/job-02'
GRAPH = ROOT / 'data/nomenclature/discovery/r1-20261004-four-cultural.mechanical-draft.json'
PIPELINE_HASH = '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
P_LOCKS = {
    'handoff.md': '61226D6EDB798532CB057D9FF5922BE5C0DF916FCA35A988073FF1CD505F0C06',
    'generate_payload.py': 'F9B65F77BED320001C44D7BF132792F08E51F33E3DC5FFB16B2FA8EFE4D7B5E0',
    'payload/chinese-origins.tsv': '4E3B3B9B486A3B04AC1D67F14FE11A9A04F6368F51E299F17AEC32AAF4467CB6',
    'payload/sources.tsv': 'EEFCF167AEC468D75DD433D435398509D95ED0D8281F45B65444B0B9467E0A2A',
    'payload/input-dispositions.fragment.json': '7D7D18D97AB4642D7C147943907540BF2C7E53D93B30FEE10B931AEE5BDE8CC7',
}
DROP_CLAIMS = {
    'ZHOR-016842': '忘心果：原C源R17行及A第31行明定不挂孟婆汤，保中文条件义。',
    'ZHOR-016848': '合欢丹：原C第28项明确撤R05正向背景，仍保R15。',
    'ZHOR-016797': '同一R07/SP-S05来源别键重复；保ZHOR-016796，不重复计证。',
    'ZHOR-016808': 'R10已改承SP-S22，保ZHOR-016809及实际正文资格。',
    'ZHOR-016834': 'S12是M的前批别键；非第二外部事实，保ZHOR-016833。',
    'ZHOR-016871': 'S12是M的前批别键；保ZHOR-016870。',
    'ZHOR-016873': 'S12是M的前批别键；保ZHOR-016872。',
}
DROP_SOURCES = {'SRC-M2-F198-0062', 'SRC-M2-F198-0072', 'SRC-M2-F198-0073'}
UNRESOLVED = [
    {'input_id': 'NOM-000459', 'C_path': 'data/nomenclature/discovery/r1-20261004-geographic-remaining.counter-review.md', 'line': 24, 'original_label': '有限保留'},
    {'input_id': 'NOM-000640', 'C_path': 'data/nomenclature/discovery/r1-20261004-geographic-remaining.counter-review.md', 'line': 26, 'original_label': '有限保留'},
    {'input_id': 'NOM-003191', 'C_path': 'data/nomenclature/discovery/r1-20261004-geographic-remaining.counter-review.md', 'line': 44, 'original_label': '有限保留'},
    {'input_id': 'NOM-001309', 'C_path': 'data/nomenclature/discovery/r1-20261004-mythic-remaining.counter-review.md', 'line': 106, 'original_label': '限保；DP／A-MOE-DAPENG'},
]

def digest(data):
    if isinstance(data, str): data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest().upper()

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))

def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'

def tsv_read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        return reader.fieldnames, list(reader)

def tsv_text(header, rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=header, delimiter='\t', lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    return stream.getvalue()

def module():
    path = ROOT / 'scripts/novel_pipeline.py'
    assert digest(path.read_bytes()) == PIPELINE_HASH
    sys.path.insert(0, str(ROOT / 'scripts'))
    spec = importlib.util.spec_from_file_location('f198_current_pipeline', path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
    return mod

def exact_scope(group):
    token = group['input_ids'][0].split(':')[-1]
    ref = group['inherited_chain']['counter_review']['artifact']
    lines = (ROOT / ref['path']).read_text(encoding='utf-8').splitlines(keepends=True)
    hits = [(i, line) for i, line in enumerate(lines) if re.match(r'^\|\s*(?:\d+\s*\|\s*)?' + re.escape(token) + r'\b', line)]
    assert len(hits) == 1, (token, hits)
    i, line = hits[0]
    return {'artifact': copy.deepcopy(ref), 'start_line': i+1, 'end_line': i+1, 'sha256': digest(line)}, line.strip()

def build():
    for path, expected in P_LOCKS.items(): assert digest((P/path).read_bytes()) == expected, path
    events = [json.loads(line) for line in (P/'stdout.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    assert events[0] == {'type': 'thread.started', 'thread_id': '01a104cb-718f-7862-81af-703ef47658a0'}
    assert events[-1]['type'] == 'turn.completed'
    assert digest(GRAPH.read_bytes()) == 'BE53592BB30930196CC6F097ECD683484485B057A2371384AB028876B6E1EE1D'
    graph = read_json(GRAPH)
    for chain in graph['batch_chains']:
        for role in ('P', 'C', 'A'):
            ref = chain[role]; assert digest((ROOT/ref['path']).read_bytes()) == ref['sha256']
    oh, old_origins = tsv_read(P/'payload/chinese-origins.tsv')
    sh, old_sources = tsv_read(P/'payload/sources.tsv')
    old_doc = read_json(P/'payload/input-dispositions.fragment.json')
    origins = [copy.deepcopy(x) for x in old_origins if x['claim_id'] not in DROP_CLAIMS]
    sources = {x['source_id']: copy.deepcopy(x) for x in old_sources if x['source_id'] not in DROP_SOURCES}
    doc = copy.deepcopy(old_doc)
    old_positive = [q['input_ids'][0] for q in old_doc['dispositions'] if q['mode'] == 'reuse']
    assert len(old_positive) == 121
    revised_sources = {}

    def edit_source(n, fact, urls=None, date=None, qualification='', lineage=None, **fields):
        sid = f'SRC-M2-F198-{n:04d}'
        row = sources[sid]
        row.update(fields)
        if urls: row['locator'] = urls[0]
        if date: row['accessed_at'] = date
        row['allowed_use'] = fact
        row['notes'] = qualification
        revised_sources[sid] = {'fact': fact, 'urls': urls, 'date': date, 'lineage': lineage, 'qualification': qualification}

    edit_source(1, '教育部黄泉词义中的地下泉水／死后居处，为TP-009黄泉名形的有限词义背景；不认证小说魂存、功法或现实教义。',
                ['https://dict.revised.moe.edu.tw/dictView.jsp?ID=86579&la=0&powerMode=0'], '2026-08-28',
                '承接原F07已裁黄泉义及原访问2026-08-28；本批只继承，2026-10-04是读锁稿的日期。只选TP-009适用词义；轮回、因果邻词不作本项独立证据。', title='F198/alchemy-body/F07｜教育部黄泉词义（TP-009所需部分）')
    edit_source(11, '《西游真诠》第一回后出评语以“先天真乙之气”解灵根，只作解释多样性的文学对照；不证《西游记》正文原义、最早词源或《仙逆》直接取用。',
                qualification='原alchemy C第32行实读活动页，页尾标oldid2602988；固定入口未成功，不冒独立固定版读取。')
    # The source is the current C read, while the older access remains provenance.
    sources['SRC-M2-F198-0016']['accessed_at'] = '2026-10-04'
    sources['SRC-M2-F198-0016']['notes'] += '；本替换行所承接的是alchemy C第19／39行的2026-10-04实访；旧ZHOR-005032的2026-08-28另留原档，不改旧账。'
    revised_sources['SRC-M2-F198-0016'] = {'date': '2026-10-04'}
    edit_source(18, '教育部“金丹”释义所记炼制仙药，提供一般丹药炼制语域；不证每个小说丹名出于该词、固定金石原料、现实药方或药效。',
                date='2026-10-04', qualification='承接first-positive-four C第70行S26的本次实读（2026-10-04）；旧访问2026-08-28另保原记录。alchemy C第53行继承，当前包装C未重访。', lineage='alchemy')
    edit_source(19, '道教文化中心“内丹”资料说明体内丹核、精气神材料譬喻与体外炼药的区别；只供TP-009内丹成果及身体譬喻，不补小说窍位、境界机制或保健效力。',
                date='2026-10-04', qualification='承接first-positive-four C第71行S27的本次实读（2026-10-04），该活动页经重定向；页尾1754不冒独立固定版。旧访问2026-08-28另保，alchemy C第53行只继承。', lineage='alchemy')
    edit_source(47, 'CTP“三神山”辞书检索结果将蓬莱、方丈、瀛洲并列，并转引有省略号的《史记·封禅书》片段；只支持蓬莱神山意象，不证小说地理、直接借篇或原典版本。',
                qualification='原geographic C的EXT-06：2026-10-04直开失败，只取得检索返回的完整词义及摘引；属于辞书转引，未读原典全篇、未校本。不得写直接全文成功。',
                tier='authoritative-reference', source_kind='dictionary', authority_level='institutional', title='F198/geographic-remaining/EXT-06｜CTP三神山辞书检索返回')
    edit_source(50, '道教文化中心“炼气”释文仅供炼养语域背景；不能把昆仑练气士认成现实古代组织、统一教派或小说阶位，也不将元气等同普通呼吸。',
                ['https://zh.daoinfo.org/index.php?title=%E7%85%89%E6%B0%A3&variant=zh-hans'], '2026-10-03',
                '原geographic C的EXT-13与对应A采用QS/Q既裁炼养义。源为道教文化中心专业二级资料；本C于2026-10-04读既裁链，未重访。本来源行只承接DaoInfo，不串入辞书或其他古典网址。', lineage='daoist-religious')
    edit_source(51, '教育部“鍊氣士”的称人释义提供炼养称谓背景；相邻“吐纳”只帮助区分方法，不把昆仑练气士定义成吐纳者、内丹阶位或现实组织。',
                ['https://dict.revised.moe.edu.tw/dictView.jsp?ID=64412&q=1&word=%E9%8D%8A', 'https://dict.revised.moe.edu.tw/dictView.jsp?ID=54428&la=0&powerMode=0'], '2026-10-03',
                '原geographic C的EXT-13与对应A采用QS/Q既裁称人／方法辨义。源为教育部辞书，不借邻源登记宗教资料库资格；本C 2026-10-04未重访三页。')
    edit_source(54, '教育部“魔”分修道障害、一般鬼怪与文学形容诸义；本批只保当地相应的神异称名构件，不认证小说魔物种属、道德评价或术式。',
                date='2026-10-03', qualification='mythic C第20行明确继承2026-10-03 realm-culture-five的S12；原C第63行及A第55行为有效资格。旧访问2026-08-28另存。当前包装不把2026-10-04读链日冒源访问日；M/S12为同一来源别键。')
    edit_source(57, '《搜神记》四库本卷十三电子转录的河神巨灵分山通河故事，只供巨力／开山称名意象；不证明最早出处、现实神迹或小说河神传承。',
                ['https://zh.wikisource.org/zh-hans/搜神記_(四庫全書本)/卷13'],
                qualification='原mythic C的R03实际读卷十三，活动页页脚标oldid783884；不冒亲核影印。括号是网址的一部分，保完整路径。')
    edit_source(67, '教育部“天狗”第六版有星官、流星、传说兽三路称名意义；天狗国只保多义回声，不择定神格或国民族属。',
                ['https://dict.revised.moe.edu.tw/dictView.jsp?ID=53011&la=1&powerMode=0'],
                qualification='原mythic C的R17a实际读取与NOM-003298成员行共同限制。只消费a；未采用的相邻词条不随源表、证据摘录、网址或标题带入。', title='F198/mythic-remaining/R17a｜教育部天狗')
    edit_source(68, '教育部“狐媚子”有迷惑人的女性贬称及另一责骂义；只比照本书后续明确骂称，不据辞书给狐猸子老四加狐妖身份或旁白品性判决。',
                qualification='原mythic C第48行仅R18b有效；第151行保文士内心盘算、排行及猸／媚两形，不采用邻页狐狸精。')
    edit_source(71, '教育部“开天辟地”条有天地初开及盘古分天地的辞义；开天阵只借宏阔的开辟意象，不证盘古执斧、阵法源流或本阵真能创世。',
                qualification='原mythic C第52行仅R22b及第153行有限应用；不把邻源资格复制为该源事实。')
    edit_source(74, '《千字文》篇首“天地玄黄”的字序可与黄阴所在四地称序比照；源页“玄”旁“一作元”校注不改小说字形，阴地分类、成因、优劣均为小说层。',
                qualification='原mythic C第40行明确改承SP-S22；stars-spatial C第57行于2026-10-04读活动页篇首、页尾oldid5752664，本批只继承。并非独立固定入口复读。',
                publisher_or_owner='《千字文》活动页电子转录；维基文库')

    for claim in origins:
        change = revised_sources.get(claim['source_id'])
        if not change: continue
        for key in ('date', 'lineage'):
            if change.get(key): claim['accessed_at' if key == 'date' else key] = change[key]
        if change.get('urls'): claim['locator'] = '；'.join(change['urls'])
        if change.get('fact'):
            claim['claim_text'] = claim['evidence_excerpt_or_fact'] = change['fact']
            # Use the already retained local explanation, without the mixed source row.
            local = claim['notes'].split('本输入A/C当地应用与披露限度=', 1)[1].split('；来源访问日记录=', 1)[0]
            claim['notes'] = '原A>C>P限定承接；对应原C成员行及A锁见dispositions。来源资格=' + change['qualification'] + '；本输入适用及限制=' + local
        elif change.get('date'):
            claim['notes'] += '；本替换行日期对应原C本次实访2026-10-04；08-28为旧记录，非本次实访日期。'

    # Restore adopted, actually read source layers omitted by the mechanical graph.
    additions = [
        (75, 'alchemy-body/炉鼎器具', 'https://zh.daoinfo.org/index.php?title=丹房鼎器&variant=zh-hans', 'institutional-reference', 'scholarly', '蓬瀛仙馆道教文化中心',
         '道教文化中心“丹房鼎器”释文区分炉与鼎等外丹器具；仅保器物义，不把取他人资源的小说炉鼎写成真实炼药器具。',
         'alchemy C第47行2026-10-04直接重核，A第23、37行分层采用；旧2026-08-28只作原查证历史，不追认旧失锁链。'),
        (76, 'alchemy-body/炉鼎内炼譬喻', 'https://zh.daoinfo.org/index.php?title=偃月爐&variant=zh-hant', 'institutional-reference', 'scholarly', '蓬瀛仙馆道教文化中心',
         '道教文化中心“偃月炉”开头说明外丹器物转入内丹譬喻，只保内炼自身阴阳、道心等譬喻层；不得把它当小说采补效力或取他人为炉鼎的统一传统依据。',
         'alchemy C第47行2026-10-04直接重核，A第23、37行分层采用；专业参考条目及转引，未亲校所列古籍。'),
        (77, 'mythic-remaining/R15', 'https://dict.revised.moe.edu.tw/dictView.jsp?ID=24649&la=0&powerMode=0', 'dictionary', 'institutional', '台湾教育部',
         '教育部“毗卢遮那”词条有完整佛名及解释差异，但未直接给出“毗卢”二字短称；须结合C24a/b短全称桥与C25现代短形例，才保毗卢国有限佛名回声。',
         'mythic C第45、140行与A第22、36行明确组合采用；2026-10-04实读第六版。各宗佛身论、取名动机、佛国身份均不带入。'),
    ]
    for n, label, url, kind, authority, publisher, fact, qualification in additions:
        sid = f'SRC-M2-F198-{n:04d}'
        assert sid not in sources
        sources[sid] = dict(zip(sh, [sid, 'authoritative-reference', 'zh', kind, authority, 'F198/'+label, publisher, url, '2026-10-04', fact, qualification]))
    additions_by_input = {'NOM-000140': [(16887,75),(16888,76)], 'NOM-001036': [(16889,75),(16890,76)], 'NOM-002613': [(16891,77)]}
    by_group = {q['input_ids'][0].split(':')[-1]: q for q in doc['dispositions']}
    for iid, pairs in additions_by_input.items():
        for number, sn in pairs:
            source = sources[f'SRC-M2-F198-{sn:04d}']
            origins.append(dict(zip(oh, [f'ZHOR-{number:06d}', iid, 'established-sense', 'alchemy' if sn in (75,76) else 'chinese-buddhist', source['allowed_use'], source['source_id'], source['locator'], source['allowed_use'], source['accessed_at'], '', 'supported', source['notes']+'；当地应用='+by_group[iid]['limits']])))
    origins.sort(key=lambda x: x['claim_id'])
    origin_map = {x['claim_id']: x for x in origins}
    for q in doc['dispositions']:
        if q['mode'] != 'reuse': continue  # 77 excluded inputs preserved without expanding their bodies.
        iid = q['input_ids'][0].split(':')[-1]
        q['required_claim_ids'] = sorted([c for c in q['required_claim_ids'] if c not in DROP_CLAIMS] + [f'ZHOR-{n:06d}' for n,_ in additions_by_input.get(iid,[])])
        if iid == 'NOM-002716':
            q['mode'] = 'no-additional-external'; q.pop('inherited_chain')
            q['rationale'] = '原alchemy C第26项、R17来源行及A第31行明确不挂孟婆汤；修正机械图误接，保原中文条件义与既有锚。不新查民俗果物。'
            continue
        chain = q['inherited_chain']; member = chain['members'][0]
        scope, raw = exact_scope(q)
        member['reviewed_scope'] = scope
        if iid in {'TP-009','TP-119','TP-188','TP-190'}:
            q['in_book_interpretation'] = q['in_book_interpretation'].split('；C原成员行=',1)[0]+'；C原成员行='+raw
        member['claim_ids'] = list(q['required_claim_ids'])
        for claim in member['external_claims']:
            change = revised_sources.get(claim['source_id'])
            if not change: continue
            if change.get('fact'): claim['claim_text'] = claim['evidence_excerpt_or_fact'] = change['fact']
            if change.get('urls'): claim['locator'] = '；'.join(change['urls'])
            if change.get('date'): claim['accessed_at'] = change['date']
            if change.get('lineage'): claim['lineage'] = change['lineage']
            claim['notes'] = '既有TP书内解释及限界原样继承；来源资格='+change['qualification']+'；应用='+q['limits']
        selected = [origin_map[c] for c in member['claim_ids']] + member['external_claims']
        member['source_ids'] = sorted({c['source_id'] for c in selected})
        if iid in additions_by_input or any(c in DROP_CLAIMS for c in next(x for x in old_doc['dispositions'] if x['group_id']==q['group_id'])['required_claim_ids']):
            q['rationale'] = '按锁定原A>C>P及本次包装反审补正采用源链；当前required_claim_ids及成员source_ids是实际选集，机械图源角色不覆盖原裁。原成员语义、声源、条件与披露限界继续生效。'
    mod = module()
    tables = {'chinese-origins': origins, 'name-analysis': []}
    for q in doc['dispositions']:
        if 'inherited_chain' in q:
            m = q['inherited_chain']['members'][0]
            assert m['name_analysis_ids'] == []
            m['projection_sha256'] = mod.canonical_payload_sha256(mod._m2_external_inherited_member_projection(q, m, tables=tables, source_metadata=sources))
    # Do not relabel the unresolved four as reviewed negative findings.
    doc['notes'] += ' 本次C修订仅供独立A审理；77项原非正向只核最小去向。NOM-000459/000640/003191/001309与原限保标签冲突，未展开研究或补完整包装，不能将本片段全198文学通过；见counter-review.md。'
    assert len(doc['dispositions']) == 198
    assert Counter(q['mode'] for q in doc['dispositions']) == {'reuse':120, 'no-additional-external':78}
    assert len(origins)==133 and len(sources)==74
    for old, new in zip(old_doc['dispositions'], doc['dispositions']):
        if old['mode'] != 'reuse': assert old == new
    assert len([c for q in doc['dispositions'] if 'inherited_chain' in q for m in q['inherited_chain']['members'] for c in m['external_claims']]) == 18
    source_list = [sources[k] for k in sorted(sources)]
    changes = []
    def delta(before, after, path):
        if before == after: return
        if isinstance(before,dict) and isinstance(after,dict):
            for key in sorted(set(before)|set(after)): delta(before.get(key), after.get(key), path+'/'+key)
        elif isinstance(before,list) and isinstance(after,list) and len(before)==len(after):
            for i,(a,b) in enumerate(zip(before,after)): delta(a,b,path+'/'+str(i))
        else:
            a=json_text(before); b=json_text(after)
            entry={'path':path,'before_sha256':digest(a),'after_sha256':digest(b)}
            if len(a)<200 and len(b)<200: entry.update(before=before,after=after)
            changes.append(entry)
    for name, olds, news, idcol in [('chinese-origins',old_origins,origins,'claim_id'),('sources',old_sources,source_list,'source_id')]:
        a={x[idcol]:x for x in olds}; b={x[idcol]:x for x in news}
        for key in sorted(set(a)|set(b)): delta(a.get(key),b.get(key),name+'/'+key)
    for a,b in zip(old_doc['dispositions'],doc['dispositions']):delta(a,b,'dispositions/'+a['group_id'])
    delta(old_doc['notes'],doc['notes'],'notes')
    diff={'status':'C-proposed-replacement; requires independent A; not accepted', 'P_locks':P_LOCKS,
          'removed_claim_ids_and_reasons':DROP_CLAIMS, 'removed_redundant_source_ids':sorted(DROP_SOURCES),
          'added_claim_ids':[f'ZHOR-{n:06d}' for v in additions_by_input.values() for n,_ in v],
          'added_source_ids':[f'SRC-M2-F198-{n:04d}' for n in (75,76,77)],
          'field_diff_encoding':'JSON-pointer-like record path; each before/after digest is SHA256 of UTF-8 JSON with ensure_ascii=False, indent=2 and final LF. Full values reproducible from locked P and this script; removed prose is not copied into this index.',
          'fields':changes,'checked_positive_input_ids':old_positive,'minimal_only_count':77,'unresolved_minimal_disposition_conflicts':UNRESOLVED}
    files = {
        'payload/chinese-origins.tsv':tsv_text(oh,origins),
        'payload/sources.tsv':tsv_text(sh,source_list),
        'payload/input-dispositions.fragment.json':json_text(doc),
        'exact-diff.json':json_text(diff),
    }
    return files, doc, origins, sources, mod

def verify():
    files, doc, origins, sources, mod = build()
    for path, content in files.items(): assert (JOB/path).read_bytes() == content.encode('utf-8'), path
    items_path=ROOT/'build/staging/m2-external-20261004-current-candidate/nomenclature/items.tsv'
    forms_path=ROOT/'build/staging/m2-external-20261004-current-candidate/nomenclature/forms.tsv'
    assert digest(items_path.read_bytes()) == 'BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF'
    assert digest(forms_path.read_bytes()) == '4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04'
    critical=digest((ROOT/'build/zh-critical.txt').read_bytes()); assert critical==doc['source_critical_sha256']
    _,items=tsv_read(items_path); owners={x['item_id']:x for x in items}
    _,forms=tsv_read(forms_path)
    anchors={}
    for name in ('paragraphs','paratext','source-units','volumes'):
        for line in (ROOT/f'build/manifests/{name}.jsonl').read_text(encoding='utf-8').splitlines():
            x=json.loads(line)
            if 'paragraph_id' in x and 'zh_critical' in x: anchors[x['paragraph_id']]=x['zh_critical']
            if 'source_unit_id' in x and 'heading_critical' in x: anchors[x['source_unit_id']+'#heading']=x['heading_critical']
            if 'volume_id' in x and 'heading_critical' in x: anchors[x['volume_id']+'#heading']=x['heading_critical']
    tables={'chinese-origins':origins,'name-analysis':[],'forms':forms,'dossiers':[]}
    keys={q['input_ids'][0] for q in doc['dispositions']}
    full_census=mod.m2_external_input_census(owners); assert len(full_census)==3765
    scoped={k:full_census[k] for k in sorted(keys)}
    selected_owners={k:v for k,v in owners.items() if 'item:'+k in keys}
    ref={'path':(JOB/'payload/input-dispositions.fragment.json').relative_to(ROOT).as_posix(),'sha256':digest(files['payload/input-dispositions.fragment.json'])}
    manifest={'source_critical_sha256':critical,'screening_evidence':ref}
    original=mod.m2_external_input_census
    try:
        mod.m2_external_input_census=lambda _: scoped
        local=mod.validate_m2_external_screening(manifest,critical,item_owners=selected_owners,tables=tables,context_anchors=anchors,research_sources_path=JOB/'payload/sources.tsv',receipts=None)
    finally:mod.m2_external_input_census=original
    full=mod.validate_m2_external_screening(manifest,critical,item_owners=owners,tables=tables,context_anchors=anchors,research_sources_path=JOB/'payload/sources.tsv',receipts=None)
    take=('valid','complete','input_total','disposed_inputs','external_required_inputs','external_satisfied_inputs','input_census_sha256','screening_sha256','errors')
    local_summary={k:local[k] for k in take}
    full_summary={k:full[k] for k in take if k!='errors'}
    full_summary.update(error_count=len(full['errors']),error_categories=sorted({e.split(':',1)[0] for e in full['errors']}),outside_scope_missing=3765-198)
    report={'standard_pipeline_sha256':PIPELINE_HASH,'names_fragment':[],'scoped_fixture_only':local_summary,'full_pool':full_summary,
            'literary_disposition':'需独立A审理本C补正；4个最小去向冲突未解决，不建议当前198整体文学通过。valid仅为机械验证。',
            'unresolved':UNRESOLVED,'reproducibility':'All four emitted artifacts match exact regenerated bytes.',
            'payload_locks':{k:digest(v) for k,v in files.items()}}
    print(json_text(report))

if __name__=='__main__':
    if sys.argv[1]=='verify':verify()
    else:
        files,*_=build()
        # Emit bounded text pieces. The caller applies every piece via apply_patch.
        limit=20000
        if sys.argv[1]=='list': print(json_text({k:{'sha256':digest(v),'bytes':len(v.encode('utf-8')),'chunks':(len(v)+limit-1)//limit} for k,v in files.items()}))
        elif sys.argv[1]=='emit':
            value=files[sys.argv[2]]; index=int(sys.argv[3]); start=index*limit
            print(json_text({'content':value[start:start+limit],'last':start+limit>=len(value)}))
        else:raise SystemExit('expected list, emit or verify')
