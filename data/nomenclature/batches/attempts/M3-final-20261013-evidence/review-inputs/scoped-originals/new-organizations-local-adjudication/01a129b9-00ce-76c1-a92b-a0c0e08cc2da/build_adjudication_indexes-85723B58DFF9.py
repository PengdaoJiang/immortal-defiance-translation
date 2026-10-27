"""Mechanical indexes for the explicit literary dispositions in adjudication.md.

No source/translation generation, formal receipt, pipeline bypass or automatic
literary decision. Writes only unfrozen files in this script's own job directory.
"""
from pathlib import Path
from datetime import datetime, timezone
import collections
import csv
import hashlib
import json
import sys

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01'
C = ROOT / 'build/cli-construction/m3-three-new-local-counters-20261011-dt/job-01'
AY = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
A_ID = '01a129b9-00ce-76c1-a92b-a0c0e08cc2da'
P_ID = '01a1297d-1162-70e3-b7ba-21fb1825e04c'
C_ID = '01a129a2-1bd1-7552-8c99-f378d1f3aec5'
OLD_A = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
EXPECTED_HANDOFFS = {
    P: 'A847902E2FF6E40E3630542FF108BBE2312C4B319A979C0AEBA73A260A4B698B',
    C: '1DA2ACBCDE8D02DD75407111D085F379CDD9080E11C8D965AA929BD833392299',
}
POLICY_DRIFT = {'AGENTS.md', 'docs/workflow/nomenclature-research.md'}

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def sha(path):
    return digest(path.read_bytes())

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))

def dump(name, value):
    assert Path(name).name == name
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def tsv(name, rows):
    with (JOB / name).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

assert not (JOB / 'handoff-locks.json').exists(), 'Frozen job: no rewriting.'

if '--freeze' in sys.argv:
    qa = read_json(JOB / 'qa.json')
    assert qa['mechanical_failures'] == []
    # Recheck immutable literary inputs immediately before freezing.
    manifest = read_json(JOB / 'input-locks.json')
    for item in manifest['inputs']:
        assert sha(ROOT / item['path']) == item['actual_sha256'], item['path']
    output_names = [
        'adjudication.md', 'successor-instructions.md', 'item-adjudication.tsv',
        'use-adjudication.tsv', 'construction-adjudication.tsv',
        'supplement-heading-adjudication.tsv', 'field-holds.json',
        'adoption-index.json', 'input-locks.json', 'identity-evidence.json',
        'read-evidence.jsonl', 'qa.json', 'read_locked_scope.py',
        'build_adjudication_indexes.py',
    ]
    outputs = [{'path': n, 'sha256': sha(JOB/n), 'bytes': (JOB/n).stat().st_size} for n in output_names]
    dump('handoff-locks.json', {
        'adjudicator_task_id': A_ID, 'role': 'adjudicator', 'stage': 'M3',
        'identity_source': 'This job stdout.jsonl first thread.started.thread_id; see identity-evidence.json',
        'status': 'frozen-final-adjudication-partial-adoption-with-bounded-rework',
        'created_at': datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),
        'review_of': {'producer_task_id': P_ID, 'counter_reviewer_task_id': C_ID,
            'P_handoff_sha256': EXPECTED_HANDOFFS[P], 'C_handoff_sha256': EXPECTED_HANDOFFS[C],
            'C_review_sha256': '1EA2CEAA7E30EB1AD7C9E81844BB20FF2351A508A310FDFEE6075611CA1816D1'},
        'input_manifest': {'path': 'input-locks.json', 'sha256': sha(JOB/'input-locks.json')},
        'ruling': {'adopted_main_choice_rows': 46, 'adopted_Chinese_objects': 37,
            'bounded_interfaces_no_new_objects': 7, 'separate_White_Tiger_uses': 2,
            'use_map_rows': 1239, 'inherited_effective_route_rows': 522,
            'other_closed_route_rows': 712, 'name_adopted_construction_held_rows': 5,
            'adopted_overrides': 101, 'held_override_field': 'P use-overrides.tsv:41 english_construction',
            'adopted_supplements': 5, 'inherited_heading_routes': 5,
            'required_successor_findings': ['F01','F02','F04'],
            'successor_unique_anchors': 4, 'F03': 'original P construction adopted; no rework',
            'C_suggested_replacement_bytes_adopted': False},
        'outputs': outputs,
        'next_consumers': [
            'Main task archives this real A and checks scope/version/interfaces; no repeated whole-scope adjudication.',
            'One authorized final English assembler consumes exact adopted indexes, retaining four-anchor holes.',
            'Main task dispatches successor-instructions.md to a bounded new P/C/A chain; never a second A child for DT C.',
        ],
        'formal_subject_presigned': False, 'receipt_written': False,
        'formal_merge_performed': False, 'PROJECT_accepted': False,
        'all_requested_local_adjudication_work_complete': True,
        'limits': ['No source patch or M2 successor installed.',
            'Prior accepted adjudications retain exact versions and original identities.',
            '1370/1386 titles belong to the separate DY successor; Daomo School is inherited.',
            'No new webpage visits or existing English novel/platform catalog use.',
            'Stop after freeze; no M4/TP5, pilot, full translation or external sending.'],
    })
    # Verify the just-frozen manifest without mutating any artifact.
    for row in read_json(JOB/'handoff-locks.json')['outputs']:
        assert sha(JOB/row['path']) == row['sha256']
    print(json.dumps({'frozen': True, 'handoff_sha256': sha(JOB/'handoff-locks.json'), 'outputs': len(outputs)}, ensure_ascii=False))
    sys.exit(0)

