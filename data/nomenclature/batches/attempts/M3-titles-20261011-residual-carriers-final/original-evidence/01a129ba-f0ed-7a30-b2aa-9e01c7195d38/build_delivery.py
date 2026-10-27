"""Export this P's four explicit local decisions; never apply them to inputs.

No semantic inference, standard-pipeline transformation, or formal installation.
With --verify, only read the frozen delivery and print verification results.
"""
from pathlib import Path
import hashlib
import json
import sys
from datetime import datetime, timezone

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
TASK = '01a129ba-f0ed-7a30-b2aa-9e01c7195d38'
AH = 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02'
BS = 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07'
ORG = 'data/nomenclature/batches/attempts/M3-organizations-20261007-complete'
TA = 'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final'
OA = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
OC = 'build/cli-construction/m3-organizations-counter-20261007-bm/job-01'
OW = 'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-01'
DP = 'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-01'
BX = 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02'

def digest(b):
    return hashlib.sha256(b).hexdigest().upper()

def get(path):
    return (ROOT / path).read_bytes()

def obj(path):
    return json.loads(get(path).decode('utf-8-sig'))

def out(name, value):
    target = (JOB / name).resolve()
    assert target.parent == JOB and name not in {
        'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl',
        'stderr.log', 'result.md', 'prompt.txt.tmp'
    }
    target.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))

def lock(path, purpose):
    b = get(path)
    return {'path': path, 'sha256': digest(b), 'bytes': len(b), 'purpose': purpose}

EXPECTED = {
    'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
    f'{AH}/producer.md': '4511FF606C1F70447404C362745BE24123BAC49F63520D3991898E769EA39134',
    f'{TA}/adjudication.md': '7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6',
    f'{TA}/interface-dispositions.md': 'BF83F7327DF9A939CCB3E0E2EB64687B64EB45C20507017CA12153160A401250',
    f'{ORG}/adjudication.md': 'FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16',
    f'{ORG}/producer-inherited.md': '9B3C3579AD8AE3705EFC3557B4469D5EFD66ABB9398F3FEAD26BDBAE4A239E23',
    f'{ORG}/use-review-inherited.md': '885153DAFBF2338FBEC00BFEBC6DD0BC079E17792135685A710FB1A0B77915F5',
    f'{ORG}/use-decisions-inherited.tsv': '67056E43A23480EF0867DB0EF1360668FF21A39F3FDFC04CAE1981340198F4DB',
    f'{ORG}/sources-inherited.md': '841348BCE3FC480CD5A41337964FFC5D830C21F9B620558CB0060A364E58BA7D',
    f'{ORG}/producer.md': '81072DA9948F150FD00C39D6E11B6745AB5DFF88DFE95E61FFE2C9573A01A372',
    f'{ORG}/use-review.md': '29E34003094A4E31973C931D06D82177BEA401913D250ECAE98BE63E5DA8C104',
    f'{ORG}/use-decisions.tsv': 'ABA274F2115DBDDC52BD35044CC56355CDE15FFC7428F3B8EF140D76E8EC259B',
    f'{ORG}/counter-review.md': 'C0054B4587C3DF26C602986E707F4FD2937838323C4CAAB1E2A497FA9E7F8C8F',
    f'{ORG}/group-opinions.md': '2B1C5C4849F92DB31E8D59F1A59740BA6A51CBA5F06946DC08740F53EA6E8FF6',
    f'{ORG}/item-opinions.tsv': '91308E59E2C2DBB07FB2BE035ED378B487B4E11E7B717466242DE0F3DC30AAD6',
    f'{AY}/producer.md': 'A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405',
    f'{BS}/counter-review.md': 'CBA283E759BADDD09B61EFD922B0478FE46B18DB285D93B4B9906BB5DF6C7083',
    f'{BS}/item-review.tsv': '53D368819E0EE484EFB3C3A92278588BC9D8AAAFC8850B62F28D49D3B248715A',
    f'{BS}/handoff-locks.json': '0A772BDF00AA076B5FD4E93ADAA07DD293342FF1FAC4C223C9CC575891C5D818',
    f'{OA}/handoff-locks.json': '9DF851EB73F5F78C2283EFF3BB77B82D920C97F01918EA2AB0A47140073327E8',
    f'{OC}/handoff-locks.json': '05C195232C1BAC0F301ADFDA49FD6DA206E4EBEA42C77D56D6E0FE44AB0E2BDC',
    f'{BX}/precise-delta.json': '1DE78D613E46B9AD2B5E2378BA31BCFD54615331EC2D6605BACA1B1B1A45B81A',
    'data/editorial/m2-chinese-nomenclature-snapshot.json': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
}

