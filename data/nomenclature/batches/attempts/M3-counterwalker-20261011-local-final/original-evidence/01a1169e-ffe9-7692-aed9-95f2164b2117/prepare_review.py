"""Prepare local C evidence only; refuse to overwrite a frozen delivery."""
import copy
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
CY = ROOT / 'build/cli-construction/m3-three-local-downstream-20261007-cy/job-02'
CK = ROOT / 'build/cli-construction/m3-counterwalker-bead-interface-20261007-ck/job-01'
CQ = ROOT / 'build/cli-construction/m3-four-local-successor-counters-20261007-cq/job-01'
TASK = '01a1169e-ffe9-7692-aed9-95f2164b2117'
P_TASK = '01a1168c-32b1-7571-873c-fe40609f073f'
CK_TASK = '01a11647-9138-7592-b036-506a981d0130'
CQ_TASK = '01a11666-628c-7f92-bbeb-c32d18dace28'
P_LOCK = 'EF8E05922F4101F9153A40E7F881B4F4E7A8CDDB0004597A500DAF89D2BA2D89'
CK_LOCK = '65C4C9EB85CA59B0423A9C7F5D66B7F856E7DF59B923D1433A0D9911CD9986CE'
CQ_LOCK = '2BB9FD1C890C40435347905086DB2572A57D62ED996C76D3112D7699590E6FD4'
WINDOWS = [(1177,26,29),(1177,50,52),(1179,11,14),(1183,39,46),
           (1184,1,9),(1252,1,61),(1253,1,3),(1267,46,49)]


def sha(blob):
    return hashlib.sha256(blob).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def rel(path):
    return path.relative_to(ROOT).as_posix()