checks = []
def check(label, condition, detail=None):
    checks.append({'check': label, 'passed': bool(condition), 'detail': detail})
    assert condition, label

events = {}
for role, directory, expected in [('A',JOB,A_ID), ('P',P,P_ID), ('C',C,C_ID)]:
    with (directory/'stdout.jsonl').open(encoding='utf-8-sig') as stream:
        first = stream.readline().rstrip('\r\n')
    event = json.loads(first)
    check(role+' real first-event identity', event == {'type':'thread.started','thread_id':expected})
    events[role] = {'path': (directory/'stdout.jsonl').relative_to(ROOT).as_posix(),
                    'event': event, 'first_event_utf8_sha256_without_line_ending': digest(first.encode())}
check('P C A pairwise distinct', len({A_ID,P_ID,C_ID}) == 3)
dump('identity-evidence.json', {'identity_source': 'Only actual first thread.started events; mutable log bodies not hashed', 'events': events})

inputs = {}
drift = []
def add_input(path, expected=None, inherited_from=None, scope=None):
    rel = path.relative_to(ROOT).as_posix()
    current = sha(path)
    row = inputs.setdefault(rel, {'path': rel, 'actual_sha256':current, 'bytes':path.stat().st_size,
                                 'upstream_expectations':[], 'consumed_scope':scope or 'exact-version inheritance or mechanical linkage only; not a claim of whole-file rereading'})
    if scope is not None:
        row['consumed_scope'] = scope
    assert row['actual_sha256'] == current
    if expected:
        row['upstream_expectations'].append({'manifest':inherited_from, 'sha256':expected})
        if expected != current:
            check('documented policy-only drift: '+rel, rel in POLICY_DRIFT)
            entry = {'path':rel, 'upstream_sha256':expected, 'current_sha256':current,
                     'disposition':'Keep old manifest unchanged; current direct dispatch and current rules govern this A. No literary payload/source drift inferred.'}
            if entry not in drift:
                drift.append(entry)
        else:
            check('input hash: '+rel, True)
    return row

for directory, expected in EXPECTED_HANDOFFS.items():
    handoff = directory/'handoff-locks.json'
    check('dispatch handoff hash: '+directory.parent.name, sha(handoff)==expected)
    add_input(handoff, expected, 'this dispatch', 'Complete effective handoff and exact output bindings read')
    for output in read_json(handoff)['outputs']:
        check('locked output: '+directory.parent.name+'/'+output['path'], sha(directory/output['path'])==output['sha256'])
        add_input(directory/output['path'], output['sha256'], handoff.relative_to(ROOT).as_posix())
    original_manifest = directory/'input-locks.json'
    for row in read_json(original_manifest)['inputs']:
        add_input(ROOT/row['path'], row['sha256'], original_manifest.relative_to(ROOT).as_posix())
add_input(ROOT/'AGENTS.md', scope='Complete current file read first; authority under the supplied current dispatch')
add_input(ROOT/'data/governance/schema.md', scope='Complete receipt contract read; no registry or future subject written')
for directory, names in [
    (P,['producer.md','choices.tsv','use-review.md','n2-sources.md','use-overrides.tsv','supplemental-uses.tsv','heading-dispositions.tsv']),
    (C,['review.md','item-opinions.tsv','delta-review.json','source-review.md','supplement-heading-dispositions.tsv']),
]:
    for name in names:
        inputs[(directory/name).relative_to(ROOT).as_posix()]['consumed_scope']='Complete substantive text/rows directly read by this A'