def checks(payload, manifest):
    first = (JOB / 'stdout.jsonl').open(encoding='utf-8').readline().rstrip('\r\n')
    identity = json.loads(first)
    assert identity == {'type': 'thread.started', 'thread_id': TASK}
    for r in manifest['locks']:
        assert digest(get(r['path'])) == r['sha256'], r['path']
    for p, h in EXPECTED.items():
        assert digest(get(p)) == h, p
    ops = payload['operations']
    assert len(ops) == 4
    for o in ops:
        data = get(o['input_path'])
        assert data[o['byte_start']:o['byte_end']] == o['old'].encode('utf-8')
        assert digest(data) == o['input_sha256']
        s = data.decode('utf-8').splitlines()[o['line'] - 1]
        assert s.count(o['old']) == 1
        assert digest(s.encode('utf-8')) == o['old_line_sha256_utf8']
    for a in ops:
        for b in ops:
            if a['id'] < b['id'] and a['input_path'] == b['input_path']:
                assert a['byte_end'] <= b['byte_start'] or b['byte_end'] <= a['byte_start']
    dpops = obj(f'{DP}/precise-payload.json')['operations']
    assert len(dpops) == 25
    for a in ops:
        for b in dpops:
            # No same carrier line at all, stronger than required span disjointness.
            assert (a['input_path'], a['line']) != (b.get('input_path'), b.get('line'))
    for c in payload['carrier_previews']:
        s = c['old_line']
        localops = sorted([o for o in ops if o['input_path'] == c['input_path'] and o['line'] == c['line']], key=lambda o: o['character_start'], reverse=True)
        for o in localops:
            s = s[:o['character_start']] + o['new'] + s[o['character_end']:]
        assert s == c['new_line']
        # Restore only the literal edited spans, to prove every complementary byte unchanged.
        restored = s
        for o in localops:
            assert restored.count(o['new']) == 1
            restored = restored.replace(o['new'], o['old'], 1)
        assert restored.encode('utf-8') == c['old_line'].encode('utf-8')
    assert payload['uses'][0]['combination'] == 'the earth-grade envoys of the Hall of the Thunder Immortals'
    assert payload['uses'][1]['combination'] == 'The Inner Precincts of the Soul-Refining School'
    assert payload['uses'][2]['combination'] == 'a few Tianji envoys of the Hall of the Thunder Immortals'
    reg = json.loads((JOB / 'source-reading-register.json').read_text(encoding='utf-8'))
    assert len(reg['paragraphs']) == 32
    assert reg['heading']['heading_critical'] == '第383章 炼魂宗内门'
    assert reg['heading']['source_unit_id'] == 'SU-000368'
    critical = get('build/zh-critical.txt').decode('utf-8')
    for r in reg['paragraphs']:
        assert r['zh_critical'] in critical
        assert digest(r['zh_critical'].encode('utf-8')) == r['critical_sha256']
    assert reg['heading']['heading_critical'] in critical
    assert reg['literal_full_surface_locators'] == {
        '地级使者': [{'paragraph_id': 'SU-000686-P0081', 'occurrences': 1}],
        '天极使者': [{'paragraph_id': 'SU-000687-P0026', 'occurrences': 1}]
    }
    return {'identity_first_thread_started': identity, 'input_locks_checked': len(manifest['locks']),
            'dispatch_and_upstream_hashes_checked': len(EXPECTED), 'precise_operations': 4,
            'carrier_lines': 3, 'affected_source_anchors': 3, 'newly_read_complete_paragraphs': 32,
            'newly_read_heading_records': 1, 'old_spans_unique_and_exact': True,
            'unmodified_carrier_bytes_identical': True, 'DP_25_operations_disjoint': True,
            'source_number_383_preserved': True, 'source_and_paragraph_hashes_match': True,
            'formal_pipeline_gate_run': False, 'formal_installation': False,
            'literary_acceptance': False,
            'limits': '本P自检；未执行独立C/A或全库审计，意义判断见producer，不由代码产生。'}

