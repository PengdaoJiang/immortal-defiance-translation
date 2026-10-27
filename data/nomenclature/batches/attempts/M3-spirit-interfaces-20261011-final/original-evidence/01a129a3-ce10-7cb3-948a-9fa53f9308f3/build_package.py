"""Local serialization/byte checks only. Does not edit any repository input."""
import argparse
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
TASK = '01a129a3-ce10-7cb3-948a-9fa53f9308f3'
ATT = 'data/nomenclature/batches/attempts/'
CLI = 'build/cli-construction/'

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def filehash(path):
    return digest(path.read_bytes())

def dump(name, obj):
    path = JOB / name
    assert path.parent == JOB
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

INPUTS = {
 'agents': ('AGENTS.md', '全文；当前授权'),
 'receipt_contract': ('data/governance/schema.md', '身份与三任务链；无正式收据写入'),
 'critical': ('build/zh-critical.txt', '字节锁；正文实读由段表窗口提供'),
 'paragraphs': ('build/manifests/paragraphs.jsonl', 'source-windows.jsonl所列必要窗；宽查询仅导航'),
 'items': ('data/nomenclature/items.tsv', '只读NOM-001246完整行，证明当前notes不含仙妃来历错误'),
 'm2': ('data/editorial/m2-chinese-nomenclature-snapshot.json', '仅版本锁；继承原M2责任，不重读快照'),
 'cultural_A': (ATT+'M3-cultural-20261011-complete/adjudication.md', '全文定位；实质消费元神节与U4边界'),
 'BZ_P': (ATT+'M3-cultural-20261011-complete/P-BZ-producer.md', '33—53行魂神肉身及元神跨包提案'),
 'BZ_uses': (ATT+'M3-cultural-20261011-complete/P-BZ-use-decisions.md', '702、753—756、778、825、904、1260、1457、1620及对应接口段；不冒全文重读'),
 'BZ_sources': (ATT+'M3-cultural-20261011-complete/P-BZ-n2-sources.md', '1—15行NEW-YUAN/NEW-SEP-REL；继承2026-10-07实际访问'),
 'CU_inputs': (ATT+'M3-cultural-20261011-complete/P-CU-input-locks.json', '只核已用BZ稿链接'),
 'DD_uses': (ATT+'M3-cultural-20261011-complete/C-DD-use-review.md', '全文已显示；本案实质U4'),
 'DD_sources': (ATT+'M3-cultural-20261011-complete/C-DD-external-review.md', 'E2及构件限度；继承2026-10-11实际访问'),
 'DD_lock': (ATT+'M3-cultural-20261011-complete/C-DD-handoff-locks.json', '已用C稿绑定'),
 'species_A': (ATT+'M3-species-20261007-complete/adjudication.md', '全文；106项的条件采用、元神接口保留'),
 'species_local_A': (ATT+'M3-species-20261007-local-final/adjudication.md', '全文；范围不覆盖本案631元神组合'),
 'species_zh_A': (ATT+'M3-species-20261007-chinese-local/adjudication.md', '全文；无本案源窗改字'),
 'ji_A': (ATT+'M3-ji-20261007-chinese-final/adjudication.md', '全文；2314末次后继，不波及631'),
 'species_AC': (CLI+'m3-materials-species-complete-producer-20261007-ac/job-02/species-production.md', '有效177、185行及相关导航定位；两精确op载体'),
 'species_AY': (CLI+'m3-resume-natural-producers-20261007-ay/job-04/species-production.md', '相关词定位与后继优先排查，不宣称全文阅读'),
 'species_choices': (CLI+'m3-resume-natural-producers-20261007-ay/job-04/naming-decisions-final.md', '唯一消费方式与对本案未覆盖的确认'),
 'species_base_choices': (ATT+'M3-species-20261007-complete/decisions-inherited.md', 'NOM-000631完整行及相邻灵/雷兽区别'),
 'species_C': (ATT+'M3-species-20261007-complete/item-review.md', 'NOM-000631逐项意见'),
 'species_C_main': (ATT+'M3-species-20261007-complete/counter-review.md', '本案词定位；不冒整包C重审'),
 'species_C_forms': (ATT+'M3-species-20261007-complete/form-review.md', '本案成员定位，无相关新增FORM操作'),
 'species_lock': (CLI+'m3-resume-natural-producers-20261007-ay/job-04/handoff-locks.json', '已用P字节绑定'),
 'species_C_lock': (CLI+'m3-species-persons-counters-20261007-bh/job-01/handoff-locks.json', 'C身份/绑定'),
 'abilities_A': (ATT+'M3-abilities-20261007-complete/adjudication.md', '全文；神识不等元神及R1/R2'),
 'abilities_local_A': (ATT+'M3-abilities-20261007-local-final/adjudication.md', '全文；Shift/两处灵识保留，不恢复旧值'),
 'abilities_AY': (CLI+'m3-resume-natural-producers-20261007-ay/job-05/producer.md', '消费顺序、29行实际覆盖'),
 'abilities_AF': (CLI+'m3-abilities-formations-complete-producer-20261007-af/job-01/producer.md', '257、460、680、688等直接相关段；其它primal spirit命中不在本派单'),
 'abilities_C': (CLI+'m3-ready-independent-counters-20261007-bf/job-02/counter-review.md', '相关意识/元神及实读限度'),
 'abilities_C_uses': (CLI+'m3-ready-independent-counters-20261007-bf/job-02/use-review.md', '意识365及ayL901—1080普通融天地不自动挂2293'),
 'abilities_C_items': (CLI+'m3-ready-independent-counters-20261007-bf/job-02/item-review.md', 'NOM-002293逐项意见'),
 'abilities_C_forms': (CLI+'m3-ready-independent-counters-20261007-bf/job-02/form-review.md', '相关成员定位'),
 'abilities_lock': (CLI+'m3-resume-natural-producers-20261007-ay/job-05/handoff-locks.json', '已用P绑定'),
 'abilities_C_lock': (CLI+'m3-ready-independent-counters-20261007-bf/job-02/handoff-locks.json', '已用C绑定'),
 'artifacts_A': (ATT+'M3-artifacts-20261007-complete/adjudication.md', '直接责任、有效前十批/AY、8/10/13/14/U1及中文接口'),
 'artifacts_local_A': (ATT+'M3-artifacts-20261007-local-final/adjudication.md', '全文；1107/2309优先，不波及本案四行'),
 'counterwalker_A': (ATT+'M3-counterwalker-20261011-local-final/adjudication.md', '全文；3004/3003和局部span优先，不重放旧整行'),
 'artifacts_zh_partial_A': (ATT+'M3-artifacts-20261011-chinese-partial/adjudication.md', '全文定位采用四notes/二后继和1663返修；不覆盖1246'),
 'artifacts_zh_remaining_A': (ATT+'M3-artifacts-20261011-chinese-remaining/adjudication.md', '全文定位六采用/两待后继/七挂接；不扩大未知'),
 'brush_A': (ATT+'M3-brush-20261011-chinese-final/adjudication.md', '全文；只1663末次notes，不恢复DE/CJ旧句'),
 'artifacts_W': (CLI+'m3-three-natural-packages-producer-20261007-w/job-03/artifact-naming.md', '第十批619/632与人灯用法；不消费废弃第十一批'),
 'artifacts_AY': (CLI+'m3-resume-natural-producers-20261007-ay/job-03/artifact-naming.md', '87/107/136/179/304/334及相应剑/环/晶段'),
 'artifacts_C': (CLI+'m3-three-local-and-artifacts-counters-20261007-br/job-04/review.md', '第十/十二/十三/十五组相关意见及U1'),
 'artifacts_C_sources': (CLI+'m3-three-local-and-artifacts-counters-20261007-br/job-04/n2-review.md', 'ART-AY-EN-YUANSHEN；无新网页访问'),
 'artifacts_C_forms': (CLI+'m3-three-local-and-artifacts-counters-20261007-br/job-04/forms-review.md', '四对象成员定位，无本案形式改动'),
 'artifacts_lock': (CLI+'m3-resume-natural-producers-20261007-ay/job-03/handoff-locks.json', '已用P绑定'),
 'artifacts_C_lock': (CLI+'m3-three-local-and-artifacts-counters-20261007-br/job-04/handoff-locks.json', '已用C绑定'),
}

