"""Read-only byte/selector checks and reproducible local review-payload serialization.

No installation, file writes, literary classification or automatic word substitution.
--emit prints proposed artifact bytes as JSON for apply_patch; default checks artifacts.
"""
import copy
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
CLI = 'build/cli-construction/'
N = CLI + 'm3-reviewed-representation-20261007-n/job-02/'
AP = CLI + 'm3-0079-existing-fields-projection-20261007-ap/job-01/packages/0079/producer-candidate.json'
BA = CLI + 'm3-0079-literary-fields-producer-20261007-ba/job-01/'
BF = CLI + 'm3-ready-independent-counters-20261007-bf/job-03/'
CUL = 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/'
LOC = 'data/nomenclature/batches/attempts/M3-cultural-20261011-local-final/'
A79 = 'data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/adjudication.md'
USE = CLI + 'm3-first-production-20261006-a/job-05/n4-usage-map.jsonl'
M = CLI + 'm3-0079-literary-producer-20261006-m/job-01/'
W = CLI + 'm3-0079-bounded-rework-producer-20261006-w/job-01/'
D = CLI + 'm3-0079-literary-resume-20261007-d/job-01/'


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def read(path):
    return (ROOT / path).read_text('utf-8-sig')


def load(path):
    return json.loads(read(path))


def rows(path):
    return [json.loads(line) for line in read(path).splitlines()]


def dump(o):
    return json.dumps(o, ensure_ascii=False, indent=2) + '\n'


def ptr(obj, pointer):
    for key in pointer.split('/')[1:]:
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    return obj


def put(obj, pointer, value):
    keys = pointer.split('/')[1:]
    parent = obj
    for key in keys[:-1]:
        parent = parent[int(key)] if isinstance(parent, list) else parent[key]
    parent[int(keys[-1]) if isinstance(parent, list) else keys[-1]] = value


def strings(obj, p=''):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, p + '/' + k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings(v, p + '/' + str(i))
    elif isinstance(obj, str):
        yield p, obj


