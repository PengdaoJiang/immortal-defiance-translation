"""Build a four-anchor proposal overlay; never install or rewrite an input.

Only this directory is writable. Literary strings below are authored by the
current producer, not inferred by this script. Run once while unfrozen;
--verify is read-only and is the only mode allowed after handoff-locks exists.
"""
from pathlib import Path
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = Path('.')
JOB = HERE.relative_to(ROOT).as_posix()
P = 'build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01'
C = 'build/cli-construction/m3-three-new-local-counters-20261011-dt/job-01'
A = 'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-01'
PARAS = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl'
TASK = '01a129cd-cb95-7520-9c80-fdb5029140d2'
RANGES = {401: [(17,31)], 402: [(1,12)], 666: [(40,54)], 667: [(43,61)],
          670: [(21,25),(39,42)], 672: [(45,49)], 1802: [(49,57)], 1803: [(1,12)]}
EXPECTED = {
 A+'/handoff-locks.json': '6630343417228AD96729298C37BF8A5284CB5DEC7C13C343FE2BE7CB9C26E460',
 A+'/adjudication.md': '556C6708258D14399FDE547328855D4F26CC558C057AABDEFDAF9761F7A03BBC',
 A+'/successor-instructions.md': '48DE7A2454863ED6C402CF3EEFE85440B3DF71E4C9655AA27B63EDB6C3B19095',
 P+'/handoff-locks.json': 'A847902E2FF6E40E3630542FF108BBE2312C4B319A979C0AEBA73A260A4B698B',
 C+'/handoff-locks.json': '1DA2ACBCDE8D02DD75407111D085F379CDD9080E11C8D965AA929BD833392299',
 'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
 PARAS: '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
 'data/editorial/m2-chinese-nomenclature-snapshot.json': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
}