if '--verify' in sys.argv:
    handoff = json.loads((JOB / 'handoff-locks.json').read_text(encoding='utf-8'))
    for r in handoff['outputs']:
        assert digest((JOB / r['path']).read_bytes()) == r['sha256'], r['path']
    payload = json.loads((JOB / 'precise-payload.json').read_text(encoding='utf-8'))
    manifest = json.loads((JOB / 'input-locks.json').read_text(encoding='utf-8'))
    report = checks(payload, manifest)
    subject = digest((JOB / 'precise-payload.json').read_bytes())
    assert handoff['subject_sha256'] == subject
    assert f'subject_sha256: {subject}' in (JOB / 'producer.md').read_text(encoding='utf-8')
    print(json.dumps({'frozen_delivery_verified': True, 'outputs': len(handoff['outputs']), 'subject_sha256': subject, 'checks': report}, ensure_ascii=False, indent=2))
    raise SystemExit(0)

assert not (JOB / 'handoff-locks.json').exists(), 'Frozen delivery is read-only; use --verify.'
first = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8').readline())
assert first['type'] == 'thread.started' and first['thread_id'] == TASK
for p, h in EXPECTED.items():
    assert digest(get(p)) == h, p

inputs = list(EXPECTED)
inputs += ['AGENTS.md', 'data/governance/schema.md', 'build/manifests/source-units.jsonl',
           f'{TA}/input-locks.json', f'{TA}/handoff-locks.json', f'{TA}/item-adjudication.tsv',
           f'{AH}/sources.md', f'{DP}/use-notes.md', f'{DP}/source-inheritance.md',
           f'{DP}/precise-payload.json', f'{DP}/handoff-locks.json',
           f'{OW}/use-candidates.tsv', f'{OA}/use-map.tsv']
