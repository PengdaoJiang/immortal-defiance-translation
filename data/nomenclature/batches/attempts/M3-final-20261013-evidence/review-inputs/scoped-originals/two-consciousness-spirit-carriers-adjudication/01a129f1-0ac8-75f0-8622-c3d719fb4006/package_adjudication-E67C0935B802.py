"""Bounded local A packaging and byte/anchor checks; no source transformation.

prepare writes only this job's unfrozen manifests; check is read-only;
freeze locks the confirmed A drafts and stops. Literary judgments are in the
readable A artifacts, not inferred by this script. No official pipeline writes.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-two-consciousness-spirit-carriers-20261011-ef/job-01'
C = ROOT / 'build/cli-construction/m3-last-local-counter-adjudication-20261011-ei/job-01'
EC = ROOT / 'build/cli-construction/m3-spirit-three-packages-adjudication-20261011-ec/job-01'
ARCHIVE = ROOT / 'data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final'
TASK = '01a129f1-0ac8-75f0-8622-c3d719fb4006'
PTASK = '01a129d6-3dfb-7d53-9d82-fbc0efb51cf4'
CTASK = '01a129e3-2ce7-7082-b412-d27908597417'
WINDOWS = [(1477,45,60),(1478,1,60),(1627,20,29),(1628,1,46),(1629,1,50),(1630,1,10)]
EXPECTED = {
    (P, 'handoff-locks.json'): 'D7E59392C5EED90FDFCF993AEE61750E4CC4952178E7D0552472F0B5FCC68413',
    (P, 'producer.md'): '5A38D41AE9BC30CD286992EC4C75915101EED35CCC1D67CB1573CCE1B7774C3A',
    (P, 'precise-deltas.json'): '4B013086980C2D3E7368DE30471FE83CC0F1DAA9D620AF81FD30DFF5CB51E51B',
    (P, 'output-locks.json'): '3A220CD8CAF5CE3400083DAE5F6E5E78D69EFEDA1E29BDB22498BD3FE43323EF',
    (C, 'handoff-locks.json'): '41A5FC92AC03C040DB8B9ECDB5697199A329D5DC1E9FCB30129E4EFDA3D86E4A',
    (C, 'review.md'): 'CA85ED0573CB607EDBE7A99E8829BBEA4CB5AD7FA295954C8EA92D72F5B30025',
    (C, 'operation-reviews.json'): '14854E8497F78503C2128E5E5613A8662359B367261936F5E6577FC765B9327E',
    (C, 'output-locks.json'): '94330C72E0D3325220A7C3349F59F5862AB5333663A31AA69263F0CBBFE76022',
}

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def relative(p):
    return p.relative_to(ROOT).as_posix()

def record(p):
    b = p.read_bytes()
    return dict(path=relative(p), sha256=sha(b), bytes=len(b))

def first(d):
    with (d/'stdout.jsonl').open(encoding='utf-8') as handle:
        return json.loads(handle.readline())

def write(name, value):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen; no rewriting.'
    assert Path(name).name == name and name not in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n', encoding='utf-8', newline='\n')

def identity(d):
    return {'path':relative(d/'stdout.jsonl'),'first_event':first(d),'whole_live_log_hashed':False}

def access(p):
    n = p.name
    if p.parent in (P,C):
        if n in {'producer.md','use-decisions.md','precise-deltas.json','effective-previews.json',
                 'review.md','use-review.md','operation-reviews.json','reading-scope.md','handoff.md',
                 'input-locks.json','output-locks.json','handoff-locks.json'}:
            return '本A全文实读；JSON所有字段；初次聚合截断的部分已分别完整补显。'
        if p.parent == P and n in {'read_local.py','verify_package.py'}:
            return '全文代码实读并只读运行；verify返回588项通过。'
        if n == 'source-windows.jsonl':
            return '261段机械比对；本A只从当前段表实读192段，其余69段不转署。'
        if n in {'qa.json','source-readings.json'} and p.parent == C:
            return '结构/摘要字段显示及锁、锚机械核对；不声称全文文学阅读。'
        return '只核输出锁字节；未全文实读或运行。'
    s = relative(p)
    if n == 'adjudication.md':
        return ('与build原件核同字节；文学阅读沿本A已全文读的同字节EC原件。'
                if p.parent == ARCHIVE else '全文实读，继承其确切边界与原责任，不重开整包P/C。')
    if p.parent in (EC,ARCHIVE) and n == 'adoption-index.json':
        return '仅outside_scope_interface_locations/not_a_residual全文显示；其余锁核验，沿EC已裁责任继承。'
    if s in {'AGENTS.md','data/governance/schema.md','data/editorial/m2-chinese-nomenclature-snapshot.json'}:
        return '全文实读；版本/规则/治理用途，不新裁M1/M2。'
    if s == 'build/zh-critical.txt':
        return '整文件哈希及已选段字节匹配；文学实读经同版本段表192段，不是全书。'
    if s == 'build/manifests/paragraphs.jsonl':
        return '六窗192段完整显示；其余机械扫描。详见source-readings与reading-scope。'
    if 'm3-abilities-formations-complete-producer-20261007-af' in s:
        return '实读365、397、700—704、801—809、823—829行；两旧行和精确span核字节。'
    if 'm3-resume-natural-producers-20261007-ay' in s and n == 'producer.md':
        return '实读1—15、69—95、145—159行；全文定向检索1478/1628/两旧英语均无命中。'
    if 'm3-ready-independent-counters-20261007-bf' in s and n == 'use-review.md':
        return '实读7—10、39—44、49—55行。'
    culture = {'P-CU-producer.md':'30','P-BL-producer.md':'269','P-BZ-producer.md':'39—45',
               'P-BZ-use-decisions.md':'174—183','P-BZ-n2-sources.md':'1—15',
               'C-DD-use-review.md':'35—42','C-DD-external-review.md':'17—27'}
    if n in culture:
        return '实读'+culture[n]+'行；仅必要依赖，不改原访问日期及层级。'
    return '继承输入引用，仅核字节，未声明全文阅读。'

def prepare():
    inputs = {}
    for d in (P,C):
        for manifest, field in [('input-locks.json','inputs'),('output-locks.json','outputs')]:
            for old in read(d/manifest)[field]:
                p = ROOT/old['path']
                item = record(p)
                assert item['sha256'] == old['sha256'] and item['bytes'] == old['bytes']
                inputs[item['path']] = {**item,'actual_access_scope':access(p)}
        for name in ['input-locks.json','output-locks.json','handoff-locks.json']:
            p = d/name
            inputs[relative(p)] = {**record(p),'actual_access_scope':access(p)}
    for name in ['adjudication.md','adoption-index.json']:
        assert (ARCHIVE/name).read_bytes() == (EC/name).read_bytes()
        p = ARCHIVE/name
        inputs[relative(p)] = {**record(p),'actual_access_scope':access(p)}
    write('input-locks.json',dict(stage='M3',role='adjudicator',adjudicator_task_id=TASK,
        producer_task_id=PTASK,counter_reviewer_task_id=CTASK,context_policy='full-context',
        identity_sources={'A':identity(JOB),'P':identity(P),'C':identity(C)},
        current_entry='仅消费宿主摘入现行节；未重新读取页面或历史。',
        inputs=list(inputs.values()), formal_receipt_or_future_subject=False))
    chosen = []
    critical = (ROOT/'build/zh-critical.txt').read_bytes()
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            d = json.loads(line)
            if any(d['source_unit_id']==f'SU-{u:06}' and lo<=d['ordinal']<=hi for u,lo,hi in WINDOWS):
                b = d['zh_critical'].encode('utf-8')
                assert sha(b)==d['critical_sha256'] and b in critical
                chosen.append({'paragraph_id':d['paragraph_id'],'critical_sha256':d['critical_sha256']})
    write('source-readings.json',dict(adjudicator_task_id=TASK,source=record(ROOT/'build/zh-critical.txt'),
        paragraph_manifest=record(ROOT/'build/manifests/paragraphs.jsonl'),windows=WINDOWS,paragraphs=chosen,
        literary_read_count=len(chosen),producer_other_diagnostic_paragraphs_not_claimed_read=69,
        limits='仅登记本A已完整显示的192段；段哈希不替文学理解。'))
    payload = read(P/'precise-deltas.json')
    counter = read(C/'operation-reviews.json')
    adopted = []
    for op, cop in zip(payload['operations'],counter['operations']):
        assert cop['producer_operation'] == op
        adopted.append(dict(op_id=op['op_id'],disposition='adopt-exact-reviewed-span',
            producer_operation=op,counter_opinion=cop['counter_opinion'],
            counter_replacement=cop['counter_proposed_replacement'],
            counter_operation_pointer='/operations/'+str(len(adopted)),
            use_review_ids=cop['use_review_ids'],reason='adjudication.md及use-adjudication.md对应C/U段',
            A_new_english=False,installation_scope='仅此operation.old/new；source_line_exact与预览只作上下文。'))
    exclusions = [
        dict(id='X1',disposition='inherit-no-new-operation',target='NOM-000216 sea of consciousness',reason='识海根沿文化原链；仅为两构式地点接口。'),
        dict(id='X2',disposition='inherit-no-new-operation',target='同链consciousness/awareness、162P63灵识、707P38灵识',reason='写全两处不回退已裁短式或局部灵识。'),
        dict(id='X3',disposition='inherit-unchanged-original-responsibility',target='力量完整/局部、文化完整、EC七span/十继承、Shift等',reason='无新字节；EC outside_scope未预采本案。'),
        dict(id='X4',disposition='exclude-from-substitution',**payload['exclusions'][0],other_exclusions=['元力','元气','仙力','魂','神念','历史比较引用']),
        dict(id='X5',disposition='adopt-existing-local-limits',target='不同属主和损毁程度',reason='不从当地构式建立全书神识元神恒等或互斥。'),
        dict(id='X6',disposition='exclude-new-work',target='新外源、中文notes、FORM、源修、未来D9A4、整行预览回放',reason='仅两已受审span；维持当前版本及原访问日期。'),
    ]
    write('adoption-index.json',dict(stage='M3',role='adjudicator',adjudicator_task_id=TASK,
        producer_task_id=PTASK,counter_reviewer_task_id=CTASK,context_policy='full-context',
        local_literary_disposition='adopt-both-exact-reviewed-spans-and-all-existing-limits',
        producer_payload=record(P/'precise-deltas.json'),direct_counter_review=record(C/'review.md'),
        counter_operation_reviews=record(C/'operation-reviews.json'),adopted_operations=adopted,
        binding_reviewed_files=[record(P/'producer.md'),record(P/'use-decisions.md'),record(P/'effective-previews.json'),
                                record(C/'review.md'),record(C/'use-review.md')],
        use_dispositions=[dict(id=f'U{i:02}',disposition='adopt-existing-P-and-C-limits',reason_file='use-adjudication.md') for i in range(1,20)],
        inheritance=counter['inheritance'],EC_archive_adjudication=record(ARCHIVE/'adjudication.md'),
        EC_archive_index=record(ARCHIVE/'adoption-index.json'),
        exclusions_and_inheritance=exclusions,rejected_operations=[],rework_required=[],A_generated_replacements=[],
        historical_status_note='所嵌P操作的Proposal only是原交稿历史；A采用另列，不回写P。',
        official_installation=False,formal_receipt_or_future_subject=False,M3_PROJECT_acceptance=False))

def verify():
    checks = []
    def check(label, condition):
        checks.append({'check':label,'pass':bool(condition)})
        assert condition, label
    check('permitted exact job',JOB==ROOT/'build/cli-construction/m3-two-consciousness-spirit-adjudication-20261011-ek/job-01')
    for d,task in [(JOB,TASK),(P,PTASK),(C,CTASK)]:
        check('first thread identity '+task,first(d)=={'type':'thread.started','thread_id':task})
    check('three distinct real identities',len({TASK,PTASK,CTASK})==3)
    for (d,n),h in EXPECTED.items():
        check('dispatch hash '+relative(d/n),sha((d/n).read_bytes())==h)
    for d,count in [(P,13),(C,9)]:
        out=read(d/'output-locks.json'); hand=read(d/'handoff-locks.json')
        check('frozen output manifest '+relative(d),hand['frozen'] and hand['output_locks_sha256']==sha((d/'output-locks.json').read_bytes()) and len(out['outputs'])==count)
        check('input manifest binding '+relative(d),hand['input_locks_sha256']==sha((d/'input-locks.json').read_bytes()))
        for field,items in [('output',out['outputs']),('input',read(d/'input-locks.json')['inputs'])]:
            for v in items:
                check(field+' '+v['path'],record(ROOT/v['path'])=={k:v[k] for k in ['path','sha256','bytes']})
    own=read(JOB/'input-locks.json')
    for v in own['inputs']:
        check('A input '+v['path'],record(ROOT/v['path'])=={k:v[k] for k in ['path','sha256','bytes']})
    check('A input identity',own['adjudicator_task_id']==TASK and own['identity_sources']['A']==identity(JOB))
    for n in ['adjudication.md','adoption-index.json']:
        check('EC archived original bytes '+n,(ARCHIVE/n).read_bytes()==(EC/n).read_bytes())
    payload=read(P/'precise-deltas.json'); counter=read(C/'operation-reviews.json'); index=read(JOB/'adoption-index.json')
    preview=read(P/'effective-previews.json')
    check('exact two adopted IDs',[a['op_id'] for a in index['adopted_operations']]==['C1','C2'])
    check('direct C binding',index['direct_counter_review']==record(C/'review.md'))
    check('exact reviewed payload',index['producer_payload']==record(P/'precise-deltas.json'))
    af=(ROOT/payload['operations'][0]['source_path']).read_bytes()
    for i,(op,co,ad) in enumerate(zip(payload['operations'],counter['operations'],index['adopted_operations'])):
        check(op['op_id']+' complete P/C/A operation identical',op==co['producer_operation']==ad['producer_operation'])
        lo,hi=op['span_start_utf8_byte_0based'],op['span_end_utf8_byte_0based']
        check(op['op_id']+' unique byte span',af[lo:hi]==op['old'].encode() and af.count(op['old'].encode())==1)
        oldline=af.decode().splitlines()[op['line_1based']-1]
        check(op['op_id']+' full carrier identity',sha(af)==op['source_sha256'] and oldline==op['source_line_exact'] and sha(oldline.encode())==op['source_line_sha256_utf8_no_eol'])
        check(op['op_id']+' matching reviewed previews',co['producer_effective_line_preview']==preview['previews'][i] and co['producer_construction_preview']==preview['construction_previews'][i])
        check(op['op_id']+' C support no replacement',co['counter_proposed_replacement'] is None and not co['rework_requested'] and ad['counter_opinion']==co['counter_opinion'])
        check(op['op_id']+' preview is exact span only',preview['previews'][i]['effective_line_preview']==oldline.replace(op['old'],op['new'],1))
        check(op['op_id']+' new English adopted only from P',op['new_english'] in op['new'] and not ad['A_new_english'])
    intervals=sorted((o['span_start_utf8_byte_0based'],o['span_end_utf8_byte_0based'],o) for o in payload['operations'])
    check('two nonoverlapping spans',intervals[0][1]<=intervals[1][0])
    after=af
    for lo,hi,o in reversed(intervals):
        after=after[:lo]+o['new'].encode()+after[hi:]
    restored=after
    for o in payload['operations']:
        restored=restored.replace(o['new'].encode(),o['old'].encode(),1)
    check('only exact spans composed reversibly in memory',restored==af)
    check('AF704 unchanged',after.decode().splitlines()[703]==af.decode().splitlines()[703] and 'primal spiritual power' in af.decode().splitlines()[703])
    ay=ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05/producer.md'
    check('AY four precise searches absent',all(x not in ay.read_text(encoding='utf-8') for x in ['1478','1628']+[o['old_english'] for o in payload['operations']]))
    readings=read(JOB/'source-readings.json')
    anchors={d['paragraph_id']:d['critical_sha256'] for d in readings['paragraphs']}
    check('192 actual readings',len(anchors)==192==readings['literary_read_count'])
    c_anchors={d['paragraph_id']:d['critical_sha256'] for d in read(C/'source-readings.json')['paragraphs']}
    check('C source anchors identical',anchors==c_anchors)
    seen=set()
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            d=json.loads(line); pid=d['paragraph_id']
            if pid in anchors:
                check('A source anchor '+pid,anchors[pid]==d['critical_sha256']==sha(d['zh_critical'].encode()))
                seen.add(pid)
    check('all actual A anchors resolved',seen==set(anchors))
    check('all operation anchors actually read',all(set(o['zh_anchor_ids'])<=seen for o in payload['operations']))
    check('nineteen use dispositions',[x['id'] for x in index['use_dispositions']]==[f'U{i:02}' for i in range(1,20)])
    use=(JOB/'use-adjudication.md').read_text(encoding='utf-8')
    check('all uses readable',all(f'| U{i:02}；' in use for i in range(1,20)))
    check('all six boundaries readable',all(f'| X{i} |' in use for i in range(1,7)))
    check('inherit EC seven plus ten unchanged',index['inheritance']==counter['inheritance'] and index['inheritance']['preserved_accepted_interfaces']==payload['preserved_accepted_interfaces'])
    check('no true rework/new English/rejections',index['rework_required']==index['A_generated_replacements']==index['rejected_operations']==[])
    check('no formal installation/receipt/PROJECT',not index['official_installation'] and not index['formal_receipt_or_future_subject'] and not index['M3_PROJECT_acceptance'])
    snapshot=read(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    check('current source and snapshot binding',snapshot['source_critical_sha256']==readings['source']['sha256'] and snapshot['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C')
    for name in ['adjudication.md','use-adjudication.md','reading-scope.md','handoff.md']:
        text=(JOB/name).read_text(encoding='utf-8')
        check('readable A identity '+name,TASK in text and len(text)>100)
        check('no future subject '+name,'subject_sha256:' not in text)
    return dict(stage='M3',adjudicator_task_id=TASK,kind='bounded-A-byte-and-anchor-check',
        checked_at_utc=datetime.now(timezone.utc).isoformat(timespec='seconds'),passed=True,
        check_count=len(checks),checks=checks,
        earlier_readonly_P_verification={'script':record(P/'verify_package.py'),'passed':True,'check_count':588},
        limits='本A有限机械核对，不是另派机械审者或文学自动验收；未运行正式全表QA/合并，不预签未来subject。')

def freeze():
    assert not (JOB/'handoff-locks.json').exists(), 'Already frozen.'
    result=verify()
    write('qa.json',result)
    stamp=datetime.now(timezone.utc).isoformat(timespec='seconds')
    names=['adjudication.md','use-adjudication.md','adoption-index.json','reading-scope.md',
           'source-readings.json','input-locks.json','qa.json','handoff.md','package_adjudication.py']
    outputs=[record(JOB/n) for n in names]
    write('output-locks.json',dict(adjudicator_task_id=TASK,frozen_at_utc=stamp,outputs=outputs,
        excluded='宿主文件、非自引用的本清单及其外层handoff。'))
    for v in outputs:
        assert record(ROOT/v['path'])==v
    hand=dict(stage='M3',role='adjudicator',adjudicator_task_id=TASK,producer_task_id=PTASK,
        counter_reviewer_task_id=CTASK,context_policy='full-context',identity_source=identity(JOB),
        state='local-independent-adjudication-completed-frozen',frozen=True,frozen_at_utc=stamp,
        disposition='adopt-C1-C2-exact-reviewed-spans-with-all-existing-P-C-limits',
        producer_handoff=record(P/'handoff-locks.json'),producer_payload=record(P/'precise-deltas.json'),
        counter_handoff=record(C/'handoff-locks.json'),direct_counter_review=record(C/'review.md'),
        input_locks=record(JOB/'input-locks.json'),output_locks=record(JOB/'output-locks.json'),
        input_locks_sha256=sha((JOB/'input-locks.json').read_bytes()),
        output_locks_path=relative(JOB/'output-locks.json'),
        output_locks_sha256=sha((JOB/'output-locks.json').read_bytes()),
        adjudication=record(JOB/'adjudication.md'),adoption_index=record(JOB/'adoption-index.json'),
        rework_required=[],A_generated_replacements=[],formal_receipt_or_future_subject=False,
        official_installation=False,M3_PROJECT_acceptance=False,
        literary_confirmation='本人已全文读有效锁定P/C，独立裁定两span及十九用途；确认本A准确成稿，机器不代文学判断。',
        next='主任务核版本/范围/接口后原署归档并受控合并；不重复整包A，不重署或分叉旧链。',stop_after_freeze=True)
    write('handoff-locks.json',hand)
    print(json.dumps({'frozen':True,'adjudication':hand['adjudication'],'adoption_index':hand['adoption_index'],
        'handoff_locks':record(JOB/'handoff-locks.json'),'output_locks':hand['output_locks'],
        'passed':True,'check_count':result['check_count'],'output_count':len(outputs)},ensure_ascii=False,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['prepare','check','freeze'])
    mode=parser.parse_args().mode
    if mode=='prepare':
        prepare()
        result=verify()
        write('qa.json',result)
        print(json.dumps({'prepared':True,'passed':True,'check_count':result['check_count']},ensure_ascii=False))
    elif mode=='check':
        result=verify()
        print(json.dumps({'passed':True,'check_count':result['check_count']},ensure_ascii=False))
    else:
        freeze()