for directory, names in [(P,['use-map.tsv']), (C,['use-dispositions.tsv','override-dispositions.tsv'])]:
    for name in names:
        inputs[(directory/name).relative_to(ROOT).as_posix()]['consumed_scope']='All rows covered: non-inherited routes displayed by anchor, all exact constructions and distinct shared C reasons read; 521 old immortal spans inherited, no old whole-book reread'
for name in ['source-packets.jsonl','additional-source-windows.jsonl']:
    inputs[(C/name).relative_to(ROOT).as_posix()]['consumed_scope']='All complete source paragraphs displayed/read after deduplication, 692 total; duplicates count once'
for name in ['M3-organizations-additions-20261011-chinese-final','M3-organizations-additions-20261011-seven-final','M3-organizations-20261007-complete','M3-changzun-20261007-local-final']:
    rel='data/nomenclature/batches/attempts/'+name+'/adjudication.md'
    inputs[rel]['consumed_scope']='Complete existing adjudication read; unchanged judgments retain their original A, not a second A to old C'
for path in [AY/'build/inherited/n2-sources.md', ROOT/'build/cli-construction/m3-organizations-counter-20261007-bm/job-01/source-checks.md']:
    inputs[path.relative_to(ROOT).as_posix()]['consumed_scope']='Complete source record read locally; only DN O/P/C/A/S/D/F/B/E and needed inherited components consumed; no new external visit or adoption of unrelated claims'
inputs['docs/workflow/nomenclature-research.md']['consumed_scope']='Current first28lines and relevant responsibility clauses read for documented administrative hash drift; direct dispatch governs, old version not rewritten'
inputs['data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md']['consumed_scope']='Relevant Dao, soul/spirit, Ancient Demon and five elements paragraphs only; unchanged A inherited'
dump('input-locks.json', {'adjudicator_task_id':A_ID, 'identity_evidence':'identity-evidence.json',
    'direct_dispatch_entry':'Current execution entry supplied verbatim by host in this task; continuation page/history not reread',
    'inputs':list(inputs.values()), 'documented_upstream_policy_drift':drift,
    'scope_note':'An input hash is not evidence of whole-file literary reading. Actual readings and exact inheritance are described in adjudication.md and per-input consumed_scope.'})

choices = table(P/'choices.tsv')
citems = table(C/'item-opinions.tsv')
uses = table(P/'use-map.tsv')
cuses = table(C/'use-dispositions.tsv')
overrides = table(P/'use-overrides.tsv')
coverrides = table(C/'override-dispositions.tsv')
check('scope counts', (len(choices),len(uses),len(overrides)) == (46,1239,102))
check('37+7+2 categories', collections.Counter(x['scope_type'] for x in choices)=={
    'adopted-Chinese-object':37,'bounded-Chinese-interface-no-new-object':7,'additional-bounded-use':2})