manifest = {'producer_task_id': TASK, 'stage': 'M3', 'identity_evidence': first,
            'identity_note': '仅绑定宿主首条事件；不锁正在增长的stdout全文。',
            'locks': [lock(p, 'declared local dependency; reading depth in reading-scope.md') for p in dict.fromkeys(inputs)],
            'projection_inherited_not_recomputed': 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'}
out('input-locks.json', manifest)

# These four edits are explicit decisions by the P in producer.md. No automatic name/rank routing.
decisions = [
    ('EA02-01', f'{AH}/producer.md', 410,
     'the earth-grade envoys of the Thunder Immortal Hall',
     'the earth-grade envoys of the Hall of the Thunder Immortals',
     'SU-000686-P0081', ['NOM-000693', 'NOM-000662'], '仅693完整例句中的母机构后继，主选与其它行文字不变。'),
    ('EA02-02', f'{AH}/producer.md', 238,
     'The Inner Precincts of the Soul-Refining Sect',
     'The Inner Precincts of the Soul-Refining School',
     'SU-000368#heading', ['NOM-000189'], '仅标题母机构字符串；368为源单元序号，原章号383不变。'),
    ('EA02-03', f'{ORG}/use-review-inherited.md', 462,
     '3079地级使者`an Earth-rank envoy`',
     '3079地级使者`the earth-grade envoys of the Hall of the Thunder Immortals`',
     'SU-000686-P0081', ['NOM-000693', 'NOM-000662'], '同一实际地级用法接既选职头及母机构；不固定只见过一个人。'),
    ('EA02-04', f'{ORG}/use-review-inherited.md', 462,
     '3086天极表层`a Heaven-rank envoy`仅当地等级接口，极/级不改中文；不是人居地球或神学天使。',
     '3086天极表层`a few Tianji envoys of the Hall of the Thunder Immortals`，只保天极未知细义与原数“几个”；地级沿earth-grade，天极沿Tianji，不据邻接虚构天级或完整等级表，原字不改。',
     'SU-000687-P0026', ['NOM-000695', 'NOM-000662'], '限两个当地职头说明，撤无证Heaven-rank；不改695主选。')
]
operations = []
for ident, path, n, old, new, anchor, ids, reason in decisions:
    lines = get(path).decode('utf-8').splitlines(keepends=True)
    line = lines[n-1].rstrip('\r\n')
    assert line.count(old) == 1, (ident, line)
    a = line.index(old)
    byte_start = len((''.join(lines[:n-1]) + line[:a]).encode('utf-8'))
    operations.append({'id': ident, 'input_path': path, 'input_sha256': digest(get(path)),
                       'line': n, 'character_start': a, 'character_end': a + len(old),
                       'byte_start': byte_start, 'byte_end': byte_start + len(old.encode('utf-8')),
                       'coordinate_contract': 'line 1-based; characters and UTF-8 bytes 0-based half-open; original frozen file',
                       'old_line_sha256_utf8': digest(line.encode('utf-8')), 'old': old, 'new': new,
                       'source_anchor': anchor, 'item_ids': ids, 'literary_reason': reason,
                       'application': 'proposed successor overlay only after independent C/A; never mutate this frozen input'})
carriers = []
for path, n in dict.fromkeys((o['input_path'], o['line']) for o in operations):
    old_line = get(path).decode('utf-8').splitlines()[n-1]
    new_line = old_line
    selected = sorted([o for o in operations if o['input_path'] == path and o['line'] == n], key=lambda x: x['character_start'], reverse=True)
    for o in selected:
        new_line = new_line[:o['character_start']] + o['new'] + new_line[o['character_end']:]
    carriers.append({'input_path': path, 'line': n, 'old_line': old_line, 'new_line': new_line,
                     'old_line_sha256_utf8': digest(old_line.encode('utf-8')),
                     'new_line_sha256_utf8': digest(new_line.encode('utf-8')),
                     'span_operations': sorted(o['id'] for o in selected),
                     'complement': 'Every byte outside these spans inherited unchanged; full line preview is not an installation operation.'})

windows = {368: (28,45), 686: (77,84), 687: (23,28)}
paragraphs = []
locators = {'地级使者': [], '天极使者': []}
for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
    d = json.loads(line)
    u = int(d['source_unit_id'][3:])
    if u in windows and windows[u][0] <= d['ordinal'] <= windows[u][1]:
        paragraphs.append(d)
    for term in locators:
        if term in d['zh_critical']:
            locators[term].append({'paragraph_id': d['paragraph_id'], 'occurrences': d['zh_critical'].count(term)})
heading = next(d for d in map(json.loads, (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8')) if d['source_unit_id']=='SU-000368')
reg = {'reader_task_id': TASK, 'reading_date': '2026-10-11',
       'windows': {f'SU-{k:06d}': list(v) for k,v in windows.items()},
       'paragraphs': paragraphs, 'heading': heading,
       'literal_full_surface_locators': locators,
       'limits': '32 complete paragraphs and one heading actually read; two exact-string index checks do not constitute a whole-book rank or title audit.'}
out('source-reading-register.json', reg)
source_by_id = {r['paragraph_id']:r for r in paragraphs}

uses = [
    {'anchor':'SU-000686-P0081', 'operation_ids':['EA02-01','EA02-03'],
     'item_ids':['NOM-000693','NOM-000662'], 'source_quote':'他只在雷仙殿的地级使者身上看到过',
     'combination':'the earth-grade envoys of the Hall of the Thunder Immortals',
     'inherited_head':'earth-grade envoy', 'inherited_organization':'Hall of the Thunder Immortals',
     'quantity':'未给明数；沿AH410通类复数，不新增人数、不固定单人。',
     'voice_and_condition':'雷道子经验回想与怀疑；P80口中斥冒充，心存疑。不能认证眼前人已获任命。',
     'inheritance':['AH410 main head and reasons unchanged','AH440; BS95/item159; titles A AH09/item159','organization P270; C662/G03; organization A15'],
     'exclusion':'不换算二级；不跨接内殿四等至一等。'},
    {'anchor':'SU-000368#heading', 'operation_ids':['EA02-02'], 'item_ids':['NOM-000189'],
     'source_quote':'第383章 炼魂宗内门', 'combination':'The Inner Precincts of the Soul-Refining School',
     'inherited_head':'The Inner Precincts', 'inherited_organization':'Soul-Refining School',
     'quantity':'源单元序号368；declared chapter 383；不改数。',
     'voice_and_condition':'题名内部地域焦点，正文王震解释三峰／内门三宗；不裁王震其它传闻为客观历史。',
     'inheritance':['AH238 except institution string unchanged','organization P165/238; use368; C189/G09; organization A25','titles A AH07 and IF02'],
     'exclusion':'NOM-000878同英形不合对象；generic sect不动。'},
    {'anchor':'SU-000687-P0026', 'operation_ids':['EA02-04'], 'item_ids':['NOM-000695','NOM-000662'],
     'source_quote':'银角雷兽，在雷仙殿内，不是没有，但却是极少，只掌握在几个天极使者手中',
     'combination':'a few Tianji envoys of the Hall of the Thunder Immortals',
     'inherited_head':'Tianji envoy', 'same_bytes_inherited_quantified_head':'a few Tianji envoys',
     'inherited_organization':'Hall of the Thunder Immortals', 'quantity':'几个；复数a few；不由持兽少数推出全体职号人数。',
     'voice_and_condition':'保P25若非知未派便会误认的反事实；P26若获一兽地位将提高是雷道子设想，非已获得。',
     'inheritance':['AH411/440; BS95/item160; titles A AH09/item160','organization P270; C662/G03; organization A15'],
     'other_same_paragraph_organization_use':{'source':'那么在雷仙殿的地位，定然会提高很多',
                                            'name_bytes':'Hall of the Thunder Immortals',
                                            'disposition':'unchanged inherited organization head; retain conditional standing relation; not another Tianji title token'},
     'exclusion':'不改天极为天级；不造Heaven/Earth整体等级表；不重开695主选。'}
]
for u in uses:
    if u['anchor'] in source_by_id:
        r = source_by_id[u['anchor']]
        assert u['source_quote'] in r['zh_critical']
        u['source_paragraph_sha256'] = r['critical_sha256']
        u['source_quote_start_character'] = r['zh_critical'].index(u['source_quote'])
    else:
        assert u['source_quote'] == heading['heading_critical']
        u['source_unit_record_sha256_utf8'] = digest(json.dumps(heading, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))
payload = {'producer_task_id':TASK, 'stage':'M3', 'status':'completed-local-P-proposal-requires-independent-C-and-eligible-A',
           'scope':'two residual old carriers plus exactly two declared organization-use spans; four edits, three source anchors',
           'source_sha256':EXPECTED['build/zh-critical.txt'], 'paragraphs_sha256':EXPECTED['build/manifests/paragraphs.jsonl'],
           'operations':operations, 'uses':uses, 'carrier_previews':carriers,
           'unchanged_item_heads':{'NOM-000693':'earth-grade envoy','NOM-000695':'Tianji envoy','NOM-000189':'Soul-Refining School','NOM-000662':'Hall of the Thunder Immortals'},
           'original_responsibility':{'titles_P_AH':'01a1148f-9ada-7e61-858b-cb220212e74a',
             'titles_P_AY':'01a1154b-065c-7313-91c7-d8c2073b81ee','titles_C':'01a115c3-0f74-7f70-af99-79e0ecbfbb49','titles_A':'01a12964-d510-7a60-a127-19d25342cba5',
             'organizations_P_original':'01a1146c-1b1a-7370-b96d-711e435754fe','organizations_P_complete':'01a1154b-0619-7b21-9068-17975ec2f440','organizations_C':'01a11594-d8fa-7712-8fcf-db32db5b1009','organizations_A':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85'},
           'inheritance_policy':'all unchanged valid P/C/A judgments and exact remaining carrier bytes retain original responsibility; no old receipt branching',
           'installation_policy':'main task only, after actual distinct C/A; apply authorized spans against exact input bytes, never copy an old full row over other successors'}
out('precise-payload.json', payload)
report = checks(payload, manifest)
out('limited-qa.json', report)
subject = digest((JOB/'precise-payload.json').read_bytes())
producer = (JOB/'producer.md').read_text(encoding='utf-8')
if '__SUBJECT_SHA256__' in producer:
    assert producer.count('__SUBJECT_SHA256__') == 1
    (JOB/'producer.md').write_bytes(producer.replace('__SUBJECT_SHA256__', subject).encode('utf-8'))
else:
    assert f'subject_sha256: {subject}' in producer
print(json.dumps({'draft_export_complete':True,'subject_sha256':subject,'qa':report,'freeze':'not yet; producer must read exact outputs, then create handoff'},ensure_ascii=False,indent=2))
