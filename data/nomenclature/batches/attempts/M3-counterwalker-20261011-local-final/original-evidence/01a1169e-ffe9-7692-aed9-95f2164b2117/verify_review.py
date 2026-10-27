"""Independent bounded read-only QA. --freeze writes this job's final report/lock once."""
import argparse
import copy
from datetime import datetime, timezone
import json
import sys

sys.dont_write_bytecode = True
from prepare_review import JOB, ROOT, CY, CK, CQ, TASK, P_TASK, CK_TASK, CQ_TASK
from prepare_review import P_LOCK, CK_LOCK, CQ_LOCK, WINDOWS, sha, read, rel

OLD1 = 'the beads Cangsongzi had used to summon the Counterwalkers'
NEW1 = 'beads of the same kind as those Cangsongzi had used to summon the Counterwalkers'
OLD2 = 'used a Counterwalker bead to calculate a chance of survival'
NEW2 = 'used a Counterwalker bead to divine a way to survive'
FILES = ['counter-review.md','delta-review.json','use-review.json','source-reading.json',
         'input-manifest.json','identity-evidence.json','handoff.md','prepare_review.py',
         'verify_review.py','qa-report.json']


def check():
    manifest = read(JOB/'input-manifest.json')
    assert manifest['counter_task_id'] == TASK
    assert manifest['reviewed_producer_task_id'] == P_TASK
    for row in manifest['inputs']:
        assert sha((ROOT/row['path']).read_bytes()) == row['sha256'], row['path']
    assert len(manifest['inputs']) == 56
    output_count = 0
    for folder, lock_hash, task_id in [(CY,P_LOCK,P_TASK),(CK,CK_LOCK,CK_TASK),(CQ,CQ_LOCK,CQ_TASK)]:
        assert sha((folder/'handoff-locks.json').read_bytes()) == lock_hash
        lock = read(folder/'handoff-locks.json')
        assert lock['frozen'] and not lock['accepted']
        first = (folder/'stdout.jsonl').read_bytes().splitlines()[0]
        assert json.loads(first) == {'type':'thread.started','thread_id':task_id}
        for row in lock['outputs']:
            blob = (ROOT/row['path']).read_bytes()
            assert sha(blob) == row['sha256'], row['path']
            if 'bytes' in row:
                assert len(blob) == row['bytes']
            output_count += 1
    assert output_count == 35
    assert read(CQ/'handoff-locks.json')['reviewed_handoff_sha256'] == CK_LOCK
    identity = read(JOB/'identity-evidence.json')
    first = (JOB/'stdout.jsonl').read_bytes().splitlines()[0]
    assert json.loads(first) == identity['event'] == {'type':'thread.started','thread_id':TASK}
    assert sha(first) == identity['line_sha256_without_line_ending']
    assert len({TASK,P_TASK,CK_TASK,CQ_TASK}) == 4

    # Independent semantic diff and byte-for-byte propagation checks.
    before_d, after_d = read(CK/'exact-deltas.json'), read(CY/'exact-deltas.json')
    before_u, after_u = read(CK/'usage-map.json'), read(CY/'usage-map.json')
    expected_d, expected_u = copy.deepcopy(before_d), copy.deepcopy(before_u)
    expected_d['producer_task_id'] = expected_u['producer_task_id'] = P_TASK
    for key in ['after','after_line']:
        assert expected_d['deltas'][0][key].count(OLD2) == 1
        expected_d['deltas'][0][key] = expected_d['deltas'][0][key].replace(OLD2,NEW2)
    for index, anchor, old, new in [(6,'SU-001183-P0043',OLD1,NEW1),(21,'SU-001253-P0001',OLD2,NEW2)]:
        row = expected_u['source_uses'][index]
        assert row['anchor'] == anchor and row['english_fragment'] == old
        row['english_fragment'] = new
    assert after_d == expected_d and len(after_d['deltas']) == 6
    assert after_u == expected_u and len(after_u['source_uses']) == 23
    assert len(after_u['local_contexts']) == 7
    for name, substitutions in [('exact-deltas.json',[(CK_TASK,P_TASK),(OLD2,NEW2)]),
                                ('usage-map.json',[(CK_TASK,P_TASK),(OLD1,NEW1),(OLD2,NEW2)])]:
        expected_blob = (CK/name).read_bytes()
        for old,new in substitutions:
            expected_blob = expected_blob.replace(old.encode(),new.encode())
        assert (CY/name).read_bytes() == expected_blob, name
    current_body = (CY/'producer-successor.md').read_bytes()
    banner, separator, body = current_body.partition(b'\n\n')
    assert separator and P_TASK.encode() in banner and '原作者'.encode() in banner
    assert body == (CK/'producer.md').read_bytes().replace(OLD2.encode(),NEW2.encode(),1)
    assert after_u['source_uses'][20]['english_fragment'] == "Summon the Counterwalkers' art of reckoning heaven and earth!"
    assert after_u['source_uses'][22]['english_fragment'] == 'the Counterwalker bead that had shattered during his calculation'
    assert after_u['choices'] == before_u['choices']
    for row in after_u['source_uses']:
        assert row['english_fragment'] not in (OLD1,OLD2)

    target_checks = []
    for delta in after_d['deltas']:
        blob = (ROOT/delta['input_path']).read_bytes()
        assert sha(blob) == delta['input_sha256']
        line = blob.decode().splitlines()[delta['line']-1]
        assert line == delta['before_line'] and line.count(delta['before']) == 1
        assert line.replace(delta['before'],delta['after'],1) == delta['after_line']
        # Only the specified line/fragment is simulated in memory; no input write.
        lines = blob.splitlines(keepends=True)
        original = lines[delta['line']-1]
        updated = original.replace(delta['before'].encode(),delta['after'].encode(),1)
        assert updated.rstrip(b'\r\n').decode() == delta['after_line']
        target_checks.append({'delta_id':delta['delta_id'],'path':delta['input_path'],'line':delta['line'],'result':'pass'})

    rw = read(CY/'rework-deltas.json')
    assert rw['D1_full_before_record'] == before_d['deltas'][0]
    assert rw['D1_full_after_record'] == after_d['deltas'][0]
    for label,index in [('U07',6),('U22',21)]:
        assert rw[label+'_before'] == before_u['source_uses'][index]
        assert rw[label+'_after'] == after_u['source_uses'][index]
    assert rw['producer_body_before_line'].replace(OLD2,NEW2,1) == rw['producer_body_after_line']
    assert rw['producer_body_after_line'] in current_body.decode()
    assert len(rw['operations']) == 4 and sum(x['replacement_count'] for x in rw['operations']) == 5
    for op in rw['operations']:
        blob = (ROOT/op['input_path']).read_bytes()
        before, after = op['before_utf8'].encode(), op['after_utf8'].encode()
        assert sha(blob) == op['input_sha256']
        assert sha(before) == op['before_sha256'] and sha(after) == op['after_sha256']
        actual_offsets = []
        start = 0
        while True:
            offset = blob.find(before,start)
            if offset < 0:
                break
            actual_offsets.append(offset)
            start = offset + len(before)
        assert actual_offsets == op['original_byte_offsets_zero_based']
        assert len(actual_offsets) == op['replacement_count']
    for name in ['producer.md','handoff.md']:
        text = (CY/name).read_text(encoding='utf-8')
        assert NEW1 in text and NEW2 in text and P_TASK in text

    binding = manifest['source_binding']
    assert sha((ROOT/'build/zh-critical.txt').read_bytes()) == binding['critical'] == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
    snapshot = read(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert sha((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes()) == binding['m2_snapshot'] == 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
    assert snapshot['chinese_projection_sha256'] == binding['chinese_projection_inherited'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    assert snapshot['source_critical_sha256'] == binding['critical']
    evidence = read(JOB/'source-reading.json')
    wanted = {f'SU-{s:06d}-P{n:04d}' for s,a,b in WINDOWS for n in range(a,b+1)}
    assert len(wanted) == evidence['paragraph_count'] == 96
    assert {x['anchor'] for x in evidence['paragraphs']} == wanted
    lines = (ROOT/'build/zh-critical.txt').read_text(encoding='utf-8').splitlines()
    by_anchor = {}
    required = wanted | {x['anchor'] for x in after_u['source_uses']}
    for raw in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        row = json.loads(raw)
        if row['paragraph_id'] in required:
            by_anchor[row['paragraph_id']] = row
    for row in evidence['paragraphs']:
        p = by_anchor[row['anchor']]
        assert row['text'] == lines[row['generated_critical_line']-1] == p['zh_critical']
        assert row['baseline_source_line'] == p['source_line']
        assert row['critical_sha256'] == p['critical_sha256'] == sha(row['text'].encode())
    current96 = {r['anchor']:r for r in evidence['paragraphs']}
    cy35 = read(CY/'source-reading.json')['paragraphs']
    assert len(cy35) == 35 and all(current96[r['anchor']] == r for r in cy35)
    for row in after_u['source_uses']:
        assert row['zh'] == by_anchor[row['anchor']]['zh_critical']
        assert row['source_sha256'] == sha(row['zh'].encode())

    # C records link actual current P bytes and preserve every inherited opinion.
    dr, ur = read(JOB/'delta-review.json'), read(JOB/'use-review.json')
    old_dr, old_ur = read(CQ/'delta-review.json'), read(CQ/'use-review.json')
    assert dr['counter_task_id'] == ur['counter_task_id'] == TASK
    assert dr['producer_task_id'] == ur['producer_task_id'] == P_TASK
    assert dr['reviewed_handoff_sha256'] == P_LOCK
    assert dr['reviewed_exact_deltas_sha256'] == sha((CY/'exact-deltas.json').read_bytes())
    assert dr['reviewed_rework_deltas_sha256'] == sha((CY/'rework-deltas.json').read_bytes())
    assert ur['reviewed_usage_map_sha256'] == sha((CY/'usage-map.json').read_bytes())
    assert len(dr['deltas']) == 6 and len(dr['actual_carrier_changes']) == 5
    for i,row in enumerate(dr['deltas']):
        assert row['reviewed_current_delta'] == after_d['deltas'][i]
        assert row['inherited_counter_opinion'] == old_dr['deltas'][i]
        assert row['inherited_counter_task_id'] == CQ_TASK
        assert row['new_literary_change_in_this_successor'] == (i==0)
    expected_fields = ['source_uses[6].english_fragment','source_uses[21].english_fragment',
                       'deltas[0].after','deltas[0].after_line','1253P1 naming-example line']
    assert [x['current_field'] for x in dr['actual_carrier_changes']] == expected_fields
    for row in dr['actual_carrier_changes']:
        assert row['current_sha256'] == sha((ROOT/row['current_path']).read_bytes())
        before = row['before'].encode()
        original = (ROOT/row['original_path']).read_bytes()
        assert sha(original) == row['original_sha256']
        at = row['original_byte_offset_zero_based']
        assert original[at:at+len(before)] == before
        assert row['after'] == (NEW1 if row['issue_id']=='R1' else NEW2)
    assert len(ur['source_uses']) == 23 and len(ur['local_contexts']) == 7
    for i,row in enumerate(ur['source_uses']):
        assert row['use_id'] == f'U{i+1:02d}'
        assert row['reviewed_current_row'] == after_u['source_uses'][i]
        assert row['inherited_counter_opinion'] == old_ur['source_uses'][i]
        assert row['inherited_producer_task_id'] == CK_TASK and row['inherited_counter_task_id'] == CQ_TASK
        assert row['new_english_choice'] == (i in (6,21))
        if i not in (6,21):
            assert after_u['source_uses'][i] == before_u['source_uses'][i] == old_ur['source_uses'][i]['reviewed_producer_row']
    for i,row in enumerate(ur['local_contexts']):
        assert row['reviewed_current_context'] == after_u['local_contexts'][i] == before_u['local_contexts'][i]
        assert row['inherited_counter_opinion'] == old_ur['local_contexts'][i]
    for name in ['counter-review.md','handoff.md']:
        text = (JOB/name).read_text(encoding='utf-8')
        assert TASK in text and P_TASK in text and NEW1 in text and NEW2 in text
    dossier = (JOB/'counter-review.md').read_text(encoding='utf-8')
    assert '| 新字节 | 义 | 当地角色 | 声 | 形 | 语域 |' in dossier

    if (JOB/'handoff-locks.json').exists():
        lock = read(JOB/'handoff-locks.json')
        assert lock['role'] == 'counter-reviewer' and lock['status'] == 'completed'
        assert lock['frozen'] and not lock['accepted']
        assert lock['counter_task_id'] == TASK and lock['reviewed_producer_task_id'] == P_TASK
        assert lock['reviewed_handoff_sha256'] == P_LOCK
        assert lock['inputs'] == manifest['inputs']
        assert lock['canonical_input_manifest']['sha256'] == sha((JOB/'input-manifest.json').read_bytes())
        assert {r['path'] for r in lock['outputs']} == {rel(JOB/name) for name in FILES}
        for row in lock['outputs']:
            blob = (ROOT/row['path']).read_bytes()
            assert sha(blob) == row['sha256'] and len(blob) == row['bytes']
    return {'counter_task_id':TASK,'stage':'M3','mechanical_result':'pass',
        'input_files_checked':56,'upstream_handoffs_checked':3,'upstream_outputs_checked':35,
        'source_binding':binding,'source_paragraphs_checked':96,'required_source_paragraphs':35,
        'additional_context_paragraphs':61,'current_literary_changes':2,'carrier_occurrences_checked':5,
        'exact_delta_count':6,'unchanged_delta_records':5,'usage_rows':23,'unchanged_usage_rows':21,
        'unchanged_context_groups':7,'exact_target_checks':target_checks,
        'checks':['Own and upstream first thread.started events; four different real task IDs',
                  'Exact CY/CK/CQ locks and all listed outputs; 56 bound inputs',
                  'Independent byte and parsed-field diff; only two fragments plus declared attribution metadata',
                  'All five active occurrences; before fields preserved as historical evidence',
                  'Six target lines match immutable originals; in-memory exact replacement only',
                  'Names, complete invocation, 1267 calculation and all inherited interfaces unchanged',
                  '96 generated-text anchors, 35 required-source records, source lines and hashes',
                  '23 current P rows and seven groups linked to actual original CQ opinions',
                  'Current C own output lock when present'],
        'literary_conclusion_location':'counter-review.md; not decided by these checks',
        'limitations':'Read-only bounded QA, not whole-book research, formal subject validation, A, acceptance or M3 passage. Projection field checked, not recomputed.',
        'formal_subject_signed':False,'formal_receipt_written':False,'new_external_access':False}


def freeze(report):
    assert not (JOB/'handoff-locks.json').exists(), 'Already frozen.'
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    report['checked_at'] = now
    (JOB/'qa-report.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    outputs = []
    for name in FILES:
        blob = (JOB/name).read_bytes()
        outputs.append({'path':rel(JOB/name),'sha256':sha(blob),'bytes':len(blob)})
    manifest = read(JOB/'input-manifest.json')
    lock = {'artifact_type':'bounded-successor-independent-bilingual-counter-handoff',
        'role':'counter-reviewer','status':'completed','stage':'M3','counter_task_id':TASK,
        'reviewed_producer_task_id':P_TASK,'reviewed_handoff_sha256':P_LOCK,
        'reviewed_handoff_path':rel(CY/'handoff-locks.json'),'frozen':True,'accepted':False,'frozen_at':now,
        'scope_ids':['NOM-003004','NOM-003003','NOM-002469'],
        'scope':'New C of CY R1/U07 and R2/U22 across five occurrences; six deltas, 21 other uses and seven groups preserve CK/CQ responsibility. No full-package rereview or A.',
        'counter_recommendation':'support-current-R1-R2-with-recorded-limits; retain-unchanged-CK-CQ-opinions',
        'identity_evidence':read(JOB/'identity-evidence.json'),'inherited_chain':manifest['inherited_chain'],
        'source_binding':manifest['source_binding'],
        'canonical_input_manifest':{'path':rel(JOB/'input-manifest.json'),'sha256':sha((JOB/'input-manifest.json').read_bytes())},
        'inputs':manifest['inputs'],'outputs':outputs,
        'formal_subject_signed':False,'formal_receipt_written':False,'new_external_access':False,
        'required_next':'Main dispatches eligible real A to consume exact new P/C and retained CK/CQ chain, explicitly adjudicate all applicable scope, then main alone handles formal installation/receipts. Stop at M3.',
        'self_hash_policy':'No self-hash embedded; report digest only after these lock bytes exist.'}
    (JOB/'handoff-locks.json').write_bytes((json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps({'frozen':True,'accepted':False,'outputs':len(outputs),
                      'handoff_sha256':sha((JOB/'handoff-locks.json').read_bytes())}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--freeze',action='store_true')
    args = parser.parse_args()
    result = check()
    if args.freeze:
        freeze(result)
    else:
        print(json.dumps(result,ensure_ascii=False,indent=2))