# Explicit reasons supplied by the adjudicator; no inference from Chinese strings.
reasons = {
'R001':'诛天的凌厉动作可读；共同执城的Order及three organizations兼容三全名，不加弑神史或修会誓愿。',
'R002':'灭魂名象与阴厉声调完整，Order可承门的团体用法；soul不为该派补不灭论或成员本质。',
'R003':'完整保音保未证词界；执掌动作足以承担组织义，不需为英语流畅先切出天一／道教。',
'R005':'Four保明示成员数，Alliance承联合机构及政域转指；134目标段与三非目标段分开，四／五关系不强合。',
'R006':'250P34明列组织，Cliff保崖名象而from/where可承驻地；黑泥领属不改群体物种。',
'R007':'Azure Sky清青高天名象可辨；宋青／柳斐报告与外围弟子幸免并保，不造Outer正式等级。',
'R008':'Horizon\'s Edge保天涯远际，from句法可避重属格；丹方来源不等售方就是该宗分部。',
'R009':'Zhimodao保全根并避免豸的未证义；虫修生态由正文承担。主名采用，F01只隔离错误话语分配。',
'R010':'1149强调道字，使Dao Arts有本地回声；组织和普通修道法门词界分开，拍卖上限不普化。',
'R011':'Mountain Soul保岳魂名象而不造祭山教义；出动仍是老妪所知且几乎，School不增全员断言。',
'R012':'Hidden Passage在宗号内可承遁行的隐行感，抽象程度可接受；不由此证隧道、传送或专门职业。',
'R013':'Way组织head与Heaven\'s Gate完整名可读且有别于School同根；后出旁白不能一概降为传闻。',
'R014':'Azure Cloud保高远青云形象；七千余及上次大比第三依时点保，不补仕途典故。',
'R015':'World单数守世界名象，杜青的认术与对门籍的疑问不同；不证统治世界或王林已受赠。',
'R016':'Pine and Cloud清远并置、Way承宗号，可与Dao技术词并存；主名采用，F02限定另留缺口。',
'R017':'Xiusheng不把休生强作死亡宗旨或术数八门；唐佳报门及扩张许可保其未完成性。',
'R018':'Poison Demon取名象可行，女子宝物领属及三宗参拜不证全员魔族；不推广Ancient Demon。',
'R019':'Jinmo避免无据决定禁的论元；先应该识阵、后旁白所属及长老调查各保自己的确定度。',
'R020':'Huoshi保未释的噬之施受，Clan承被召残部；诏令不等全族或残部已到场。',
'R022':'Water Clan of the Five Elements保上位水族与川河分支，名较长仍清楚；不补五族制度。',
'R023':'Tower保中性塔象且不强定佛塔；梦幻祈战的敌族称名可用，醒后记忆不改全知族史。',
'R024':'Immortal Clan承散灵当场自命和幸存共同体，允许仍含凡人；同名不并旧仙族，誓诺不当事实。',
'R025':'Lü拼写区别Liu，Donglin只作有据地望；孙泰服役、异地吕氏及向家分支方向各保原层次。',
'R026':'Liu和Lü可辨，法宝传闻与当时近万队伍不扩全族；许吕刘分别通向向家而不合三家。',
'R027':'Xunling只作本场姓族地望保音；正文场景不是章题，后句所袭旧仇者不等整个李族。',
'R028':'Yundong限定与其他赵家分开；家主、宅地、大殿、成员逐层收窄，死家主不改灭全族。',
'R029':'Thousand Illusions沿地名A，姓族实际存在与冉月门籍猜想并存；F04仅无证复数称呼待继。',
'R030':'Sun clan容父家、城市分支与外姓成员；SUN CLAN为牌匾，原章题谋玉；不并破空／凡人同姓。',
'R031':'Ranyun当地赵氏有明确并列与势力比较；柳眉师命及当时较弱不写已灭或永恒位序。',
'R032':'Qian按姓保音，千幻星义译沿已裁；千葵子私援非族策，695未来依附和已赠一半分别保。',
'R033':'Yun姓根与Cloud Sea星名分层；外围成员、商队与云无锋心语不可升级为全员血亲或客观统治。',
'R034':'Gongsun复姓完整，866三方尽力及不得刁难条件可保；196同名世袭宝物不给主对象确证锚。',
'R035':'父层Song lineage及Great Heavenly Venerable接口完整；始古另述，远支不获父名，宋尊短称不扩全名。',
'R038':'Sacred只在圣族全形；族属争议不因名表稳定消除，F03原if可以修辞承已知前提，采用不返修。',
'R039':'Black Tortoise沿兽根，族与圣皇／身体分层；1545尸身解释是王林很有可能的推断。',
'R040':'White Tiger Clan承1391术源及1392反事实；不吸收1633两接口为已证四锚同一实体。',
'R041':'Azure Dragon沿兽根；415云雀子血缘相助说与1391族未并，1404仍为存续推想。',
'R004':'Yuankui保奎不静校兲；221二十七名是藤家族人，不是整派血裔，也不新立第二门派。',
'R021':'Flame保焰，和Flamebird保同一拟潜入计划的强连续疑点；不是先潜入两个组织。',
'R036':'Zhao family适合许立国夸谈的家门尺度；不补帝城地望，不凭对话地点并族。',
'R037':'Luotian Council of Elders保实字敌我冲突；抗敌一甲子且守总部是加入条件，不先写已入。',
'R042':'Fengming保命、相邻Fengmie保灭；同三封印的强连续不被抹去，也不提升为自由别名。',
'R043':'Pomie保灭并保弃念未实施；与破天同宗主行动链有关，但字形原因及正式挂接仍未决。',
'R044':'Zhangzun Council保掌音形及机构动作，有别于已裁Changzun；本链新选，不倒署旧CE已接受。',
'R040-U01':'my White Tiger clan承战将自述及大术领属；单个显化过程不新增组织，不合白虎圣宗。',
'R040-U02':'White Tiger spirit lineage保灵及先祖归属，只在虎灵仿见、不知缘由的心绪内；不证天地初开族史。',
}
item_rows=[]
for line,(p,c) in enumerate(zip(choices,citems),2):
    check('choice C mirror '+p['local_key'], p['local_key']==c['local_key'] and p['selected_rendering']==c['P_selected_rendering'] and p['scoped_variants']==c['P_scoped_variants'])
    key=p['local_key']
    item_rows.append({'P_choices_line':line,'C_item_opinions_line':line,'local_key':key,
        'chinese_scope':p['chinese_scope'],'P_selected_rendering_adopted':p['selected_rendering'],
        'P_scoped_variants_adopted':p['scoped_variants'],'scope_type':p['scope_type'],
        'A_disposition':'adopt-main-choice-with-explicit-local-construction-hold' if key in {'R009','R016','R029'} else 'adopt-with-effective-P-C-and-A-limits',
        'A_reason':reasons[key],'limits_reference':'adjudication.md; field-holds.json; exact locked P and C rows',
        'adjudicator_task_id':A_ID})