def digest(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(rel):
    return (ROOT/rel).read_text(encoding='utf-8')

def obj(rel):
    return json.loads(read(rel))

def write(name, value):
    target = HERE/name
    assert target.resolve().parent == HERE
    assert name not in {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
    assert not (HERE/'handoff-locks.json').exists(), 'Frozen; use --verify'
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, indent=2)+'\n'
    target.write_bytes(value.encode('utf-8'))

def tsv(rows):
    out = io.StringIO(newline='')
    w = csv.DictWriter(out, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    return out.getvalue()

def rows(rel):
    return list(csv.DictReader(io.StringIO(read(rel)), delimiter='\t'))

def metadata(rel, scope):
    b = (ROOT/rel).read_bytes()
    return {'path':rel,'sha256':digest(b),'bytes':len(b),'consumed_scope':scope}

def verify():
    checks = []
    for x in obj(JOB+'/input-locks.json')['inputs']:
        assert digest((ROOT/x['path']).read_bytes()) == x['sha256'], x['path']
    checks.append('all locked direct input bytes unchanged')
    for base in (P,C,A):
        for x in obj(base+'/handoff-locks.json')['outputs']:
            assert digest((ROOT/base/x['path']).read_bytes()) == x['sha256'], x['path']
    checks.append('all original DN/DT/DZ handoff output hashes match')
    identity = obj(JOB+'/identity-evidence.json')
    with (HERE/'stdout.jsonl').open(encoding='utf-8') as f:
        first = json.loads(f.readline())
    assert first == identity['event'] and first['thread_id'] == TASK and first['type'] == 'thread.started'
    assert TASK not in {obj(P+'/handoff-locks.json')['producer_task_id'],
                        obj(C+'/handoff-locks.json')['counter_reviewer_task_id'],
                        obj(A+'/handoff-locks.json')['adjudicator_task_id']}
    checks.append('identity bound to current first thread.started, distinct from prior P/C/A')
    delta = obj(JOB+'/precise-delta.json')
    units = obj(JOB+'/construction-units.json')['units']
    window = [json.loads(l) for l in read(JOB+'/source-windows.jsonl').splitlines()]
    assert len(window)==96 and len({x['paragraph_id'] for x in window})==96
    pmap = {x['paragraph_id']: x for x in window}
    critical = read('build/zh-critical.txt')
    for x in window:
        assert digest(x['zh_critical'].encode('utf-8')) == x['critical_sha256']
        assert x['zh_critical'] in critical
    checks.append('96 complete source paragraphs retain exact hashes and occur in locked generated critical text')
    assert len(units)==4 and len({u['anchor'] for u in units})==4
    assert sorted(line for u in units for line in u['P_use_map_lines']) == [309,310,313,370,739]
    base_map=rows(P+'/use-map.tsv')
    for u in units:
        x=pmap[u['anchor']]
        assert x['zh_critical'][u['unit_start']:u['unit_end']] == u['chinese_unit']
        assert u['paragraph_sha256']==x['critical_sha256']
        for n in u['P_use_map_lines']:
            r=base_map[n-2]
            assert r['anchor']==u['anchor']
            assert r['paragraph_sha256']==x['critical_sha256']
            assert x['zh_critical'][int(r['start']):int(r['end'])]==r['surface']
    checks.append('four construction units cover exactly five original spans with exact character anchors')
    byfile={}
    for op in delta['operations']:
        byfile.setdefault(op['path'],[]).append(op)
        assert digest((ROOT/op['path']).read_bytes())==op['file_sha256']
    projected={}
    for path,ops in byfile.items():
        raw=(ROOT/path).read_bytes()
        replacements=[]; additions=[]
        for op in ops:
            if op['kind']=='append-override-row':
                additions.append(op['new_line'])
            else:
                old=op['old_line'].encode('utf-8'); new=op['new_line'].encode('utf-8')
                assert raw.count(old)==1,op['id']
                lo,hi=op['utf8_byte_start'],op['utf8_byte_end']
                assert raw[lo:hi]==old
                assert raw.splitlines()[op['line']-1]==old
                replacements.append((lo,hi,new))
        for left,right in zip(sorted(replacements),sorted(replacements)[1:]):
            assert left[1]<=right[0]
        for lo,hi,new in sorted(replacements,reverse=True):raw=raw[:lo]+new+raw[hi:]
        newline=b'\r\n' if b'\r\n' in raw else b'\n'
        for l in additions:
            assert raw.endswith(newline)
            raw += l.encode('utf-8')+newline
        projected[path]=raw.decode('utf-8').splitlines()
    for path,expect in ((P+'/use-review.md',{21,25,58}),(P+'/use-map.tsv',{309,310,313,370,739}),(P+'/use-overrides.tsv',{41})):
        old=read(path).splitlines();new=projected[path]
        actual={i for i,(x,y) in enumerate(zip(old,new),1) if x!=y}
        assert actual==expect,(path,actual)
        assert len(new)==len(old)+(3 if path.endswith('/use-overrides.tsv') else 0)
    checks.append('in-memory only: exactly three use-review lines, five use-map rows and one existing override changed; three local overrides appended')
    old=rows(P+'/use-map.tsv')
    new=list(csv.DictReader(io.StringIO('\n'.join(projected[P+'/use-map.tsv'])),delimiter='\t'))
    assert len(old)==len(new)==1239
    for i,(x,y) in enumerate(zip(old,new),2):
        if i not in {309,310,313,370,739}: assert x==y
        else:
            assert {k for k in x if x[k]!=y[k]}=={'construction_and_limits','anchor_specific_priority','local_note'}
            assert x['english_name_fragment']==y['english_name_fragment']
            assert x['new_english_producer_task_id']==y['new_english_producer_task_id']
    checks.append('1234 other use-map rows unchanged; five adopted names and original name-author identities preserved')
    overrides=rows(JOB+'/use-overrides.tsv')
    assert len(overrides)==4
    for u in units:
        rr=next(x for x in overrides if x['anchor']==u['anchor'])
        assert rr['english_construction']==u['english_unit'] and rr['limits']==u['limits']
        assert u['english_unit'] in read(JOB+'/use-review.md')
        assert u['english_unit'] in read(JOB+'/producer.md')
        mdop=next(o for o in delta['operations'] if o['id']==u['use_review_operation'])
        assert u['english_unit'] in mdop['new_line']
    checks.append('four exact English units synchronized across producer, explanation, override and old/new delta')
    assert projected[P+'/use-overrides.tsv'][30]==read(P+'/use-overrides.tsv').splitlines()[30]
    assert projected[P+'/use-map.tsv'][310]==read(P+'/use-map.tsv').splitlines()[310]
    assert all(projected[P+'/use-map.tsv'][i-1]==read(P+'/use-map.tsv').splitlines()[i-1] for i in (371,616,619))
    checks.append('401P29, same-sentence Qian use, and both adopted F03 uses remain exact')
    for rel in ('use-review.md','use-overrides.tsv','use-map.tsv'):
        assert digest((ROOT/P/rel).read_bytes())==next(x['sha256'] for x in obj(JOB+'/input-locks.json')['inputs'] if x['path']==P+'/'+rel)
    checks.append('projection was never written over any original file')
    if (HERE/'handoff-locks.json').exists():
        h=obj(JOB+'/handoff-locks.json')
        for x in h['outputs']:
            assert digest((HERE/x['path']).read_bytes())==x['sha256'],x['path']
        assert digest((HERE/'output-locks.json').read_bytes())==h['output_manifest']['sha256']
        for x in obj(JOB+'/output-locks.json')['outputs']:
            assert digest((HERE/x['path']).read_bytes())==x['sha256'],x['path']
        checks.append('all frozen output and handoff hashes match')
    return {'producer_task_id':TASK,'status':'mechanical-checks-passed-not-independent-review',
            'checks':checks,'unique_paragraphs_read':96,'anchors':4,'spans':5,
            'literary_acceptance':False,'formal_merge_performed':False,
            'limits':'Hashes, identity, exact anchors and overlay isolation only. Meaning, voice and the bounded singular-address choice remain for independent C/A.'}

def build():
    assert not (HERE/'handoff-locks.json').exists()
    for rel,h in EXPECTED.items():assert digest((ROOT/rel).read_bytes())==h,rel
    with (HERE/'stdout.jsonl').open('rb') as f: event_bytes=f.readline()
    event=json.loads(event_bytes)
    assert event=={'type':'thread.started','thread_id':TASK}
    write('identity-evidence.json',{'producer_task_id':TASK,'source':JOB+'/stdout.jsonl',
        'source_selector':'first line / first thread.started; no environment or owner ID',
        'event':event,'event_line_sha256':digest(event_bytes),'event_line_utf8':event_bytes.decode('utf-8'),
        'whole_mutable_log_not_locked':True})
    selected=[]
    with (ROOT/PARAS).open(encoding='utf-8') as f:
        for l in f:
            d=json.loads(l);s=int(d['source_unit_id'].split('-')[1]);n=d['ordinal']
            if any(a<=n<=z for a,z in RANGES.get(s,[])):
                selected.append({k:d[k] for k in ('paragraph_id','source_unit_id','ordinal','source_line','zh_critical','critical_sha256','patch_ids')})
    assert len(selected)==96
    write('source-windows.jsonl',''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in selected))
    pmap={d['paragraph_id']:d for d in selected}
    specs=[
      ('F01-401P25','F01','R009','SU-000401-P0025',[309,310],
       '曾牛，你别看这豸魔道之人藏头藏尾的，但我告诉你，他们豸魔道的弟子，上辈子都是耗子',
       "Zeng Niu, those people of Zhimodao may skulk about out of sight, but let me tell you: Zhimodao's disciples were all rats in their previous lives.",
       'complete naming-bearing assertion; both name spans form one unit',
       'Dun Tian speaks to Wang Lin, addressed as Zeng Niu; those people / disciples are third-person targets. The previous-life claim is his jeering assertion, not narrator-certified reincarnation. The following account of jade taken by his master remains outside this unit and must be retained. Consume this unit once for rows 309 and 310 together.', 'UR-F01'),
      ('F01-402P11','F01','R009','SU-000402-P0011',[313],
       '你们豸魔道上辈子莫非真的都是耗子',
       'Could it be that you people of Zhimodao really were all rats in your previous lives?',
       'complete naming-bearing question',
       'Dun Tian addresses the old woman and her people, not Wang Lin. Could it be / really / all / previous lives preserve the incredulous taunt. Keep his reaction to the jade and the following questions about the remaining jade and its source; do not turn this into a bare vocative or factual species/rebirth claim.', 'UR-F01'),
      ('F02-1802P57','F02','R016','SU-001802-P0057',[739],
       '松云道不传道术',
       'the closely guarded Dao art of the Way of Pine and Cloud',
       'complete qualified noun phrase within the original interrupted recognition utterance',
       'Closely guarded qualifies protected transmission, not a zero-transmission history. Preserve Du Qing\'s recognition, shock, and statement of the school\'s place among the three strongest Dao schools designated by the Immortal Emperor across the seventy-two continents. His immediate disbelief in theft and the later 1803P5-10 alternatives remain separate thoughts; neither this phrase nor his inference certifies Wang Lin\'s permission or membership. The named art following the phrase stays on its existing route.', 'UR-F02'),
      ('F04-666P46','F04','R029','SU-000666-P0046',[370],
       '许家兄弟',
       'my good friend of the Xu clan',
       'complete familiar vocative within the paired appeal',
       'The Huan patriarch appeals in a familiar tone. Singular friend is a bounded reading of this personal address, supported by the particular elder\'s prior agreement to help in 670P23 and its continuation in 670P41/672P47; it is not a census of the clan or a claim that nobody else could respond. Good friend conveys the fraternal address without blood or sworn-brother status. Preserve the adjacent adopted my old friend of the Qian clan and the request for an important favor; no new clan relation or numerical metadata.', 'UR-F04'),
    ]
    units=[]
    for uid,f,key,anchor,lines,zh,en,kind,limits,op in specs:
        text=pmap[anchor]['zh_critical'];assert text.count(zh)==1
        start=text.index(zh)
        units.append({'unit_id':uid,'finding':f,'local_key':key,'anchor':anchor,
                      'paragraph_sha256':pmap[anchor]['critical_sha256'],'P_use_map_lines':lines,
                      'unit_start':start,'unit_end':start+len(zh),'chinese_unit':zh,
                      'english_unit':en,'unit_type':kind,'limits':limits,'use_review_operation':op,
                      'producer_task_id':TASK,'status':'proposal-requires-independent-C-A'})
    write('construction-units.json',{'producer_task_id':TASK,'stage':'M3','accepted':False,'units':units,
        'unit_boundary_policy':'Only these complete naming-bearing units are proposed. Full surrounding Chinese paragraphs are in source-windows.jsonl. This is not a paragraph translation, and context outside the unit is not deleted or retranslated.'})
    u1,u2,u3,u4=units
    overrides=[{'anchor':u['anchor'],'local_key':u['local_key'],'chinese_unit_or_context':u['chinese_unit'],
                'english_construction':u['english_unit'],'limits':u['limits']} for u in units]
    write('use-overrides.tsv',tsv(overrides))
    review='''# 四锚实际用法：有限后继说明

P `{task}`。本文件与四行 use-overrides.tsv、四个 construction-units.json 单位及五行 span-overlay.tsv 精确配套；都只是待独立 C/A 的新 P 载荷。所有行号从原 DN 表头第 1 行计。原主名作者、已裁 A 及未变的用法责任不改署。

## F01-401P25

`{e1}`

原 use-map 309/310 两个豸魔道 span 共用这个完整单位，只消费一次。遁天向王林（曾牛）说话；those people / disciples 都为他称。前半句保藏头藏尾的鄙薄，后半句保其“上辈子都是耗子”的断言语气，而事实责任仍在说话者，不能升级为旁白轮回史。随后师尊带来抢仙玉、数量近寻常宗派三倍的说明须保在原上下文，不能把本单位当成删去后句的许可。

## F01-402P11

`{e2}`

原 use-map 313。你们直指老妪及其门人；Could it be、really、all、previous lives 共同承莫非／真的／都／上辈子。这里是见到仙玉后的惊异讥问；后续被师尊拿去那么多却仍有余玉、是否另有得玉方法的两问继续有效。401P29 use-map 311／override 31 的 `you Zhimodao rats` 保持已采用值，只用于那一呼格。

## F02-1802P57

`{e3}`

原 use-map 739；原 override 41 的完整不传道术名词单位及 limits 同步替换。“closely guarded”在此指传授受到保护与限制，允许已有师承、偷学或例外获传；不指从未传出、不预置只许内部弟子的绝对制度。完整源段仍是杜青对“三道宗—不传道术—焚界古伞”的识别与失声惊惧，保其仙皇钦点／七十二洲／最强三道宗的说明。焚界古伞沿其原术名路由，本件不另命名。P57不信偷学为杜青当时心态，1803P5—10随后重新提出两种解释，其中 if the latter 仍为假说；不得认证王林获准、入门或真实背景。

## F04-666P46

`{e4}`

原 use-map 370。用 good friend 承“兄弟”作为男性熟人亲近称呼的功能；不宣布血亲或结义关系。单数只选择本次求援所呼的一位熟人的局部读法：670P23具体写一位老者“原本与幻家老祖协定”准备出援，P41承“那老者”，672P47回说许家答应未到。依据是同一援约的连续，不是“出现一人，所以全族只有一人”。本选择有局部单数承诺，须供 C 检验，绝不写进家族人口／能力／谱系字段。

同句已裁 `my old friend of the Qian clan` 原封保留，随后“幻某有要事相求”仍是幻家老祖提出要事求助。两个称呼均是其拉近关系的说法，不据语气替双方证明友谊。667对许家实际势力、东临联系的迹象，以及646门籍猜想和695迁走等已裁关系保持原限度。

## 消费

精确替换位置、原字节和新字节以 precise-delta.json 为准。三处原 use-review 说明与四锚 override 同步；五个原 span 保原主名和旧姓名设计署名，指向本件的新构式与说明。401P25的双 span 必须合成一个话语单位。F03、Qian 对象、其余 1234 路由及 101 条既有 override 不受此差分修改。此处的计数不新增文学验收范围。
'''.format(task=TASK,e1=u1['english_unit'],e2=u2['english_unit'],e3=u3['english_unit'],e4=u4['english_unit'])
    write('use-review.md',review)
    operations=[]
    def replacement(oid,path,line,newline,kind,extra=None):
        raw=(ROOT/path).read_bytes();old=raw.splitlines()[line-1]
        assert raw.count(old)==1
        op={'id':oid,'kind':kind,'path':path,'file_sha256':digest(raw),'line':line,
            'utf8_byte_start':raw.index(old),'utf8_byte_end':raw.index(old)+len(old),
            'old_line':old.decode('utf-8'),'new_line':newline}
        if extra:op.update(extra)
        operations.append(op)
    original=read(P+'/use-review.md').splitlines()
    swaps=[('UR-F01',21,'25/29/402P11 `you Zhimodao rats`仅遁天侮骂。',
             f"401P25 `{u1['english_unit']}`为遁天对曾牛谈他们，两个豸魔道span合用一次；前生断言是说话者侮骂，不认证轮回史。401P29仍`you Zhimodao rats`当面叫阵；402P11 `{u2['english_unit']}`向老妪讥问，保你们／莫非真的／上辈子及随后仙玉来历两问。"),
           ('UR-F02',25,"P57 `the Way of Pine and Cloud's untransmitted Dao art`及三大道宗地位是他的既有说明，惊恐不使一切皆无根据。",
             f"P57 `{u3['english_unit']}`指受保护的传授限制，不是从未传授；保杜青识术／惊惧、仙皇钦点的七十二洲最强三道宗说明，以及他当下不信偷学的心态，不认证王林获准或门籍。"),
           ('UR-F04',58,'666P46 `my brothers of the Xu clan`呼告；',
             f"666P46 `{u4['english_unit']}`为幻家老祖求援时的亲近呼告；以670P23特定老者的既有援约及后文承接支持本次称呼单数，不据一老者推全族人数，也不认血亲／结义，同句千家老友与要事相求不变；")]
    for oid,line,old,new in swaps:
        assert original[line-1].count(old)==1
        replacement(oid,P+'/use-review.md',line,original[line-1].replace(old,new),'replace-exact-markdown-line',
                    {'exact_old_segment':old,'exact_new_segment':new})
    base_overrides=rows(P+'/use-overrides.tsv')
    for u,row in zip(units,overrides):
        oid='OV-'+u['unit_id'];fields=list(row)
        matches=[(i,x) for i,x in enumerate(base_overrides,2) if x['anchor']==u['anchor'] and x['local_key']==u['local_key']]
        if matches:
            assert u['unit_id']=='F02-1802P57' and matches[0][0]==41
            line,oldrow=matches[0]
            replacement(oid,P+'/use-overrides.tsv',line,'\t'.join(row.values()),'replace-exact-override-row',
                        {'old':oldrow,'new':row,'columns':fields})
        else:
            operations.append({'id':oid,'kind':'append-override-row','path':P+'/use-overrides.tsv',
                'file_sha256':digest((ROOT/P/'use-overrides.tsv').read_bytes()),'absence_assertion':{'anchor':u['anchor'],'local_key':u['local_key']},
                'old':None,'new':row,'columns':fields,'new_line':'\t'.join(row.values())})
    base_map=rows(P+'/use-map.tsv');spanrows=[]
    for u in units:
        for n in u['P_use_map_lines']:
            old=base_map[n-2];new=dict(old)
            new['construction_and_limits']=JOB+'/use-review.md#'+u['unit_id'].lower()+'; '+JOB+'/producer.md'
            new['anchor_specific_priority']=JOB+'/use-overrides.tsv#'+u['anchor']
            new['local_note']=f"Bounded successor unit {u['unit_id']} by {TASK}; consume the complete English unit with its limits, once per anchor. Adopted name and original name-producer attribution retained; proposed construction requires independent C/A."
            replacement('UM-'+str(n),P+'/use-map.tsv',n,'\t'.join(new.values()),'replace-exact-use-map-row',
                        {'old':old,'new':new,'changed_fields':['construction_and_limits','anchor_specific_priority','local_note']})
            spanrows.append({'P_use_map_line':n,'anchor':old['anchor'],'start':old['start'],'end':old['end'],
               'surface':old['surface'],'paragraph_sha256':old['paragraph_sha256'],'local_key':old['local_key'],
               'adopted_name_unchanged':old['english_name_fragment'],'unit_id':u['unit_id'],
               'complete_english_unit':u['english_unit'],'consume_once_per_anchor':'true',
               'delta_operation':'UM-'+str(n),'new_construction_producer_task_id':TASK,
               'inherited_name_producer_task_id':old['new_english_producer_task_id'],'accepted':'false'})
    write('span-overlay.tsv',tsv(spanrows))
    write('precise-delta.json',{'producer_task_id':TASK,'stage':'M3','status':'proposed-not-installed',
        'base_P':P,'governing_A':A,'governing_A_handoff_sha256':EXPECTED[A+'/handoff-locks.json'],
        'scope':{'findings':['F01','F02','F04'],'anchors':4,'spans':5,'P_use_map_lines':[309,310,313,739,370]},
        'operation_policy':'Apply in memory for review only. No original DN/DT/DZ file is rewritten. After distinct new C/A, the sole final assembler may consume these exact field changes; old name responsibility and all prior unmodified adjudications remain inherited. Byte offsets are zero-based half-open UTF-8; paragraph span offsets are zero-based half-open Unicode characters.',
        'preserved':{'P_vocative_use_map_line':311,'P_vocative_override_line':31,'F03_use_map_lines':[616,619],
                     'same_sentence_Qian_use_map_line':371,'main_choice_rows':46,'other_use_map_rows':1234,
                     'existing_unchanged_override_rows':101,'supplement_and_heading_rows':10},
        'operations':operations,'accepted':False,'formal_subject_presigned':False})
    inputs=[]
    scopes={
      'AGENTS.md':'Entire current root rules read; current dispatch section supplied verbatim by host, continuation page not reopened.',
      'data/governance/schema.md':'Entire receipt and identity contract read; no receipt written.',
      JOB+'/prompt.txt':'Host-provided dispatch identity, exact governing A and bounded scope; host file read/hash only.',
      'build/zh-critical.txt':'File hash plus exact occurrence of 96 selected full critical paragraphs; no whole-book literary reread.',
      PARAS:'96 full paragraphs in declared source windows; scan for selection is mechanical, not a whole-file reading claim.',
      'data/editorial/m2-chinese-nomenclature-snapshot.json':'Current binding hash only; inherited accepted M2, no new research.',
    }
    for rel,scope in scopes.items():inputs.append(metadata(rel,scope))
    consumed={
      P:{'handoff-locks.json':'Entire lock and scope read; all output hashes verified.',
         'producer.md':'Complete relevant common constraints 1-13, R009 line26, R015/016 lines32-33, surname rule44, R029 line52, final limit80. No claim of full unrelated literary reread.',
         'use-review.md':'Common scope1-9; complete relevant R009 line21, R015/016 line25, R029 line58, same-sentence Qian interface line66. Other displayed material is not a new whole-package review.',
         'choices.tsv':'Complete R009/R016/R029 rows9/16/28.',
         'use-map.tsv':'Complete rows309/310/311/313/370/371/739; F03 616/619 only mechanical preservation.',
         'use-overrides.tsv':'Complete rows31/41; other rows hash/preservation checks only.',
         'n2-sources.md':'Entire inherited source explanation read; no new external visits or claims.',
         'input-locks.json':'Read input paths and version bindings; historical rule hash differences remain historical.'},
      C:{'handoff-locks.json':'Entire scope/locks read; all outputs hash-verified.',
         'review.md':'Entire review read, including F01/F02/F04 reasons and F03 nonmandatory advice.',
         'delta-review.json':'Entire findings read; suggestions are comparisons, not adopted payloads.',
         'source-review.md':'Entire inherited source review read; no new source inspection.',
         'item-opinions.tsv':'Complete R009/R016/R029 rows.',
         'use-dispositions.tsv':'Complete rows309/310/311/313/370/739.',
         'override-dispositions.tsv':'Complete rows31/41.',
         'additional-source-windows.jsonl':'Exact C supplement windows666P40-54/667P43-61 read in full from frozen paragraph source; source copies cross-check below.',
         'source-packets.jsonl':'Related selected paragraphs checked against frozen paragraph source; no whole-packet literary reading claim.'},
      A:{'handoff-locks.json':'Entire frozen handoff read; exact direct dispatch lock verified.',
         'adjudication.md':'Entire A read; only four-anchor successor is new work.',
         'field-holds.json':'Entire field restrictions read; exact five-span scope consumed.',
         'successor-instructions.md':'Entire direct successor instructions read.',
         'item-adjudication.tsv':'Complete R009/R016/R029 adoption rows read.',
         'read-evidence.jsonl':'Related paragraph hash selectors checked only, not credited as this producer reading 692 paragraphs.'}}
    for base,files in consumed.items():
        for n,scope in files.items():inputs.append(metadata(base+'/'+n,scope))
    # Cross-check C source copies for every selected paragraph present there.
    copied=0
    for rel in (C+'/source-packets.jsonl',C+'/additional-source-windows.jsonl'):
        for l in read(rel).splitlines():
            x=json.loads(l)
            if x['paragraph_id'] in pmap:
                y=pmap[x['paragraph_id']]
                assert x['zh_critical']==y['zh_critical'] and x['critical_sha256']==y['critical_sha256']
                copied+=1
    adjudicator_matches=0
    for l in read(A+'/read-evidence.jsonl').splitlines():
        x=json.loads(l)
        if x['anchor'] in pmap:
            assert x['paragraph_sha256']==pmap[x['anchor']]['critical_sha256']
            assert x['source_line']==pmap[x['anchor']]['source_line']
            adjudicator_matches+=1
    write('input-locks.json',{'producer_task_id':TASK,'inputs':inputs,
          'governing_chain':{'P':'01a1297d-1162-70e3-b7ba-21fb1825e04c','C':'01a129a2-1bd1-7552-8c99-f378d1f3aec5','A':'01a129b9-00ce-76c1-a92b-a0c0e08cc2da'},
          'no_upstream_identity_resigned':True,'source_copy_records_matched':copied,
          'prior_A_paragraph_selectors_matched':adjudicator_matches,
          'historical_rule_hash_policy':'Prior P/C manifests stay byte-identical; current root AGENTS and host dispatch govern this successor, not old rule-file hashes.'})
    write('read-scope.json',{'producer_task_id':TASK,'date':'2026-10-11','direct_unique_complete_paragraphs':96,
          'source':PARAS,'source_sha256':EXPECTED[PARAS],
          'windows':{str(k):v for k,v in RANGES.items()},
          'displayed_and_read_in_current_task':True,'complete_text_projection':'source-windows.jsonl',
          'critical_text_hash':EXPECTED['build/zh-critical.txt'],
          'literary_file_read_scopes':'input-locks.json / consumed_scope',
          'limits':'Do not add prior DN/DT/DZ reading counts. No rereading or rediscovery of the rest of the package or corpus.'})
    print(json.dumps({'built_units':4,'spans':5,'full_paragraphs':96,'operations':len(operations)},ensure_ascii=False))

def freeze():
    assert not (HERE/'handoff-locks.json').exists(), 'Already frozen; --verify only'
    report=verify()
    write('qa.json',report)
    names=['producer.md','construction-units.json','precise-delta.json','use-review.md',
           'use-overrides.tsv','span-overlay.tsv','source-windows.jsonl','read-scope.json',
           'identity-evidence.json','input-locks.json','qa.json','build_successor.py']
    outputs=[]
    for name in names:
        b=(HERE/name).read_bytes()
        outputs.append({'path':name,'sha256':digest(b),'bytes':len(b)})
    now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    write('output-locks.json',{'producer_task_id':TASK,'created_at':now,
          'status':'frozen-producer-proposal-not-accepted','outputs':outputs,
          'governed_local_payload':'precise-delta.json + construction-units.json + use-review.md + use-overrides.tsv + span-overlay.tsv',
          'formal_subject_presigned':False})
    b=(HERE/'output-locks.json').read_bytes()
    manifest={'path':'output-locks.json','sha256':digest(b),'bytes':len(b)}
    handoff={'producer_task_id':TASK,'role':'producer','stage':'M3',
        'identity_source':'This job stdout.jsonl first thread.started; exact event in identity-evidence.json',
        'created_at':now,'status':'frozen-producer-proposal-awaiting-independent-C-A',
        'producer_confirmation':'I confirm the exact locked wording, explanations and overlay as my literary output. Mechanical checks do not constitute counter-review or adjudication.',
        'direct_authority':{'path':A,'adjudicator_task_id':'01a129b9-00ce-76c1-a92b-a0c0e08cc2da',
            'handoff_sha256':EXPECTED[A+'/handoff-locks.json'],
            'adjudication_sha256':EXPECTED[A+'/adjudication.md'],
            'successor_instructions_sha256':EXPECTED[A+'/successor-instructions.md']},
        'input_manifest':{'path':'input-locks.json','sha256':digest((HERE/'input-locks.json').read_bytes())},
        'output_manifest':manifest,'outputs':outputs+[manifest],
        'scope':{'findings':['F01','F02','F04'],'unique_anchors':4,'spans':5,
            'P_use_map_lines':[309,310,313,739,370],'complete_source_paragraphs_read':96,
            'precise_delta_operations':12,'main_names_inherited':True,'F03_reopened':False,
            'F04_single_address_is_a_bounded_new_P_judgment_not_a_clan_population_fact':True},
        'next_required':['Main task dispatches a real independent bilingual C on these exact locked outputs and original governed context.',
            'A real eligible A, distinct from this producer and the new C, reads that locked P/C chain and records explicit dispositions.',
            'Only after the new chain adopts the actual bytes may the sole final English assembler consume the five-span overlay. Prior unmodified DZ adjudications retain original identities and versions.'],
        'assembly_notes':['309 and 310 are two name spans in one shared English utterance; consume the full unit once.',
            'Original use-review lines21/25/58 and corresponding priority fields must move together with the four local overrides.',
            'Preserve original row311/override31, Qian row371, F03 rows616/619, the 46 main-choice rows, 1234 other routes and 101 unchanged existing overrides.',
            'Do not alter source text, old P/C/A artifacts, receipts, unresolved Chinese characters, formal nomenclature or any unrelated object relationships.'],
        'accepted':False,'receipt_written':False,'formal_merge_performed':False,
        'formal_subject_presigned':False,'no_new_external_visits':True,
        'stop':'Frozen. No further edits to these outputs; M3 only. No delegation, M4/TP5, pilot, full translation or publication.'}
    write('handoff-locks.json',handoff)
    print(json.dumps({'status':handoff['status'],'producer_task_id':TASK,
          'handoff_sha256':digest((HERE/'handoff-locks.json').read_bytes()),
          'output_manifest_sha256':manifest['sha256']},ensure_ascii=False,indent=2))

if __name__=='__main__':
    if sys.argv[1:]==['--verify']:
        print(json.dumps(verify(),ensure_ascii=False,indent=2))
    elif sys.argv[1:]==['--freeze']:
        freeze()
    elif not sys.argv[1:]:
        build()
    else:
        raise SystemExit('Usage: python build_successor.py [--verify | --freeze]')