EXPECTED = {
 'm2': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
 'CU_inputs': '225720D24204B2529A11A2F6BD60924A202209C33E06CD1A6437A050943B83E1',
 'BZ_P': '16596B0CB965E5DC203183CBB178064FB729C4FE20CE4A480D69A80D00E2AAD9',
 'BZ_uses': '9FD09E47B3944C5E8ADE80B95B073A8CD84864362771A6B4E5F3D1D146DADC9D',
 'BZ_sources': '1239E1F9BAE95F61368465C6120F9B900F732B940EA107D4E6532FD2AEC714AD',
 'critical': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
 'paragraphs': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
 'cultural_A': '0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3',
 'DD_uses': '3E4F3180D557975684D17EAE9B33DB21EAEC4A7FD53B7800605D15F1F25A6461',
 'DD_sources': 'EC8950E3F04A0619F5A2C0DF4232C57224776DFAB2F687C52213BE103BE5A4E9',
 'species_AC': '0675DAA0D930A61DE68C9A5A44572EE26EA183FA0EECF186445315A24001674A',
 'species_AY': '255F004B32CFEE16D723A1C519B2563B5FA4DAC5A4479F22C7F098F5AF9A32E7',
 'species_choices': 'F900FFF6F16BAD9AB62E6704F70FDA6BA412D1BD3E40E478A51DF4BBFF9958E8',
 'abilities_AY': 'FF1676B5E246CAF82DBC198D16F3F83872D0CBC91B3CF613ED7DE26B7D984186',
 'abilities_AF': 'F35FCD4EBC0F38B5C35CC8CBA3C3E227B3B21CFF455596BAB977A848B81F2412',
 'abilities_C': '6E5D2D9776D1986E026CF0F469D5087AB011DA038962D7A03C0779698920809E',
 'abilities_C_uses': 'BEC7E7E59F88A13FF4894DA81B160786C3545B97EE6677F2EC8A7A7FA13A66D2',
 'artifacts_W': 'E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7',
 'artifacts_AY': '5340299ABAFFC96D408DBE7A81149DBD263840F7388CC7208210BC7E0FEC53F6',
 'artifacts_C': '5F771756D05415414F04FC8072FC966793EEDC9B5033C5284966037DA9D3A72C',
 'artifacts_C_sources': '17BCA6357AB27132E13C265A39D8AFA67BCC027A3D87FC512BE3CA405B4DC09B',
}