tsv('item-adjudication.tsv',item_rows)

hold_lines={309:'F01',310:'F01',313:'F01',739:'F02',370:'F04'}
optional_lines={616,619}
use_rows=[]
for line,(p,c) in enumerate(zip(uses,cuses),2):
    check('use C exact mirror '+str(line), all(p[k]==c[k] for k in ['anchor','start','end','surface','paragraph_sha256','local_key']) and p['english_name_fragment']==c['P_english_name_fragment'] and p['disposition']==c['P_disposition'] and str(line)==c['P_use_map_line'])
    if line in hold_lines:
        action='adopt-name-and-Chinese-route; exclude-old-affected-construction; bounded-new-P-C-A-required'
    elif p['disposition']=='inherited-other-referent':
        action='inherit-exact-effective-old-route; no-new-A-child-for-old-C'
    elif line in optional_lines:
        action='adopt-original-P-construction-with-stated-known-premise; F03-no-rework'
    else:
        action='adopt-exact-P-route-with-all-local-limits'
    use_rows.append({'P_use_map_line':line,'C_use_dispositions_line':line,'anchor':p['anchor'],
        'start':p['start'],'end':p['end'],'surface':p['surface'],'paragraph_sha256':p['paragraph_sha256'],
        'local_key':p['local_key'],'P_disposition':p['disposition'],'A_disposition':action,
        'finding':hold_lines.get(line,'F03' if line in optional_lines else ''),
        'effective_literary_A':OLD_A if p['disposition']=='inherited-other-referent' else A_ID,
        'inheritance_reference':'exact P row inherited_* fields and original organization A; no reassignment' if p['disposition']=='inherited-other-referent' else '',
        'ruling_reference':'adjudication.md; field-holds.json' if line in hold_lines else 'adjudication.md; item-adjudication.tsv; exact P/C rows'})
check('C findings exact', {i:c['finding_id'] for i,c in enumerate(cuses,2) if c['C_disposition']=='local-use-successor-requested'}==hold_lines)
tsv('use-adjudication.tsv',use_rows)
construction_rows=[]
for line,(p,c) in enumerate(zip(overrides,coverrides),2):
    check('override exact mirror '+str(line), str(line)==c['P_override_line'] and p['anchor']==c['anchor'] and p['english_construction']==c['P_english_construction'] and p['limits']==c['P_limits'])
    construction_rows.append({'P_override_line':line,'C_override_dispositions_line':line,
        'anchor':p['anchor'],'local_key':p['local_key'],
        'P_english_construction_utf8_sha256':digest(p['english_construction'].encode()),
        'A_disposition':'exclude-English-construction-only; main-name-adopted; F02-successor' if line==41 else 'adopt-exact-construction-with-original-and-A-limits',
        'reason_reference':'adjudication.md F02; field-holds.json' if line==41 else 'adjudication.md; corresponding item row; original P limits',
        'adjudicator_task_id':A_ID})
