"""Assemble this C's local evidence artifacts; refuse to alter a frozen handoff."""
from pathlib import Path
import csv
import hashlib
import json

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-brush-actor-final-producer-20261011-dj/job-01'
OLD_P = ROOT / 'build/cli-construction/m3-artifacts-five-resume-20261011-de/job-01'
OLD_C = ROOT / 'build/cli-construction/m3-artifacts-five-resumed-counter-20261011-df/job-01'
C_ID = '01a12964-d510-7e51-94fa-e5b8f88e2f01'

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def lock(path):
    data = path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=digest(data), bytes=len(data))

def save(name, value):
    path = JOB / name
    assert path.parent == JOB and not path.exists(), name
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def row(path, key, value):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f, delimiter='\t') if r[key] == value]
    assert len(rows) == 1
    return rows[0]

if __name__ == '__main__':
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen; no reassembly permitted.'
    ph = load(P / 'handoff-locks.json')
    pp = load(P / 'proposed-local-repair.json')
    op = load(OLD_P / 'proposed-local-repair.json')
    oc = load(OLD_C / 'delta-dispositions.json')
    prior = next(x for x in op['item_note_changes'] if x['item_id'] == 'NOM-001663')
    current = pp['field_overrides'][0]
    identities = []
    for directory in [JOB, P, OLD_P, OLD_C]:
        with (directory / 'stdout.jsonl').open('rb') as f:
            raw = f.readline()
        event = json.loads(raw.decode('utf-8-sig'))
        assert event['type'] == 'thread.started'
        identities.append(dict(path=(directory/'stdout.jsonl').relative_to(ROOT).as_posix(), line=1,
                               event=event, first_line_sha256=digest(raw), whole_log_frozen=False))
    assert identities[0]['event']['thread_id'] == C_ID
    inputs = []
    for entry in ph['input_locks'] + ph['outputs']:
        record = lock(ROOT / entry['path'])
        record.update(declared_sha256=entry['sha256'], declared_bytes=entry['bytes'])
        record['comparison'] = 'match' if record['sha256'] == entry['sha256'] and record['bytes'] == entry['bytes'] else 'authorized-governance-update'
        if record['comparison'] != 'match':
            assert entry['path'] == 'AGENTS.md'
            assert record['sha256'] == 'B4B7989FB8779EFD3008A0B6DFD43093FEB78C8E7F6A5B01F3CF648EC6D4DB8E'
            record['reason'] = '本份用户明确：10/11仅改授权分工，不作为源文或文学证据漂移；旧锁保留。'
        inputs.append(record)
    inputs.append(lock(P / 'handoff-locks.json'))
    oh, ch = load(OLD_P / 'handoff-locks.json'), load(OLD_C / 'handoff-locks.json')
    for directory, manifest, names in [(OLD_P, oh, ['producer.md']), (OLD_C, ch, ['delta-dispositions.json'])]:
        for entry in manifest['outputs']:
            if entry['path'] in names:
                record = lock(directory / entry['path'])
                assert record['sha256'] == entry['sha256'] and record['bytes'] == entry['bytes']
                inputs.append(record)
    for entry in oh['input_locks']:
        if entry['name'] in ['m2_snapshot', 'forms_tsv', 'origins_tsv']:
            record = lock(ROOT / entry['path'])
            assert record['sha256'] == entry['sha256'] and record['bytes'] == entry['bytes']
            inputs.append(record)
    inputs.append(lock(ROOT / 'data/governance/schema.md'))
    save('input-locks.json', dict(schema_version=1, task_id=C_ID, role='counter-reviewer', input_locks=inputs,
         identity_evidence=identities, root_task_id='01a0b8cd-4168-7bb2-a7fd-afa33b150d85',
         dependency_depth='新P直接锁及旧P/C中本字段的直接载体；不递归重审历史。'))

    substitutions = [
        ('D01', 'P0047–0055写他扔出同一支笔、王林及许立国追笔',
         'P0047–0055写矮小老者扔出同一支笔；P0050–0051是许立国绕上黑刀、随黑刀追笔并被黑刀带入虚无，P0052是王林施展大挪移追向矮小老者',
         ['SU-000608-P0047','SU-000608-P0050','SU-000608-P0051','SU-000608-P0052','SU-000608-P0053','SU-000608-P0054'],
         '追笔执行者为许立国及黑刀；王林追老者。放出刀剑、会意与亲身追逐不是同一动作。'),
        ('D02', '许立国于SU-000610-P0005–0006追回并交给王林；',
         'SU-000610-P0005许立国持笔随黑刀返回；P0006王林将笔拿在手中。',
         ['SU-000610-P0005','SU-000610-P0006'],
         '许立国持笔返回报功，王林虚空一抓拿取；分别表述符合直接叙述。'),
        ('D03', 'P0031老者自报黄玉，P0033–0034称仙笔等物得自废弃洞府。',
         'P0031老者自报名黄玉，P0032–0035在P0029王林施展天魔音后回答仙笔等物得自废弃洞府。',
         ['SU-000610-P0029','SU-000610-P0031','SU-000610-P0032','SU-000610-P0033','SU-000610-P0034','SU-000610-P0035'],
         '天魔音条件、身份自报、洞府问答及仙笔指称均有直接依据，不改为无条件来历。'),
        ('D04', 'P0031–0035则是王林以天魔音令其回答时给出的身份与取得地点。',
         '其后问答见SU-000610-P0031–0035（610章，并非SU-000608-P0031–0035），条件见P0029王林施展天魔音。',
         ['SU-000608-P0012']+[f'SU-000608-P{n:04d}' for n in range(31,36)]+['SU-000610-P0029']+[f'SU-000610-P{n:04d}' for n in range(31,36)],
         '608同号段非问答；显式定位610及P29，608P12的自称仍独立保留。'),
        ('D05', '黄玉取得、王林追回、', '黄玉取得、许立国追回及王林拿取、',
         ['SU-000608-P0050','SU-000608-P0051','SU-000608-P0052','SU-000610-P0005','SU-000610-P0006'],
         '同步消除不确定性概括中的错误执行者，不增转手史。')
    ]
    rebuilt = prior['new_value']
    deltas = []
    for ident, before, after, basis, reason in substitutions:
        assert rebuilt.count(before) == 1, ident
        rebuilt = rebuilt.replace(before, after, 1)
        deltas.append(dict(delta_id=ident, before=before, after=after, basis=basis,
                           disposition='recommend-current-bytes', reason=reason))
    assert rebuilt == current['new_value']
    old_c_item = next(x for x in oc['item_note_dispositions'] if x['item_id']=='NOM-001663')
    assert old_c_item['reviewed_payload'] == prior
    carriers = [
        dict(carrier='ZHOR-005733', path='data/nomenclature/chinese-origins.tsv',
             reviewed_current_row=row(ROOT/'data/nomenclature/chinese-origins.tsv','claim_id','ZHOR-005733'),
             disposition='inherit-root-bounded-disposition-no-row-change',
             reason='保原行、2026-08-28及RCP-20260828-0658；不再支持符文造笔，当前解释由最终notes及611P1承担，不新增claim。'),
        dict(carrier='FORM-000124', path='data/nomenclature/forms.tsv',
             reviewed_current_row=row(ROOT/'data/nomenclature/forms.tsv','form_id','FORM-000124'),
             disposition='inherit-root-bounded-disposition-no-row-change',
             reason='608P55同一场景竞争表面；relation_type=other原样保留，不扩为自由别名。')
    ]
    save('delta-dispositions.json', dict(schema_version=1, artifact_type='single-field-independent-chinese-counter-review',
         task_id=C_ID, role='counter-reviewer', status='completed', producer_task_id=pp['producer_task_id'],
         reviewed_producer=lock(P/'producer.md'), reviewed_payload_file=lock(P/'proposed-local-repair.json'),
         reviewed_payload=current, prior_locked_payload=prior, field='NOM-001663.notes',
         recommendation='recommend-current-locked-bytes', previous_finding='C-F01及同次章号消歧已在受审字节解决',
         note_deltas=deltas, exact_substitutions_exhaust_all_note_changes=True,
         supporting_field_dispositions=[
             dict(field='old_value',disposition='matches-current-formal-notes',reason='安装前提以items.tsv现行值为准，不误作旧P未安装new_value。'),
             dict(field='basis',disposition='recommend-bounded-current-basis',reason='23个直接返修锚；其余已成立分析从指定旧链继承，不削弱其证据。'),
             dict(field='rationale',disposition='recommend-current-bytes',reason='动作、问答章号、重复概括及不新造claim的解释与实际字节相符。')],
         retained_scope='青霜父亲自述/王林推断、两处来源声源、611以笔点化、608局部同物、1164交付及1249未告均保原有效文字。',
         direct_carrier_dispositions=carriers, new_findings=[], claim_changes=[],
         other_four_notes_and_two_successors='根已裁；本C不重审或分叉链', adjudicator_task_id=None,
         formal_acceptance='not-claimed', project_gate_run=False))

    groups = [
        (608,8,16,'持笔画符与仙界随身物自称'),(608,31,35,'排除608同号段为问答'),
        (608,47,55,'弃笔、两组追逐与锁神笔局部同物'),(610,5,6,'持笔返回及王林拿取'),
        (610,28,36,'身份提问、天魔音、黄玉自报及洞府问答'),(610,56,56,'青霜父亲自述'),
        (611,1,1,'以笔点化的工具位置与受事省略'),(611,11,12,'王林推断父亲身份'),
        (1164,40,48,'留笔及李倩梅拿取'),(1249,31,31,'重伤取回及未告王林')]
    ids={f'SU-{su:06d}-P{p:04d}' for su,lo,hi,_ in groups for p in range(lo,hi+1)}
    critical=(ROOT/'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines()
    paragraphs=[]
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            obj=json.loads(line)
            if obj['paragraph_id'] in ids:
                text=critical[obj['source_line']]
                assert text==obj['zh_critical'] and digest(text.encode('utf-8'))==obj['critical_sha256']
                paragraphs.append(dict(paragraph_id=obj['paragraph_id'], generated_critical_line=obj['source_line']+1,
                                       critical_sha256=obj['critical_sha256'], text=text))
    assert len(paragraphs)==len(ids)==48
    save('source-read-scope.json',dict(schema_version=1, task_id=C_ID, source_text=lock(ROOT/'build/zh-critical.txt'),
         paragraph_manifest=lock(ROOT/'build/manifests/paragraphs.jsonl'),
         direct_read_groups=[dict(source_unit_id=f'SU-{su:06d}',start=lo,end=hi,purpose=purpose) for su,lo,hi,purpose in groups],
         unique_paragraph_count=48, paragraphs=paragraphs, producer_direct_paragraphs_included=23,
         direct_carriers_fully_read=['ZHOR-005733','FORM-000124'],
         unchanged_610P14_P27='沿旧P/C及根裁定原样继承；本C未重读，不计入48段。',
         full_book_reread=False, complete_holding_history_review=False, new_external_sources=0, english_candidates=0,
         reading_limit='旧C全文读到的其他四notes/两claim结论仅作已裁边界；未重审采用。'))
    print('Assembled input locks, exact delta dispositions and 48 source paragraphs; not frozen yet.')