# These seven literal choices are authored literary decisions; this script only locates them.
CHANGES = [
 ('S1','species_AC',177,'his essence-spirit in the form of a primordial thunder dragon','his original spirit in the form of a primordial thunder dragon','NOM-000631 / NOM-000221','702:46-48','元神根替换；primordial仍只修饰太古雷龙，身神分开。'),
 ('S2','species_AC',185,'his primordial-thunder-dragon essence-spirit','his original spirit, now a primordial thunder dragon','NOM-000631 / NOM-000221','753:34-35;754:56-58;755:1-40','解开重叠前置复合，保既已彻底化龙及消散重聚；now是当地状态，不是新获另一元神。'),
 ('F1','abilities_AY',29,'his primal spirit','his original spirit','NOM-000221 / NOM-002293 interface','756:3-8;775:59-63;777:36-54;778:1-26;788:53-64','只更换明确元神宾语槽；天地、肉身、元力及借体施事原结构保留。'),
 ('H1','artifacts_W',632,'their primordial spirits','their original spirits','NOM-001633','1457:51-55;1460:3-5','尸体之油与诸人的元神相融；保复数their、尸油、头上火与记忆层。'),
 ('H2','artifacts_W',632,'primordial spirit仅元神具体接口未独立接受','original spirit母根沿文化A；本完整构式仍待独立C/A','NOM-001633','1457:55-55','仅更新本P后继预览的根词与接口状态说明；不回写旧稿，不标accepted。'),
 ('R1','artifacts_AY',179,'仙妃眉心抽出的金环与王林操控','天劫裂缝飞出的金环封住王林，后被王林收服','NOM-001246','1619:46-47;1620:11-37;1621:17-40','实际来源与受事错误会使元神组合错挂女性；只修旧P位说明，正式中文notes原已正确。'),
 ('R2','artifacts_AY',179,'had sealed her body, original spirit, and soul','had sealed his body, original spirit, and soul','NOM-001246','1620:22-34','his指王林；保had sealed和身神魂三并列，不动器名。'),
]