tsv('construction-adjudication.tsv',construction_rows)
small_rows=[]
for i,c in enumerate(table(C/'supplement-heading-dispositions.tsv'),2):
    p=table(P/c['P_table'])[int(c['P_line'])-2]
    check('small-index anchor '+str(i),p['anchor']==c['anchor'])
    small_rows.append({'P_table':c['P_table'],'P_line':c['P_line'],'C_combined_index_line':i,
        'anchor':c['anchor'],'P_Chinese':c['Chinese'],'P_English_or_route':c['P_English_or_route'],
        'A_disposition':'adopt-exact-bounded-supplement' if c['P_table']=='supplemental-uses.tsv' else 'inherit-existing-heading-route; no-new-heading-translation',
        'reason':c['C_reason'],'adjudicator_task_id':A_ID})
check('supplement heading count',len(small_rows)==10)
tsv('supplement-heading-adjudication.tsv',small_rows)

holds=[]
for finding, needle, expected_line, target_lines, problem in [
    ('F01','25/29/402P11 `you Zhimodao rats`',21,[309,310,313],'Reject common vocative assignment at 401P25 and 402P11; retain vocative at 401P29 only.'),
    ('F02',"the Way of Pine and Cloud's untransmitted Dao art",25,[739],'Reject untransmitted as the protected-transmission qualifier; no replacement English adopted.'),
    ('F04','my brothers of the Xu clan',58,[370],'Reject unsupported plural address; no singular replacement automatically adopted.'),
]:
    content=(P/'use-review.md').read_bytes(); needle_bytes=needle.encode()
    check('unique held bytes '+finding,content.count(needle_bytes)==1)
    offset=content.index(needle_bytes)
    check('held text line '+finding,content[:offset].count(b'\n')+1==expected_line)
    fields=[{'path':(P/'use-review.md').relative_to(ROOT).as_posix(), 'file_sha256':sha(P/'use-review.md'),
             'line':expected_line,'utf8_byte_start':offset,'utf8_byte_end':offset+len(needle_bytes),'exact_old':needle}]
    if finding=='F02':
        fields.append({'path':(P/'use-overrides.tsv').relative_to(ROOT).as_posix(),'file_sha256':sha(P/'use-overrides.tsv'),
                       'line':41,'column':'english_construction','exact_old':needle})
    holds.append({'finding':finding,'excluded_or_restricted_fields':fields,
        'P_use_map_lines':target_lines,'affected_spans':[{'line':i,**{k:uses[i-2][k] for k in ['anchor','start','end','surface','paragraph_sha256','local_key']}} for i in target_lines],
        'adopted_name_fields':[{'line':i,'column':'english_name_fragment','value':uses[i-2]['english_name_fragment']} for i in target_lines],
        'reason_and_boundary':problem,'consumer':'Final English candidate assembler: preserve holes only at these constructions; future bounded new P/C/A consumes successor-instructions.md',
        'replacement_English':None,'C_suggestions_adopted':False})
dump('field-holds.json',{'adjudicator_task_id':A_ID,'not_a_new_producer_payload':True,
    'holds':holds,'F03':{'P_use_map_lines':[616,619],'disposition':'adopt-original-P-with-known-premise-and-local-geography; no-new-wording'},
    'preserved_F01_vocative':{'P_use_map_line':311,'P_override_line':31,'value':'you Zhimodao rats','only_anchor':'SU-000401-P0029'}})

packets={}
for filename in ['source-packets.jsonl','additional-source-windows.jsonl']:
    for row in map(json.loads,(C/filename).read_text('utf-8-sig').splitlines()):
        anchor=row['paragraph_id']
        if anchor in packets:
            check('duplicate packet unchanged '+anchor,packets[anchor]['zh_critical']==row['zh_critical'])
        packets[anchor]=row
needed_anchors = set(packets) | {u['anchor'] for u in uses}
snapshot={r['paragraph_id']:r for r in map(json.loads,(AY/'build/inputs/paragraphs.jsonl').read_text('utf-8-sig').splitlines()) if r['paragraph_id'] in needed_anchors}
check('direct source paragraphs',len(packets)==692)
for anchor,row in packets.items():
    check('source paragraph '+anchor,row['zh_critical']==snapshot[anchor]['zh_critical'] and row['critical_sha256']==snapshot[anchor]['critical_sha256'] and digest(row['zh_critical'].encode())==row['critical_sha256'])