def main():
    spec = json.loads((JOB / 'successor-spec.json').read_text('utf-8'))
    event = (JOB / 'stdout.jsonl').read_bytes().splitlines(keepends=True)[0]
    identity = json.loads(event)
    assert identity['type'] == 'thread.started'
    assert identity['thread_id'] == spec['producer_task_id']
    expected = {
        A79: '66A59021EB6C4E111836AAA862177DC67C7C3CA134B1F9F61E593E7A1E698CBC',
        CUL+'adjudication.md': '0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3',
        CUL+'P-CU-input-locks.json': '225720D24204B2529A11A2F6BD60924A202209C33E06CD1A6437A050943B83E1',
        CUL+'P-CU-producer.md': 'C4D09FD0F5D411F001B0F19E45D7F4A5B149F3E74870E6E00C1805C38A25E623',
        CUL+'P-CU-use-decisions.md': '953B669C4F72EEA07C349A95F3FEDBA1A052F7B52FABD14E804054B3BA64F2CD',
        CUL+'P-BL-producer.md': '7A73C0747FC0142E010EAE0790D6D082E80BFDDBA0EFE0FC39B9702556E784F4',
        CUL+'P-BL-use-decisions.md': 'F11CF34B3658F73D03253F4D1339F671B3DDDD6FFABFCBFDDAA66452B9CF0F65',
        CUL+'P-BZ-producer.md': '16596B0CB965E5DC203183CBB178064FB729C4FE20CE4A480D69A80D00E2AAD9',
        CUL+'C-DD-use-review.md': '3E4F3180D557975684D17EAE9B33DB21EAEC4A7FD53B7800605D15F1F25A6461',
        CUL+'C-DD-external-review.md': 'EC8950E3F04A0619F5A2C0DF4232C57224776DFAB2F687C52213BE103BE5A4E9',
        LOC+'adjudication.md': 'F9EEE54B005A2979A503BBD2A11283FC8965E9FD69BB06C8F93C7DEC70090E81',
        LOC+'P-producer.md': 'ADF7C950A67B836915378064FA3576D6467C85EB5D0175AF9E41DE45F360E06C',
        LOC+'P-overlay.json': 'E8A8CB3310587D9B53AEAFF433CE98C0A0BF0D72C47EE93CE9612FE63BF917CD',
        LOC+'C-review.md': '42CAFB84BBC72343925E34CEBBD7E52CB4C484C0C7A96F7C29FA7805D0A7486C',
        LOC+'payload/Q1-BL-producer293.new.txt': '57CEF56CC58ABF9E471458105CA9A326D70A213C65866F407FE271D574EF6862',
        BA+'effective-representation.json': '1C21798770C8064B4AB0DE3CDBB589BD5E498400386954F6849EDB8D7DDAF3CD',
        BA+'handoff-locks.json': '789A8E27F4CB35097B1369C9E7995AEEE18DC46A97198B04A70B6E1066140DEA',
        BF+'counter-review.md': '5C6365E02901D074919C5D526ED0EB911D8A7CA652D4BEEFA48C6D08890685D3',
        BF+'handoff-locks.json': 'ADD6BDBF0C22B75C02E9BCDA1D18579FA9AC261FA88B335E634643011B9E6079',
        N+'item-choices.jsonl': '71385459C112CF883708F83C6C5E6683AED6961B753DCEB72BE1A851C96A4563',
        N+'derived-use-routing.jsonl': '2E037E112B5D7C761F751A795809E5DAA3213CFF703CC73169072462750004D9',
        N+'representation.md': 'C575A247F93F4AC18CEC3C2D3754C6F690F14FA87C384AF390CC9BA4C8DB29C8',
        AP: '47CC46AE82AD29B7751D2F649CCD99B31386E9689B066407FF4B467B2D060C59',
        USE: 'B4B8E6A4AD00C5BDE767A294FD97D5D24D791954373B1E0A249EFAEA093F415B',
        'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
    }
    rep = load(BA+'effective-representation.json')
    for ref in rep['baseline'] + rep['current_decision_artifacts']:
        expected[ref['path']] = ref['sha256']
    for p, h in expected.items():
        assert sha((ROOT/p).read_bytes()) == h, ('input hash changed', p)
    scope = {
        'AGENTS.md': 'Read in full; current dispatch supplied by host, no historical workflow read.',
        'data/governance/schema.md': 'Read receipt/identity contract; no formal receipt or stage subject created.',
        A79: 'Read in full; direct R1/R2 authority and effective precedence.',
        CUL+'adjudication.md': 'Read in full; inherit original spirit and Three Impairments, not re-adjudication.',
        LOC+'adjudication.md': 'Read in full; Q1 corrected anchor and inherited Second Impairment.',
        BA+'effective-representation.json': 'Read full entry and verify all 12 direct referenced payload hashes.',
        BA+'producer.md': 'Read in full; field precedence and original responsibility.',
        BA+'literary-delta.json': 'Read in full; apply named BA fields before DQ checks.',
        BA+'field-rationale.md': 'Read in full; existing strategy and minimal projection.',
        BA+'use-confirmation.md': 'Read in full; applicable names/routes/conditions.',
        BA+'rendering-decisions.tsv': 'R1 selected row 952 and header; remaining rows only byte lock.',
        BA+'source-mapping.json': 'Inherited exact source mapping and access limits; no new external access.',
        BF+'counter-review.md': 'Full narrative and relevant complete item/form rows read; no new whole-package counter-review.',
        BF+'reading-notes.md': 'Read in full; previous reading responsibility retained.',
        N+'item-choices.jsonl': 'Complete 10 relevant items read; entire file lexical location scan, no all-94 re-adjudication.',
        N+'derived-use-routing.jsonl': 'Full manifest and R06-140..143, eight d2 entries read; entire file lexical location scan.',
        N+'representation.md': 'Read in full; form table and inherited chain.',
        N+'handoff-locks.json': 'Specific original/W/D chain dependency and version references; inherited remainder.',
        AP: 'Relevant item records and all located Loss/primordial-spirit projections; BA supersedes conflicting history.',
        USE: '69 R1 assignments located; actual current paragraph/heading text separately read in full.',
        M+'producer.md': 'F5 and ancient-clan nested-use section; other material not re-adjudicated.',
        M+'item-choices.jsonl': '1982 exact original field check: no Loss string; no operation.',
        W+'producer.md': 'R02 and R06 history, form table; old who-had-undergone overridden by D/n.',
        D+'decisions.md': 'R02 and R06-140..143 complete relevant decisions.',
        CUL+'P-BL-producer.md': 'Lines281-301 local group; 293 resolved through DH Q1 new payload.',
        CUL+'P-BL-use-decisions.md': 'Lines180-185 complete relevant use group.',
        CUL+'P-BZ-producer.md': 'Lines33-48 complete spirit/body group.',
        CUL+'P-CU-producer.md': '30 original spirit; 46 Three Impairments via DH correction.',
        CUL+'P-CU-input-locks.json': 'Read exact BL/BZ hash references for archive byte verification; no former tasks or source dates reassigned.',
        CUL+'P-CU-use-decisions.md': '47/55 explicit constituent boundaries and second/third-spirit abbreviations.',
        CUL+'C-DD-item-decisions.tsv': '221/409/604 complete item decisions, historical DA attribution preserved.',
        CUL+'C-DD-use-review.md': 'U4 and U12 complete relevant sections.',
        CUL+'C-DD-external-review.md': 'E2 and E9 complete sections; inherited actual dates/source limits.',
        LOC+'P-overlay.json': 'Complete precise overlay, Q1 three targeted old/new locations.',
        LOC+'P-producer.md': 'Read in full; Q1 production argument and exact scope, R1 unrelated meaning unchanged.',
        LOC+'payload/Q1-BL-producer293.new.txt': 'Complete accepted new row.',
        LOC+'C-review.md': 'Read in full; Q1 disposition and limits.',
        'build/manifests/paragraphs.jsonl': 'Only exact source-read-scope paragraphs read; full file hash.',
        'build/manifests/source-units.jsonl': 'Two exact headings and full-file hash; no metadata from outside project.',
        'build/zh-critical.txt': 'Full file hash; text accessed through generated critical paragraph manifest.',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': 'Full file hash only; accepted binding inherited.'
    }
    inputs = []
    for p in sorted(set(scope) | set(expected)):
        b = (ROOT/p).read_bytes()
        inputs.append({'path':p, 'sha256':sha(b), 'bytes':len(b), 'scope':scope.get(p,'Exact predecessor payload lock / inheritance only; no new full literary reading.')})
    lock_by_path = {x['path']:x['sha256'] for x in inputs}
    items0 = rows(N+'item-choices.jsonl')
    items = {x['item_id']:copy.deepcopy(x) for x in items0}
    item_line = {x['item_id']:i+1 for i,x in enumerate(items0)}
    ap = load(AP)
    ap_index = {x['item_id']:i for i,x in enumerate(ap['item_records'])}
    for override in load(BA+'literary-delta.json')['item_field_overrides']:
        obj = items[override['item_id']]
        for k, v in override['set'].items():
            put(obj,'/'+k.replace('.','/'),v)
        for k in override.get('remove_from_current',[]):
            obj.pop(k,None)
    effective_before = copy.deepcopy(items)
    route0 = rows(N+'derived-use-routing.jsonl')
    routes = copy.deepcopy(route0)
    operations = []
    mirrors = []

    def op(case, path, selector, field, old, new, line):
        assert old != new
        out = {'operation':len(operations)+1,'case':case,'path':path,'file_sha256':lock_by_path[path],
               'line_number':line,'selector':selector,'field':field,'old':old,'new':new,
               'old_utf8_sha256':sha(old.encode()),'new_utf8_sha256':sha(new.encode())}
        operations.append(out)
        return out['operation']

    for s in spec['item_operations']:
        for key in s['items']:
            obj = items[key]
            assert ptr(obj,s['field']) == s['old'], (key,s['field'])
            if 'form_id' in s:
                assert obj['current_forms'][int(s['field'].split('/')[2])]['form_id'] == s['form_id']
            num = op(s['case'],N+'item-choices.jsonl',{'item_id':key},s['field'],s['old'],s['new'],item_line[key])
            i = ap_index[key]
            pointer = f'/item_records/{i}/locked_literary_record'+s['field']
            assert ptr(ap,pointer) == s['old']
            mirrors.append({'of_operation':num,'path':AP,'file_sha256':lock_by_path[AP],
                            'selector':{'item_id':key},'field':pointer,'old':s['old'],'new':s['new']})
            put(obj,s['field'],s['new'])
    for s in spec['manifest_operations']:
        for ordinal in s['ordinals']:
            indexes = [i for i,x in enumerate(routes[0]['local_exceptions']) if x['filter_ordinal']==ordinal]
            assert len(indexes)==1
            i=indexes[0]; field=f'/local_exceptions/{i}/reason'
            assert ptr(routes[0],field)==s['old']
            op('R2',N+'derived-use-routing.jsonl',{'record':'routing_manifest','filter_ordinal':ordinal},field,s['old'],s['new'],1)
            put(routes[0],field,s['new'])
    for s in spec['route_operations']:
        for key in s['overlays']:
            indexes=[i for i,x in enumerate(routes) if x.get('overlay_id')==key]
            assert len(indexes)==1
            i=indexes[0];obj=routes[i]
            assert obj['english_unit']==s['old']
            op('R2',N+'derived-use-routing.jsonl',{'overlay_id':key},'/english_unit',s['old'],s['new'],i+1)
            obj['english_unit']=s['new']
    assert len(operations)==32
    idx=ap_index['NOM-000952'];field=f'/item_records/{idx}/selected_english'
    assert ptr(ap,field)=='First Loss, Two Ordeals'
    mirrors.append({'of_operation':1,'path':AP,'file_sha256':lock_by_path[AP],'field':field,
                    'old':'First Loss, Two Ordeals','new':'First Impairment, Two Ordeals'})
    text_targets = [
        (BA+'rendering-decisions.tsv','NOM-000952\t','First Loss, Two Ordeals','First Impairment, Two Ordeals'),
        (N+'representation.md','| FORM-000522 |','First Loss, Two Ordeals','First Impairment, Two Ordeals'),
        (N+'representation.md','| FORM-000523 |','First Loss, Two Ordeals','First Impairment, Two Ordeals'),
        (BA+'use-confirmation.md','14形式的精确英语保持','First Loss, Two Ordeals','First Impairment, Two Ordeals')
    ]
    for path,prefix,old,new in text_targets:
        found=[(i+1,l) for i,l in enumerate(read(path).splitlines()) if l.startswith(prefix)]
        assert len(found)==1
        ln,line=found[0]; assert line.count(old)==1
        mirrors.append({'of_operation':1,'path':path,'file_sha256':lock_by_path[path],
                        'line_number':ln,'old_line':line,'new_line':line.replace(old,new),
                        'old_line_utf8_sha256':sha(line.encode()),'new_line_utf8_sha256':sha(line.replace(old,new).encode())})
    assert len(mirrors)==25
    # Below only checks the explicitly authored disposition; no lexical match chooses a replacement.
    residual=[]
    for key,obj in items.items():
        for field,val in strings(obj):
            if re.search(r'\bloss(?:es)?\b|primordial[ -]spirit',val,re.I):
                residual.append({'item_id':key,'field':field,'text':val})
    assert {(x['item_id'],x['field']) for x in residual} == {
        ('NOM-000952','/meaningful_alternative/english'),
        ('NOM-000952','/current_forms/0/meaningful_alternative'),
        ('NOM-000952','/current_forms/1/meaningful_alternative')}
    assert not any(re.search(r'\bloss(?:es)?\b|primordial[ -]spirit',v,re.I) for _,v in strings(routes))
    assert not any('loss' in v.lower() for _,v in strings(effective_before['NOM-001982']))
    pars={o['paragraph_id']:o for o in rows('build/manifests/paragraphs.jsonl')}
    units={o['source_unit_id']:o for o in rows('build/manifests/source-units.jsonl')}
    readkeys=set()
    for ch,a,b in spec['source_windows']:
        for j in range(a,b+1):
            k=f'SU-{ch:06}-P{j:04}'; assert k in pars; readkeys.add(k)
    r1keys={'NOM-000952','NOM-001283','NOM-001982','NOM-003276','NOM-003320'}
    assigns=[(i+1,o) for i,o in enumerate(rows(USE)) if r1keys.intersection(o['candidate_item_ids'])]
    assert len(assigns)==69
    choices={x['anchor']:x for x in spec['named_use_successors']}
    uses=[]; headings=[]
    for line,o in assigns:
        key=o['candidate_item_ids'][0]; anchor=o['source_anchor']
        if o['location']=='paragraph':
            readkeys.add(anchor); raw=pars[anchor]['zh_critical']; ph=pars[anchor]['critical_sha256']
        else:
            raw=units[o['source_unit_id']]['heading_critical'];ph=sha(raw.encode())
            headings.append({'anchor':anchor,'text':raw,'text_sha256':ph})
        assert sha(raw.encode())==ph
        oldspan=[o['span_start'],o['span_end']]
        assert raw[slice(*oldspan)]==o['surface']
        u={'case':'R1','item_id':key,'anchor':anchor,'source_text_sha256':ph,
           'base_assignment':{'path':USE,'file_sha256':lock_by_path[USE],'line_number':line,'span':oldspan,'surface':o['surface']},
           'old_selected_name':effective_before[key]['producer_choice'],'new_selected_name':items[key]['producer_choice']}
        if key=='NOM-000952':
            s=choices[anchor]; starts=[m.start() for m in re.finditer(re.escape(s['surface']),raw)]
            assert len(starts)==1
            span=[starts[0],starts[0]+len(s['surface'])]
            assert span[0]<=oldspan[0] and span[1]>=oldspan[1]
            u.update({'new_consumption_span':span,'expanded_source_unit':s['surface'],
                      'english_unit':s['english'],'preserve':s['limit'],
                      'disposition':'inherit cultural title, unchanged' if o['location']!='paragraph' else 'proposed complete R1 naming unit',
                      'duplicate_rule':'Replaces this one base assignment only; leading 第 and registered substring are not separate consumptions.'})
            if o['location']!='paragraph':
                u['old_effective_english_unit']=s['english']
                u['base_selected_name_note']='Old n parent name is provenance only; the inherited cultural title already has the same English unit as the proposed composition.'
        else:
            u.update({'new_consumption_span':oldspan,'expanded_source_unit':o['surface'],
                      'english_unit':items[key]['producer_choice'],'disposition':'name unchanged; inherited local syntax/voice/conditions remain',
                      'use_policy':items[key]['use_policy']})
        uses.append(u)
    for o in routes:
        if o.get('overlay_id') in {s for group in spec['route_operations'] for s in group['overlays']}:
            raw=pars[o['source_anchor']]['zh_critical'];span=o['source_span']
            assert raw[slice(*span)]==o['source_surface']
            assert sha(raw.encode())==o['source_paragraph_sha256']
            assert o['expanded_source_unit'] in raw
            use=copy.deepcopy(o)
            use.update({'case':'R2','disposition':'proposed original-spirit root in existing complete R06 unit',
                        'original_producer_and_reader_attribution_preserved':True})
            uses.append(use)
    for o in routes:
        if o.get('src')=='d2' and o.get('n') in {6,7,38,39,40,41,42,43}:
            raw=pars[o['a']]['zh_critical'];assert raw[slice(*o['x'])]==o['s']
            reason=next(x['reason'] for x in routes[0]['local_exceptions'] if x['filter_ordinal']==o['e'])
            uses.append({'case':'R2','disposition':'route and ordinal unchanged; reason root successor only',
                         'base_route':o,'reason':reason,'source_text_sha256':sha(raw.encode())})
    assert len(uses)==81
    source=[]
    for k in sorted(readkeys):
        o=pars[k]; assert sha(o['zh_critical'].encode())==o['critical_sha256']
        source.append({'anchor':k,'text_sha256':o['critical_sha256'],'text':o['zh_critical']})
    preview=['# R1/R2 组合预览（提案，未接受）','',
             '本预览由本P逐项明示的新文本与锁定底本生成；只显示本次改变及有关实际用法，不是完整0079候选或正式安装。',
             'BA17字段先行；remaining A、三路由及DL既有后继保持优先。旧历史备选不参与当前选择。','',
             '## 当前字段后继','']
    for o in operations:
        preview += [f"- {o['operation']}. {o['case']} `{json.dumps(o['selector'],ensure_ascii=False)}` `{o['field']}`",
                    f"  - old: {o['old']}",f"  - new: **{o['new']}**"]
    preview += ['','## 952全部13个实际命名单位','']
    for s in spec['named_use_successors']:
        preview += [f"- {s['anchor']} `{s['surface']}` → **{s['english']}**。{s['limit']}"]
    preview += ['','## 不变和未决','',
                '952相关其余56处分配保原名；1982无有效Loss字段，不产生空操作。五项婴变的765原主名分配不改，仅十处当前元神解释改变。',
                'Primordial Infant、Spirit Transformation、Ancient Dao’s Threefold Spirit-Splitting、骨/肉劫及长形、神识保原。383P77完整结期继续有界未决。',
                '1908上下界、元神复数及所属、not enough保留；九/七个与五次级别分开。DP、DL、三路由不在操作地址中。',
                'Three Impairments、Second Impairment及2033P50按文化原链继承。新完整组合需新独立C/A。','']
    qa={'status':'pass: bounded byte and linkage verification only; not literary acceptance',
        'producer_task_id':spec['producer_task_id'],'locked_inputs':len(inputs),'asserted_predecessor_hashes':len(expected),
        'canonical_operations':len(operations),'projection_addresses':len(mirrors),'affected_use_records':len(uses),
        'r1_assignment_counts':dict(Counter(x['item_id'] for x in uses if x['case']=='R1')),
        'r2_complete_units':4,'r2_d2_reason_references':8,'paragraphs_read':len(source),'headings_read':len(headings),
        'residual_old_root_fields':residual,'residual_disposition':'Only three unselected historical Loss alternatives remain; zero current primordial-spirit root strings in n+BA item/routing view after this overlay.',
        'source_version':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'not_run':['formal installation','whole M3 stage acceptance/QA','full novel rediscovery','new external research'],
        'write_actions':'none; this program reads only and optionally prints deterministic local review payloads'}
    files={
        'identity.json':dump({'producer_task_id':spec['producer_task_id'],'source':'this job stdout.jsonl first thread.started only',
                              'event':identity,'event_bytes_hex':event.hex(),'event_bytes_sha256':sha(event),'no_owner_or_environment_identity':True}),
        'input-locks.json':dump({'producer_task_id':spec['producer_task_id'],'inputs':inputs,
                                 'inherited_chinese_projection_sha256':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C',
                                 'projection_note':'Inherited existing binding only; no new all-project computation.'}),
        'precise-operations.json':dump({'producer_task_id':spec['producer_task_id'],'status':spec['status'],
            'application':'Virtual field/line overlay only. Assert file hash + selector + complete old value. Apply BA first, then these exact fields. Mirror addresses are views of the same operation; never write old frozen files. After C/A only the main task may materialize.',
            'operations':operations,'projection_addresses':mirrors,'historical_only':spec['historical_only'],
            'usage_payload':'affected-uses.jsonl; exact 13 naming units resolve NOM-000952 once; four R06 + eight d2 attachments refer to same canonical operations, not duplicate operations.'}),
        'affected-uses.jsonl':'\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in uses)+'\n',
        'source-read-scope.json':dump({'producer_task_id':spec['producer_task_id'],'source_critical_sha256':expected['build/zh-critical.txt'],
            'paragraphs_sha256':expected['build/manifests/paragraphs.jsonl'],'windows':spec['source_windows'],
            'scope_note':spec['source_extra'],'paragraph_count':len(source),'heading_count':len(headings),'paragraphs':source,'headings':headings}),
        'composition-preview.md':'\n'.join(preview),
        'qa.json':dump(qa)
    }
    if '--emit' in sys.argv:
        print(json.dumps({'files':files,'summary':qa},ensure_ascii=False))
    else:
        for name,content in files.items():
            assert (JOB/name).read_bytes()==content.encode('utf-8'), ('delivery mismatch',name)
        if (JOB/'handoff-locks.json').exists():
            handoff=json.loads((JOB/'handoff-locks.json').read_text('utf-8'))
            for entry in handoff['outputs']:
                assert sha((JOB/entry['path']).read_bytes())==entry['sha256'], entry['path']
        print(json.dumps({'status':'pass','files_reproduced':len(files),'summary':qa},ensure_ascii=False))


if __name__=='__main__':
    main()