UNCHANGED = [
 ('I1','species_base_choices',34,'primordial thunder dragon','NOM-000631','同字节继承主名；primitive/original不得替换此primordial。'),
 ('I2','artifacts_AY',136,'Original-Spirit Swords','NOM-002972','同字节主名；单数Original-Spirit Sword与本地the swords保留，不固化成Four。'),
 ('I3','artifacts_AY',136,'These were only projections of his Original-Spirit Swords.','NOM-002972','完整组合同字节；only、his及projections均必留。'),
 ('I4','artifacts_AY',334,'Original-Spirit Crystal','NOM-002534','同字节主名；the与当地the crystal/crystal保留。'),
 ('I5','artifacts_AY',334,'“The Rain Realm\'s sovereign hall. The Original-Spirit Crystal. Qing Shuang\'s blood.”','NOM-002534','原完整试句同字节作本接口预览；仅负责元神构件，不借此再裁地名/人物总根。'),
 ('I6','artifacts_AY',179,'Life-Sealing Ring','NOM-001246','主名同字节；本行仅R1/R2新值，其余已裁结构保留。'),
 ('I7','artifacts_W',632,'human lamps','NOM-001633','主名小写同字节，a human lamp/the human lamps及their green flames继承。'),
 ('I8','artifacts_W',632,'In the vision, the human lamps burned on.','NOM-001633','完整组合同字节；保记忆所见，不声称当下又过数万年。'),
 ('I9','abilities_AF',460,'Dao-merging with Heaven and Earth；merge one\'s Dao with heaven and earth','NOM-002293','同字节继承，not yet fully及当地声源仍有效；不是本案改名。'),
 ('I10','abilities_AY',29,'merge with heaven and earth / his body /','NOM-000221 interface','同字节继承该前缀和原语法；末槽独立按F1，不继承旧primal spirit，不能改回world替整个已裁结构。'),
]