for i,u in enumerate(uses,2):
    source=snapshot[u['anchor']]
    check('use anchor span '+str(i),source['critical_sha256']==u['paragraph_sha256'] and source['zh_critical'][int(u['start']):int(u['end'])]==u['surface'])
check('all non-inherited uses directly read',all(u['anchor'] in packets for u in uses if u['disposition']!='inherited-other-referent'))
check('all overrides directly read',all(u['anchor'] in packets for u in overrides))
inherited=table(P/'inherited-use-map.tsv'); ay_map={r['anchor']:r for r in table(AY/'use-map.tsv')}
check('800 exact inherited AY rows',len(inherited)==800 and all(r==ay_map[r['anchor']] for r in inherited))
linked=[u for u in uses if u['inherited_reading_task_id']]
check('1067 inherited references',len(linked)==1067 and all(u['inherited_reading_task_id']==ay_map[u['anchor']]['chinese_reading_task_id'] and u['inherited_judgment_ref']==ay_map[u['anchor']]['literary_judgment_refs'] and u['inherited_reference_base']==AY.relative_to(ROOT).as_posix() for u in linked))
units={r['source_unit_id']:r for r in map(json.loads,(AY/'build/inputs/source-units.jsonl').read_text('utf-8-sig').splitlines())}
for row in table(P/'heading-dispositions.tsv'):
    anchor=row['anchor'].split('#')[0]
    check('heading '+anchor,any(x['P_Chinese']==units[anchor]['heading_critical'] for x in small_rows if x['anchor']==row['anchor']))
check('647 actual heading', units['SU-000647']['heading_critical']=='第662章 谋玉')
with (JOB/'read-evidence.jsonl').open('w',encoding='utf-8',newline='\n') as stream:
    for n,anchor in enumerate(sorted(packets),1):
        row=packets[anchor]
        stream.write(json.dumps({'display_index':n,'anchor':anchor,'paragraph_sha256':row['critical_sha256'],
            'source_line':row['source_line'],'reading_task_id':A_ID,
            'mode':'direct complete-paragraph read with corresponding P/C naming routes and overrides; duplicate windows count once',
            'recovery_note':'Initial display truncation in 51-93 recovered by dedicated read 50:94' if 51<=n<=93 else ''},ensure_ascii=False)+'\n')

counts=collections.Counter(u['A_disposition'] for u in use_rows)
check('terminal route split',sum('bounded-new-P-C-A-required' in u['A_disposition'] for u in use_rows)==5 and sum(u['P_disposition']=='inherited-other-referent' for u in use_rows)==522)
dump('adoption-index.json',{'adjudicator_task_id':A_ID,'kind':'literary-ruling-index-not-formal-subject',
    'input_files':{n:{'path':(P/n).relative_to(ROOT).as_posix(),'sha256':sha(P/n)} for n in ['producer.md','choices.tsv','use-review.md','use-map.tsv','use-overrides.tsv','supplemental-uses.tsv','heading-dispositions.tsv','n2-sources.md']},
    'indexes':{'46_choices':'item-adjudication.tsv','1239_routes':'use-adjudication.tsv','102_constructions':'construction-adjudication.tsv','5_supplements_5_headings':'supplement-heading-adjudication.tsv','exact_exclusions':'field-holds.json'},
    'route_counts':dict(counts),'no_C_replacement_bytes_adopted':True,
    'receipt_topology':'Current DN P -> DT C -> this A only. Existing accepted chains inherited at exact versions. Required local changes begin a new bounded P/C/A chain; do not add another A to DT C.',
    'formal_subject':None,'future_receipt':None,'PROJECT_acceptance':False})
qa={'adjudicator_task_id':A_ID,'purpose':'Read-only identity/hash/span/linkage/index verification; no literary judgment automation and no formal pipeline execution',
    'mechanical_failures':[], 'checks':checks,'checks_passed':len(checks),
    'documented_policy_drift':drift,'scope_counts':{'choices':46,'use_routes':1239,'overrides':102,'supplements':5,'headings':5,'direct_unique_paragraphs':692,'inherited_map_rows':800,'inherited_field_spans':1067},
    'literary_ruling':'adjudication.md and explicit A indexes; mechanical checks do not confer acceptance',
    'formal_tables_modified':False,'host_files_modified':False}
dump('qa.json',qa)
print(json.dumps({'draft_indexes_written':True,'checks_passed':len(checks),'known_policy_drifts':len(drift),'route_counts':dict(counts)},ensure_ascii=False))