def dump(name, value):
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen C; no rewrite.'
    assert name in {'identity-evidence.json','input-manifest.json','source-reading.json',
                    'delta-review.json','use-review.json'}
    (JOB / name).write_bytes((json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode())


def main():
    assert not (JOB / 'handoff-locks.json').exists()
    assert ROOT == Path('.')
    first = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
    event = json.loads(first)
    assert event == {'type':'thread.started','thread_id':TASK}
    assert len({TASK,P_TASK,CK_TASK,CQ_TASK}) == 4
    dump('identity-evidence.json', {'counter_task_id':TASK,'source':rel(JOB/'stdout.jsonl'),
        'selection':'first physical line, thread.started only; no owner or environment identity',
        'event':event,'raw_event_without_line_ending':first.decode(),
        'line_sha256_without_line_ending':sha(first)})
    pl = read(CY / 'handoff-locks.json')
    assert sha((CY/'handoff-locks.json').read_bytes()) == P_LOCK
    entries = {}
    for item in pl['inputs'] + pl['outputs']:
        path = ROOT / item['path']
        assert sha(path.read_bytes()) == item['sha256'], item['path']
        entries[item['path']] = {'path':item['path'],'sha256':item['sha256'],
            'read_scope':'Hash-only input/output preservation check; no claim of substantive rereading.'}

    def mark(path, scope):
        entries[rel(path)] = {'path':rel(path),'sha256':sha(path.read_bytes()),'read_scope':scope}

    for directory, expected in [(CY,P_LOCK),(CK,CK_LOCK),(CQ,CQ_LOCK)]:
        assert sha((directory/'handoff-locks.json').read_bytes()) == expected
        lock = read(directory/'handoff-locks.json')
        for item in lock['outputs']:
            assert sha((ROOT/item['path']).read_bytes()) == item['sha256']
        mark(directory/'handoff-locks.json', 'Parsed exact lock and checked all output hashes; not full ancestor research.')
    for name in ['producer.md','producer-successor.md','handoff.md','exact-deltas.json',
                 'usage-map.json','rework-deltas.json','source-reading.json']:
        mark(CY/name, 'Full substantive reading; 35 source paragraphs subsequently checked against B571 generated text.')
    mark(CY/'verify.py','Read code and ran --check with -B; no --freeze or root-writing pipeline.')
    mark(CY/'build_delivery.py','Read imports, constants, carrier construction, main guard and write restrictions; not executed for production.')
    for name in ['counter-review.md','delta-review.json','use-review.json']:
        mark(CQ/name, 'Read substantive C opinions: six deltas, 23 use dispositions, seven groups; duplicated producer rows compared mechanically.')
    mark(CK/'producer.md','Read inherited entire body through CY successor; original body identity verified in memory except the declared R2 replacement. Original first-person claims remain CK.')
    for name in ['AGENTS.md','data/governance/schema.md',
                 'data/nomenclature/batches/attempts/M3-counterwalker-20261007-local-issues/adjudication.md']:
        mark(ROOT/name,'Full direct reading.')
    for d in read(CY/'exact-deltas.json')['deltas']:
        mark(ROOT/d['input_path'], 'Exact target full line read in locked delta, matched to original file; surrounding unrelated literary scope inherited, not newly reviewed.')
    mark(ROOT/'build/zh-critical.txt','File hash plus 96 specified local paragraphs matched and read; not whole-book reading.')
    mark(ROOT/'build/manifests/paragraphs.jsonl','Read-only anchor/line/text linkage extraction; only declared 96 paragraphs read as continuous source evidence.')
    mark(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json','Hash and source/projection binding fields checked; M2 reasoning inherited, projection not recomputed.')
    binding = pl['source_binding']
    dump('input-manifest.json', {'counter_task_id':TASK,'reviewed_producer_task_id':P_TASK,
        'reviewed_handoff':{'path':rel(CY/'handoff-locks.json'),'sha256':P_LOCK},
        'inherited_chain':{'producer_task_id':CK_TASK,'counter_task_id':CQ_TASK,
            'producer_handoff':{'path':rel(CK/'handoff-locks.json'),'sha256':CK_LOCK},
            'counter_handoff':{'path':rel(CQ/'handoff-locks.json'),'sha256':CQ_LOCK}},
        'source_binding':binding,'inputs':list(entries.values()),
        'limits':'No ancestor whole-package review, new external source access, formal subject signature or receipt.'})

    wanted = {f'SU-{s:06d}-P{n:04d}' for s,a,b in WINDOWS for n in range(a,b+1)}
    lines = (ROOT/'build/zh-critical.txt').read_text(encoding='utf-8').splitlines()
    paragraphs = []
    cursor = 0
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            # Monotonic alignment avoids confusing repeated identical paragraphs.
            at = lines.index(row['zh_critical'], cursor)
            cursor = at + 1
            if row['paragraph_id'] in wanted:
                assert sha(row['zh_critical'].encode()) == row['critical_sha256']
                paragraphs.append({'anchor':row['paragraph_id'],
                    'baseline_source_line':row['source_line'],'generated_critical_line':at+1,
                    'text':lines[at],'critical_sha256':row['critical_sha256']})
    assert len(paragraphs) == len(wanted) == 96
    old35 = read(CY/'source-reading.json')['paragraphs']
    by_id = {x['anchor']:x for x in paragraphs}
    assert all(by_id[x['anchor']] == x for x in old35)
    dump('source-reading.json', {'counter_task_id':TASK,'source_binding':binding,
        'windows':WINDOWS,'paragraph_count':96,'required_paragraph_count':35,
        'additional_context_paragraph_count':61,'paragraphs':paragraphs,
        'method':'Read generated critical text via immutable manifest anchors and monotonically matched generated lines. Baseline line is provenance, not generated offset.',
        'reason':'Extend 1183 recognition through 1184 discernment; read 1252 continuously to distinguish soul fusion, foresight, failures and bead-mediated search; 1253 P1-P3 confirms simultaneity and unrevealed result.',
        'limits':'96 directly read local paragraphs, not CK 167/CQ 242/full book. Other 23-use conditions retain their original chain.'})

    d = read(CY/'exact-deltas.json')
    prior_d = read(CQ/'delta-review.json')['deltas']
    reasons = [
        '支持D1本次后继字节：R2改为目的性的推衍活路；其余名根、类属、数、省形与1267 calculation原样继承ck/cq，不重审器物整包。',
        'D2原记录不变；沿cq对完整名、限域短称和完整呼告的支持。新divine只在1253命名试句，不生成第三套术名。A/L仍原分组及来源代码。',
        'D3原记录不变；只含3003接口后继说明。3122/1330同一行其它内容及其作者责任均保原链。',
        'D4原记录不变；仅Counter-Walker到Counterwalker；元神等接口不受本次新审或改写。',
        'D5原记录不变；文学构造说明保留，不从新动词divine推出外部宗教或整名先例。',
        'D6原记录不变；能力来源类根统一，泛称诸术与3003专术仍分路；其它术法排除责任留原链。']
    rows = []
    for i, delta in enumerate(d['deltas']):
        rows.append({'delta_id':delta['delta_id'],'reviewed_current_delta':delta,
            'counter_disposition':'support-current-D1-with-inherited-limits' if i==0 else 'retain-unchanged-ck-cq-opinion',
            'current_reasoning':reasons[i], 'inherited_counter_task_id':CQ_TASK,
            'inherited_counter_opinion':prior_d[i],
            'new_literary_change_in_this_successor':i==0})
    rw = read(CY/'rework-deltas.json')
    ops = []
    locators = [['source_uses[6].english_fragment'],['source_uses[21].english_fragment'],
                ['deltas[0].after','deltas[0].after_line'],['1253P1 naming-example line']]
    for op, locations in zip(rw['operations'],locators):
        for offset, field in zip(op['original_byte_offsets_zero_based'], locations):
            ops.append({'issue_id':op['issue_id'],'original_path':op['input_path'],
                'original_sha256':op['input_sha256'],'original_byte_offset_zero_based':offset,
                'current_path':op['output_path'],'current_sha256':sha((ROOT/op['output_path']).read_bytes()),
                'current_field':field,'before':op['before_utf8'],'after':op['after_utf8'],
                'counter_disposition':'support-exact-current-fragment',
                'reasoning':'类型与旧用实例已在英语内区分；同类不补回收史。' if op['issue_id']=='R1' else '推衍活路的目的表达，未提前揭玉佩、未恢复完整实珠。'})
    dump('delta-review.json', {'counter_task_id':TASK,'producer_task_id':P_TASK,
        'reviewed_handoff_sha256':P_LOCK,'reviewed_exact_deltas_sha256':sha((CY/'exact-deltas.json').read_bytes()),
        'reviewed_rework_deltas_sha256':sha((CY/'rework-deltas.json').read_bytes()),
        'status':'completed-counter-opinions-not-adjudication','actual_carrier_changes':ops,'deltas':rows,
        'other_actual_changes':[{'location':'exact-deltas.json / producer_task_id','disposition':'New successor carrier attribution to CY; inherited six-delta choices remain attributed through CK/CQ.'},
            {'location':'usage-map.json / producer_task_id','disposition':'New successor carrier attribution to CY; only U07/U22 are new literary choices.'},
            {'location':'producer-successor.md / provenance banner','disposition':'Explicit historical first-person ownership; does not transfer CK reading or research to CY.'},
            {'location':'producer.md; handoff.md; rework-deltas.json','disposition':'CY new explanation, delivery instructions and before/after evidence agree with five active occurrences. Historical before fields are preserved evidence, not active alternatives.'}],
        'limits':'R1 is outside the six original target deltas but is reviewed here as U07; five occurrences are not five independent literary choices. New C only of locked current bytes, no future pre-signature.'})

    u = read(CY/'usage-map.json')
    prior_u = read(CQ/'use-review.json')
    ur = []
    for i,row in enumerate(u['source_uses']):
        old = prior_u['source_uses'][i]
        changed = i in (6,21)
        reason = ('同类比较中those指苍松子旧用珠；当前beads不承担曾用履历，辨认仍属王林。' if i==6 else
                  'used ... to divine为媒介和目的；a way to survive求可活之道，不量化几率，不保证成功或披露玉佩。' if i==21 else
                  '与ck原行逐字段相同；保留cq下列确切支持和条件。本次仅查返修传播与相容性，不重签全量邻文审读。')
        ur.append({'use_id':f'U{i+1:02d}','anchor':row['anchor'],'reviewed_current_row':row,
            'current_disposition':'support-reworked-fragment' if changed else 'retain-original-chain-unchanged',
            'current_reasoning':reason,'new_english_choice':changed,
            'literal_paragraph_in_current_96_reading':row['anchor'] in wanted,
            'inherited_producer_task_id':CK_TASK,'inherited_counter_task_id':CQ_TASK,
            'inherited_counter_opinion':old,
            'attribution_limit':'Old C reviewed old bytes only; current R1/R2 support belongs to this C.' if changed else 'Original literary production/review stays with CK/CQ.'})
    groups = []
    for i,g in enumerate(u['local_contexts']):
        groups.append({'context_id':f'G{i+1:02d}','reviewed_current_context':g,
            'current_disposition':'retain-original-chain-unchanged',
            'inherited_counter_task_id':CQ_TASK,'inherited_counter_opinion':prior_u['local_contexts'][i],
            'current_read_anchors':[a for a in g['anchors'] if a in wanted]})
    dump('use-review.json', {'counter_task_id':TASK,'producer_task_id':P_TASK,
        'reviewed_usage_map_sha256':sha((CY/'usage-map.json').read_bytes()),
        'source_uses':ur,'local_contexts':groups,
        'summary':{'total_uses':23,'new_fragment_reviews':2,'unchanged_inherited_uses':21,'unchanged_groups':7},
        'limits':'Retains every original row/opinion and ownership; not an assertion of a new whole-package C or A.'})
    print(json.dumps({'prepared':True,'inputs':len(entries),'paragraphs':96,'uses':23,'deltas':6,'carrier_occurrences':5}))


if __name__ == '__main__':
    main()