def build():
    assert not (JOB/'handoff-locks.json').exists(), 'Already frozen; no rewriting'
    event = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event == {'type':'thread.started','thread_id':TASK}
    records = []
    texts = {}
    for key,(rel,scope) in INPUTS.items():
        p = ROOT/rel
        h = filehash(p)
        if key in EXPECTED:
            assert h == EXPECTED[key], (key,h,EXPECTED[key])
        records.append({'key':key,'path':rel,'sha256':h,'bytes':p.stat().st_size,'actual_access_scope':scope,'dispatch_or_A_expected_sha256':EXPECTED.get(key)})
        if p.suffix == '.md':
            texts[key] = p.read_text(encoding='utf-8-sig').splitlines()
    dump('input-locks.json',{'producer_task_id':TASK,'identity_event':event,'status':'read-only-input-binding','inputs':records})
    bykey = {r['key']:r for r in records}
    ops=[]
    previews={}
    for op,key,num,old,new,item,anchors,why in CHANGES:
        line=texts[key][num-1]
        assert line.count(old)==1,(op,line.count(old))
        raw=(ROOT/INPUTS[key][0]).read_bytes()
        rawline=raw.splitlines(keepends=True)[num-1]
        prefix=sum(map(len,raw.splitlines(keepends=True)[:num-1]))
        offset=rawline.index(old.encode('utf-8'))
        ops.append({'op_id':op,'type':'replace-exact-span-in-effective-literary-carrier','item_interface':item,'source_path':INPUTS[key][0],'source_sha256':bykey[key]['sha256'],'line_1based':num,'source_line_sha256_utf8_no_eol':digest(line.encode('utf-8')),'source_line_exact':line,'old':old,'new':new,'span_start_utf8_byte_0based':prefix+offset,'span_end_utf8_byte_0based':prefix+offset+len(old.encode('utf-8')),'zh_anchor_windows':anchors,'reason':why,'installation':'proposal-only; do not edit locked source carrier; compose only this span into the future effective representation'})
        previews.setdefault((key,num),{'before':line,'after':line,'ops':[]})
        previews[key,num]['after']=previews[key,num]['after'].replace(old,new,1)
        previews[key,num]['ops'].append(op)
    inheritance=[]
    for ident,key,num,value,item,why in UNCHANGED:
        line=texts[key][num-1]
        assert value in line,(ident,num)
        inheritance.append({'id':ident,'item_interface':item,'source_path':INPUTS[key][0],'source_sha256':bykey[key]['sha256'],'line_1based':num,'inherited_span':value,'disposition':why,'operation':None})
    dump('precise-deltas.json',{'producer_task_id':TASK,'stage':'M3','status':'completed-proposal-awaiting-distinct-C-and-A','formal_id_allocations':[],'operations':ops,'same_byte_or_structural_inheritance':inheritance})
    view=['# 有效组合预览\n','以下相关句和器名行仅供审阅。实际合并只能消费 precise-deltas.json 的局部 span，不能按整行覆盖他包后继。JSON中的source_line_exact只是锁定旧载体的定位守卫，不将周围旧工作值、待补标记或阅读进度复活为有效结论。旧稿字节不改。H2仅澄清后继状态，R1/R2为新发现的局部指代修复；其余为根词接续。\n']
    for (key,num),p in previews.items():
        shown=p['after']
        if key=='species_AC' and num==177:
            shown=shown[shown.index('702P46–48'):].split('。',1)[0]+'。'
        elif key=='species_AC' and num==185:
            shown=shown[shown.index('753–755'):].split('。',1)[0]+'。'
        elif key=='abilities_AY' and num==29:
            shown=shown.split('。',1)[0]+'。'
        view += [f'## {" / ".join(p["ops"])} — {INPUTS[key][0]}:{num}\n',f'来源 SHA-256：`{bykey[key]["sha256"]}`\n',shown+'\n']
    view += ['## 同字节的完整器名构式\n']
    for key,num in [('artifacts_AY',136),('artifacts_AY',334)]:
        view += [f'{INPUTS[key][0]}:{num}；SHA-256 `{bykey[key]["sha256"]}`\n',texts[key][num-1]+'\n']
    view += ['## 本次完整命名槽\n','- S1: **his original spirit in the form of a primordial thunder dragon**\n- S2: **his original spirit, now a primordial thunder dragon**\n- F1: **merge with heaven and earth / his body / his original spirit**（斜线是旧P的主语槽导航，实际句法/声源见use-decisions.md）\n- R1/R2: **The Life-Sealing Ring had sealed his body, original spirit, and soul.**（his=王林）\n- H1: **“Human lamps…” Their corpse-fat, mingled with their original spirits, fed the flames above their heads.**\n- I2/I3: **Original-Spirit Swords / These were only projections of his Original-Spirit Swords.**\n- I4/I5: **Original-Spirit Crystal / “The Rain Realm\'s sovereign hall. The Original-Spirit Crystal. Qing Shuang\'s blood.”**\n']
    (JOB/'effective-previews.md').write_text('\n'.join(view),encoding='utf-8')
    rows=[json.loads(s) for s in (JOB/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    units=defaultdict(list)
    for r in rows: units[r['source_unit_id']].append(r['ordinal'])
    ranges=[]
    for unit,nums in sorted(units.items()):
        first=last=nums[0]
        for n in nums[1:]+[None]:
            if n is not None and n==last+1: last=n;continue
            ranges.append(f'{unit}:P{first:04d}—P{last:04d}')
            if n is not None:first=last=n
    (JOB/'reading-scope.md').write_text('# 本P实际窗口与继承\n\n2026-10-11，本地证据 SRC-LOCAL-CRITICAL，任务 '+TASK+'。\n\nsource-windows.jsonl列出本人完整显示并实读的'+str(len(rows))+'个不同正文段。宽搜索曾截断；不将那些截断结果记作读毕，正式范围只按下列已分批完整显示的窗口。数字仅为可复现索引，不是文学质量证明。未重新通读三包或全书，旧P/C全量阅读与外访仍归其本人。\n\n'+'\n'.join('- '+r for r in ranges)+'\n\n输入文学文件的实际访问范围见input-locks.json；锁整个文件仅为精确版本绑定，不意味着全文已重读。\n',encoding='utf-8')
    print(json.dumps({'inputs':len(records),'operations':len(ops),'inheritance_records':len(inheritance),'source_paragraphs':len(rows),'known_locks_verified':len(EXPECTED)},ensure_ascii=False))

def check():
    manifest=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    data=json.loads((JOB/'precise-deltas.json').read_text(encoding='utf-8'))
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event['type']=='thread.started' and event['thread_id']==TASK
    for r in manifest['inputs']:
        assert filehash(ROOT/r['path'])==r['sha256'],r['path']
        if r['key'] in EXPECTED: assert r['sha256']==EXPECTED[r['key']]
    for op in data['operations']:
        raw=(ROOT/op['source_path']).read_bytes()
        assert raw[op['span_start_utf8_byte_0based']:op['span_end_utf8_byte_0based']].decode('utf-8')==op['old'],op['op_id']
        assert op['source_line_exact'].count(op['old'])==1
        assert op['old']!=op['new']
    for r in data['same_byte_or_structural_inheritance']:
        line=(ROOT/r['source_path']).read_text(encoding='utf-8-sig').splitlines()[r['line_1based']-1]
        assert r['inherited_span'] in line
        assert r['operation'] is None
    allrows={r['paragraph_id']:r for r in map(json.loads,(ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines())}
    rows=[json.loads(s) for s in (JOB/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(rows)==len({r['paragraph_id'] for r in rows})
    for r in rows:
        assert allrows[r['paragraph_id']]==r
        assert digest(r['zh_critical'].encode('utf-8'))==r['critical_sha256']
    for op in data['operations']:
        for window in op['zh_anchor_windows'].split(';'):
            u,span=window.split(':');a,b=map(int,span.split('-'))
            ids={r['paragraph_id'] for r in rows}
            for n in range(a,b+1):assert f'SU-{int(u):06d}-P{n:04d}' in ids,(op['op_id'],u,n)
    # Scope-only guards, not semantic judgments.
    assert len(data['operations'])==7
    assert [o['new'] for o in data['operations'] if o['op_id']=='R2']==['had sealed his body, original spirit, and soul']
    assert 'primordial thunder dragon' in data['operations'][0]['new']
    assert 'primordial thunder dragon' in data['operations'][1]['new']
    assert not data['formal_id_allocations']
    return {'status':'passed-limited-mechanical-checks','producer_task_id':TASK,'input_hashes_checked':len(manifest['inputs']),'dispatch_A_or_accepted_lock_hashes_checked':len(EXPECTED),'literal_span_operations_checked':len(data['operations']),'nonmutation_inheritance_records_checked':len(data['same_byte_or_structural_inheritance']),'source_paragraphs_exact':len(rows),'identity':'own first thread.started matched','limits':'Not literary C/A, not standard final-table QA, no source rebuild or formal installation; root/meaning/referent decisions are authored in producer.md and use-decisions.md.'}

def freeze():
    assert not (JOB/'handoff-locks.json').exists(),'Already frozen'
    result=check()
    dump('qa.json',result)
    names=['producer.md','use-decisions.md','effective-previews.md','precise-deltas.json','input-locks.json','source-windows.jsonl','reading-scope.md','qa.json','read_local.py','build_package.py']
    outputs=[{'path':(JOB/name).relative_to(ROOT).as_posix(),'sha256':filehash(JOB/name),'bytes':(JOB/name).stat().st_size} for name in names]
    dump('handoff-locks.json',{'status':'frozen-completed-limited-producer-not-accepted','producer_task_id':TASK,'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event_type':'thread.started','thread_id':TASK,'note':'Host maintained append-only log; whole live log deliberately not hash-locked.'},'frozen_at_utc':datetime.now(timezone.utc).isoformat(),'stage':'M3','scope':'Cultural U4 actual species702/753, abilities756–788, artifacts2972/2534/1246/1633 interface only','inputs_manifest_sha256':filehash(JOB/'input-locks.json'),'payload_sha256':filehash(JOB/'precise-deltas.json'),'outputs':outputs,'read_order':['producer.md','use-decisions.md','precise-deltas.json','effective-previews.md','reading-scope.md','qa.json'],'next':'Host dispatches another real bilingual counter-reviewer, then an eligible distinct adjudicator. This P stops on handoff. No formal merge/receipt/ID or source change authorized here.'})
    print(json.dumps({'handoff_sha256':filehash(JOB/'handoff-locks.json'),'qa':result},ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['build','check','freeze'])
    mode=parser.parse_args().mode
    if mode=='build':build()
    elif mode=='check':print(json.dumps(check(),ensure_ascii=False))
    else:freeze()
