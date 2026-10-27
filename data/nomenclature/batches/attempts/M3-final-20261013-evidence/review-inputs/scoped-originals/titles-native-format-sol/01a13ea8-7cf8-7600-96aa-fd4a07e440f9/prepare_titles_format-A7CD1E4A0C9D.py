"""TITLES reading/format adapter. Reuses the locked names helper's primitives.

Exact-string dictionary is the existing lossless-view approach, restricted to
whole identical strings (no substring/template/similarity substitution). No
literary opinion, candidate root, receipt, ID allocation or acceptance is made.
"""
import sys
sys.dont_write_bytecode = True
import argparse, collections, csv, hashlib, importlib.util, io, json, re
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
SOURCE_JOB = ROOT / 'build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-02'
C_OUTPUT_ROOT = ROOT / 'build/native-construction/m3-titles-final-counter-20261015'
NATIVE_C_TASK_ID = '/root/m3_titles_final_counter'
SIGNED_P_SHA = 'EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C'
CONFIRMATION_SHA = '5161BAE8C180763CBB99F14D3763CE3BD75B03D601D2863EA06DBE4CE07F3733'

def format_target(out_dir):
    target = (JOB / out_dir).resolve()
    local = target.is_relative_to(JOB) and target != JOB
    authorized_C = target.parent == C_OUTPUT_ROOT.resolve()
    assert (local or authorized_C) and not target.exists(), 'requires a new local or explicitly authorized C subdirectory'
    assert not any((a / 'output-locks.json').exists() for a in target.parents if a != JOB and a.is_relative_to(JOB)), 'frozen local parent'
    return target

def checked_producer(path):
    raw = Path(path).read_bytes()
    assert digest(raw) == SIGNED_P_SHA, 'exact dispatched signed P required'
    old_raw = (ROOT / PRODUCER).read_bytes()
    assert digest(old_raw) == P_SHA
    p, old = json.loads(raw), json.loads(old_raw)
    assert p.get('producer_task_id') == '/root/m3_p_names_titles'
    assert len(p['item_records']) == 343 and p['item_records'] == old['item_records']
    assert len(old['attachments']) == 19 and len(p['attachments']) == 20
    assert p['attachments'][:19] == old['attachments']
    confirmation = p['attachments'][19]
    assert confirmation == {
        'formal_target_path': FORMAL + '/P-final-confirmation.md',
        'candidate_local_path': 'build/native-construction/m3-p-names-titles-20261013/final-standard-titles-v17-20261013/producer-confirmation.md',
        'sha256': CONFIRMATION_SHA, 'bytes': 8034}
    confirmation_raw = (ROOT / confirmation['candidate_local_path']).read_bytes()
    assert digest(confirmation_raw) == CONFIRMATION_SHA and len(confirmation_raw) == confirmation['bytes']
    for attachment in p['attachments'][:19]:
        content = (ROOT / attachment['candidate_local_path']).read_bytes()
        assert digest(content) == attachment['sha256'] and len(content) == attachment['bytes']
    assert p['subject_sha256'] == SUBJECT and p['input_manifest_sha256'] == MANIFEST
    return p, old

BASE = 'build/native-construction/m3-final-combination-astra-20261013/'
PACK = BASE + 'standard-packages-titles-formations-v17/'
FORMAL = 'data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013'
PRODUCER = PACK + 'installation-root/' + FORMAL + '.producer.json'
P_SHA = '1BCDFE9E8EFF650CA0F3DED764712AD20A808F378CE83573E8F52B12FCA412DE'
SUBJECT = '9C1717A02BED2166B0C2CA4DAD0A73C1B2FD187251083B9B15CB397D3C35633E'
MANIFEST = '99D62F093DFEF6940377C0CEECF49A5D7E7C760351B465B17C56287B6A28C126'
A_DIR = 'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/'
P_DIR = 'build/native-construction/m3-p-names-titles-20261013/'
OLD_HELPER = 'build/cli-construction/m3-local-two-scopes-assembly-sol-20261013/job-01/prepare_local_handoff.py'
LOSSLESS = 'build/cli-construction/m3-final-allusions-other-adjudication-astra-20261013/job-02/prepare_lossless_view.py'
FORMAT_HELPER = 'build/cli-construction/m3-final-organizations-counter-astra-20261013/job-01/assemble_review.py'
CHAIN_DIRS = [
 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02/',
 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/',
 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02/',
 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02/',
 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02/',
 'build/cli-construction/m3-changzun-cross-package-local-20261007-ce/job-01/',
 'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-02/',
 'data/nomenclature/batches/attempts/M3-titles-20261007-explanation-final/',
 'data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final/',
 'data/nomenclature/batches/attempts/M3-changzun-20261007-local-final/',
 'build/cli-construction/m3-techniques-places-titles-local-20261007-cr/job-03/',
 'build/cli-construction/m3-four-ready-downstream-counters-20261007-cv/job-04/',
 'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-01/',
 'build/cli-construction/m3-three-new-local-counters-20261011-dt/job-02/',
]
CHANGED = {'NOM-001360', 'NOM-002765', 'NOM-003127'}
STATUS = 'mechanical C preparation; unsigned P; no literary reading/decision/signature/acceptance'

spec = importlib.util.spec_from_file_location('existing_names_helper', ROOT / OLD_HELPER)
names = importlib.util.module_from_spec(spec)
spec.loader.exec_module(names)
digest, encode, leaves, get = names.digest, names.encode, names.leaves, names.get
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as pipeline

def jl(b):
    return [json.loads(l) for l in b.decode('utf-8-sig').splitlines() if l.strip()]

def tsv(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')), delimiter='\t'))

def dictionaries(x, ptr=''):
    if isinstance(x, dict):
        yield ptr, x
        for k, v in x.items(): yield from dictionaries(v, ptr + '/' + names.esc(k))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from dictionaries(v, ptr + '/' + str(i))

def mechanical(s):
    pure_path=s.startswith(('build/','data/','docs/','/root/')) and bool(re.fullmatch(r'[^\s|<>]+',s))
    pure_url=bool(re.fullmatch(r'https?://[^\s|<>]+',s))
    return not s or bool(re.fullmatch(r'[A-Fa-f0-9]{64}', s)) or pure_path or pure_url or bool(re.fullmatch(r'(NOM|REND|TERM|SU|RCP|DOS|NAME|FORM|ENPR|ENT|ALIAS|REL|SRC)-[A-Z0-9;/._#:-]+', s)) or bool(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', s))

def prepare():
    outputs, inputs, cache, docs, issues = {}, {}, {}, collections.OrderedDict(), []
    historical_absences = []
    def read(path, expected=None, purpose='exact mechanical dependency'):
        if path not in cache:
            b = (ROOT / path).read_bytes(); cache[path] = b
            inputs[path] = {'path': path, 'sha256': digest(b), 'bytes': len(b), 'purpose': purpose}
        b = cache[path]
        if expected and digest(b) != expected.upper(): raise ValueError(('input hash mismatch', path, expected, digest(b)))
        return b
    def js(path, expected=None, purpose='exact mechanical dependency'):
        return json.loads(read(path, expected, purpose))

    p = js(PRODUCER, P_SHA, 'dispatched unsigned complete 343-item P')
    assert p['subject_sha256'] == SUBJECT and p['input_manifest_sha256'] == MANIFEST
    assert len(p['item_records']) == 343 and not p.get('producer_task_id')
    assert p['mechanical_preparation']['final_producer_confirmed'] is False
    scope_ids = {x['item_id'] for x in p['item_records']}
    archive = p['complete_literary_evidence_archive']
    idx = js(archive['candidate_local_path'], archive['sha256'], 'only dispatched archive index, no whole-library scan')
    bypath = collections.defaultdict(list)
    for x in idx['files']:
        bypath[x['original_path']].append(x); bypath[x['formal_target_path']].append(x)
    selected = {}
    def need(path, expected=None, purpose='complete directly needed literary/source evidence', view=True):
        if path in selected:
            prior = selected[path]
            if expected: assert prior['sha256'] == expected.upper(), ('ambiguous expected version', path)
            if view: prior['view'] = True
            return cache[prior['resolved_path']]
        candidates = [ROOT / path]
        candidates += [ROOT / x['candidate_local_path'] for x in bypath.get(path, []) if not expected or x['sha256'] == expected.upper()]
        for q in candidates:
            if q.is_file() and (not expected or digest(q.read_bytes()) == expected.upper()):
                rel = q.relative_to(ROOT).as_posix(); b = read(rel, expected, purpose)
                selected[path] = {'original_path': path, 'resolved_path': rel, 'sha256': digest(b), 'bytes': len(b), 'purpose': purpose, 'view': view}
                return b
        issues.append({'path': path, 'expected_sha256': expected, 'issue': 'required exact original or same-hash archive unavailable', 'purpose': purpose})
        return None

    first = (JOB / 'stdout.jsonl').open('rb').readline().rstrip(b'\r\n')
    ev = json.loads(first); assert ev['type'] == 'thread.started'
    req = json.loads((JOB / 'request.json').read_bytes())
    assert req['requested_model'] == 'gpt-6.1-sol' and req['requested_effort'] == 'xhigh'
    assert req['args'][req['args'].index('--model') + 1] == 'gpt-6.1-sol'
    assert 'model_reasoning_effort="xhigh"' in req['args']
    outputs['identity.json'] = encode({'task_id': ev['thread_id'], 'role': 'mechanical preparation only', 'thread_started': ev, 'first_record_sha256_without_ending': digest(first), 'launch_model': req['requested_model'], 'launch_effort': req['requested_effort'], 'model_evidence_limit': 'Host launch config is exact; thread.started has no independent backend model/effort field. No fallback requested.'})
    for path in ['AGENTS.md', 'data/governance/schema.md', 'scripts/novel_pipeline.py', OLD_HELPER, LOSSLESS, FORMAT_HELPER]: read(path, purpose='applicable rules / existing mechanism reused; not literary reading')
    # Reuse already-locked names delivery, retaining its scope boundary (PERSONS).
    oldjob = str(Path(OLD_HELPER).parent).replace('\\', '/')
    for fn in ['handoff.md', 'input-locks.json', 'output-locks.json']:
        read(oldjob + '/' + fn, purpose='completed names mechanical handoff reuse; does not import PERSONS literary choices')
    oldlocked={f['path']:f['sha256'] for f in js(oldjob+'/output-locks.json')['files']}
    for path in [OLD_HELPER,oldjob+'/handoff.md',oldjob+'/input-locks.json']:
        read(path,oldlocked[path],'exact already-frozen names mechanism/handoff reuse')

    docs[PRODUCER] = p
    attached = {}
    for a in p['attachments']:
        b = need(a['candidate_local_path'], a['sha256'], 'complete current P attachment: ' + a['formal_target_path'])
        assert b is not None and len(b) == a['bytes']
        attached[Path(a['candidate_local_path']).name] = a['candidate_local_path']
    manifest = js(attached['input-manifest.json'])
    assert pipeline.canonical_payload_sha256(manifest) == MANIFEST
    assert manifest['item_inputs'] == [{'item_id': x['item_id'], 'm2_item_subject_sha256': x['m2_item_subject_sha256']} for x in p['item_records']]
    assert pipeline.canonical_payload_sha256([{'item_id': x['item_id'], 'item_subject_sha256': x['item_subject_sha256']} for x in sorted(p['item_records'], key=lambda x:x['item_id'])]) == SUBJECT

    # Current P packets: complete outputs and directly declared inputs, no recursive runtime recovery.
    for dn in ['strategy-supplement-20261013', 'carrier-source-confirmation-20261013', 'final-v8-titles-successor-20261013', 'local-celestial-bull-titles-20261013']:
        path = P_DIR + dn + '/output-locks.json'; b = need(path, purpose='original P exact frozen packet lock', view=False)
        if b is None: continue
        for f in json.loads(b)['files']:
            raw = need(f['path'], f['sha256'], 'original P frozen output; reading selection restricted to TITLES', view=Path(f['path']).suffix in {'.md', '.jsonl', '.json', '.tsv'} and Path(f['path']).name not in {'input-locks.json', 'output-locks.json'} and not any(t in Path(f['path']).name for t in ['verification', 'review.json','choices-persons-','choices-organizations-']))
            if raw is not None: assert len(raw) == f['bytes']
    # Original A explicitly locks the actual base/local chains and their attachments.
    ah = json.loads(need(A_DIR + 'handoff-locks.json', purpose='real original A identities and finite scope', view=False))
    alock = json.loads(need(A_DIR + 'input-locks.json', purpose='exact A direct dependency index', view=False))
    for f in alock['locks']:
        if any(f['path'].startswith(dr) for dr in CHAIN_DIRS[:5]):
            need(f['path'], f['sha256'], 'complete AH/AY/BS/BX/CB effective chain', view=Path(f['path']).suffix in {'.md', '.json', '.jsonl', '.tsv'} and not any(t in Path(f['path']).name for t in ['lock', 'verification', 'qa-', 'read-events', 'reading-register', 'source-read-log']))
    # Exact archive catalogue selection confined to directly required chain directories.
    keep = {'producer.md','counter-review.md','review.md','sources.md','sources-review.md','reading-scope.md','reading-scope.json','scope-inputs.json','item-review.tsv','form-review.tsv','precise-delta.json','review-index.json','findings.json','heading-heads.json','nie-use-bindings.json','dasi-use-bindings.json','title-inventory.json','adjudication.md','interface-dispositions.md','item-adjudication.tsv','form-adjudication.tsv','delta-adjudication.json','use-bindings.json','use-review.json','delta-review.json','source-context.json','source-context-supplement.json','bare-name-read-paragraphs.json','field-rationale.md','literary-delta.json','revision.md','decisions.json','decisions-inherited.md','precise-payload.json','combination-preview.md','use-notes.md','local-use-decisions.json','local-use-bindings.json','actual-use-routes.jsonl','source-inheritance.md','delta-review.md','use-review.md','local-use-review.json','route-dispositions.tsv'}
    for x in idx['files']:
        path = x['original_path']
        if (path.startswith(A_DIR) or any(path.startswith(dr) for dr in CHAIN_DIRS)) and Path(path).name in keep:
            need(path, x['sha256'], 'complete effective P/C/A prose and substantive attachments from P-bound archive')
    for fn in ['adjudication.md','interface-dispositions.md','item-adjudication.tsv','form-adjudication.tsv','delta-adjudication.json','reading-scope.md']:
        need(A_DIR + fn, purpose='full original titles A and all item/common conditions')

    # Validate actual frozen lock members, without turning unrelated lock inputs into reading scope.
    explicit_handoff_hashes={
        CHAIN_DIRS[10]:'1E7107DB99DA103734322E358CA3DB5802D6B21159B5D8E4B828E7762AA0C148',
        CHAIN_DIRS[11]:'E8E7D77DB5FD2EEB8D3C4190F15A734ADC095E9586FF4594575C2F43347AB427',
        CHAIN_DIRS[12]:'D3FD61A4A9D9C2DDEC98F7BC68217165A599BB4D766ABDC05F593EBBD2C7187D',
        CHAIN_DIRS[13]:'41637C841EAB4A48E0A1E9EABFA82E2936C364C23BC031B7C2AB0F157990CA6C',
    }
    for dr in CHAIN_DIRS[:7]+CHAIN_DIRS[10:]:
        if not (ROOT / (dr+'handoff-locks.json')).is_file() and dr+'handoff-locks.json' not in bypath:
            historical_absences.append({'path':dr+'handoff-locks.json','disposition':'Not fabricated or required anew. Actual original AH/AY prose is precisely locked by effective BS/A; original A explains the absent AY handoff.'})
            continue
        b = need(dr + 'handoff-locks.json', explicit_handoff_hashes.get(dr), purpose='chain identity and exact output locks', view=False)
        if b:
            obj = json.loads(b)
            outputs_list=obj.get('outputs',obj.get('artifacts',obj.get('files',[])))
            for f in outputs_list:
                fp=f['path'] if '/' in f['path'] else dr+f['path']
                if Path(fp).name in keep: need(fp, f['sha256'], 'substantive locked chain output')
            # Supplementary naming differs between existing packets. Choose actual
            # frozen literary/source outputs, excluding code/QA/log infrastructure.
            if dr in CHAIN_DIRS[10:]:
                for ptr,f in dictionaries(obj):
                    fp=f.get('path');sh=f.get('sha256')
                    if not isinstance(fp,str) or not isinstance(sh,str):continue
                    fp=fp if '/' in fp else dr+fp
                    if fp.startswith(dr) and Path(fp).suffix in {'.md','.json','.jsonl','.tsv'} and not any(t in Path(fp).name for t in ['lock','qa','verification','identity','manifest','reading-register','read-log']):
                        need(fp,sh,'complete five-reason/interface actual P/C output')
    # Display all selected structured payloads; mechanical fields remain in the lossless skeleton.
    def load(path, b):
        suffix = Path(path).suffix
        if suffix == '.json': return json.loads(b)
        if suffix == '.jsonl': return jl(b)
        if suffix == '.tsv': return {'columns': b.decode('utf-8-sig').splitlines()[0].split('\t'), 'rows': tsv(b)}
        return {'text': b.decode('utf-8-sig')}
    for path, info in list(selected.items()):
        if not info['view']: continue
        obj = load(path, cache[info['resolved_path']])
        if (path.startswith(P_DIR+'strategy-supplement-20261013/') or path.startswith(P_DIR+'carrier-source-confirmation-20261013/')) and Path(path).suffix=='.jsonl':
            pairs=[(n,x) for n,x in enumerate(obj) if any(isinstance(v,str) and v in scope_ids for ptr,v in leaves(x))]
            # Entire relevant records, including their old values/limits, never field summaries.
            if len(pairs)!=len(obj):
                info['view_selection']={'complete_exact_record_pointers':['/'+str(n) for n,x in pairs],'original_record_count':len(obj),'selected_record_count':len(pairs),'basis':'existing structural item IDs in TITLES; no English-string association'}
                if not pairs: info['view']=False;continue
                scoped={'exact_original_records':[{'original_json_pointer':'/'+str(n),'record':x} for n,x in pairs]}
                for entry in scoped['exact_original_records']:assert get(obj,entry['original_json_pointer'])==entry['record']
                obj=scoped
        docs[path] = obj
    # Exact md references in current evidence may carry shared boundaries; full prose is retained.
    refs = set()
    for path in [PRODUCER]+list(attached.values()):
        obj = docs[path]
        for ptr, node in dictionaries(obj):
            for pk,hk in [('path','sha256'),('source_path','source_sha256'),('P_path','P_sha256'),('C_group_path','C_group_sha256'),('A_path','A_sha256'),('effective_package_A_path','effective_package_A_sha256')]:
                rp, sh = node.get(pk), node.get(hk)
                if isinstance(rp,str) and rp.endswith('.md') and isinstance(sh,str) and re.fullmatch('[A-Fa-f0-9]{64}',sh): refs.add((rp,sh))
    for path, sha in sorted(refs):
        b = need(path, sha, 'direct full prose source or cross-package contextual boundary; no new adjudication')
        if b is not None: docs[path] = load(path,b)

    arows = tsv(need(A_DIR + 'item-adjudication.tsv'))
    amap = {x['item_id']:(n+2,x) for n,x in enumerate(arows)}
    ids = [x['item_id'] for x in p['item_records']]
    assert len(amap) == 343 and set(amap) == set(ids)
    handoffs=jl(cache[attached['exact-P-scope-handoffs.jsonl']])
    assert [x['item_id'] for x in handoffs]==ids, 'handoff line mapping is not in P item order'
    for x in p['item_records']:
        q=x['exact_current_projection'];sel=q['selection']
        selected_r=[r for r in q['rendering_candidates'] if r['rendering_id']==x['selected_rendering_id']]
        assert len(selected_r)==1 and selected_r[0]['english_form']==sel['english_main']
        assert x['n4_system_review']['canonical_rendering']==sel['english_main']
    uses = jl(cache[attached['actual-use-current.jsonl']])
    wrappers = [(i+1,x) for i,x in enumerate(uses) if x['current_projection'].get('route','').startswith('same-original-P-TITLES-')]
    assert len(uses) == 969 and len(wrappers) == 9
    wrapper_witness = []
    paragraphs={x['paragraph_id']:x for x in jl(need(P_DIR+'local-celestial-bull-titles-20261013/read-current-source-paragraphs.jsonl'))}
    surface_checks=[]
    for line, w in wrappers:
        route,path,sh,num = w['association']['source_tuple']
        b = need(path,sh,'exact new nine source wrapper original')
        rawline = b.splitlines()[num-1]
        raw = json.loads(rawline)
        assert digest(rawline) == w['association']['raw_record_sha256']
        assert raw == w['current_projection']['payload']
        assert pipeline.canonical_payload_sha256([route,path,sh,num]) == w['association']['source_key_sha256']
        if 'anchor' in raw:
            pr=paragraphs[raw['anchor']]
            assert raw['source_sha256']==pr['critical_sha256']==digest(pr['zh_critical'].encode('utf8'))
            a,b=raw['span_0_based'];assert pr['zh_critical'][a:b]==raw['surface']
            surface_checks.append({'anchor':raw['anchor'],'span_0_based':[a,b],'surface':raw['surface'],'critical_sha256':pr['critical_sha256'],'mechanical_result':'exact source hash and surface span match locked paragraph'})
        wrapper_witness.append({'attachment_line_1_based':line,'source_tuple':w['association']['source_tuple'],'source_key_sha256':w['association']['source_key_sha256'],'raw_record_sha256':w['association']['raw_record_sha256'],'complete_wrapper':w})
    outputs['nine-new-source-wrappers.json'] = encode(wrapper_witness)

    # Inherit all original A text and item dispositions verbatim, with blank new C fields.
    predecessor = {'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':p['batch_id'],'producer_receipt_id':next(r['reserved_receipt_id'] for r in p['reserved_receipts_only'] if r['role']=='producer'),'producer_output_sha256':P_SHA,'subject_sha256':SUBJECT,'input_manifest_sha256':MANIFEST,'counter_reviewer_task_id':None,'recommendation':None,'status':'unfilled mechanical predecessor; not a counter-review','inherited_A_common_text_exact':need(A_DIR+'adjudication.md').decode('utf-8-sig'),'inherited_A_interface_text_exact':need(A_DIR+'interface-dispositions.md').decode('utf-8-sig'),'original_chain_identities_exact':ah,'item_reviews':[]}
    predecessor['inherited_effective_adjudication_texts_exact']=[{'path':path,'sha256':selected[path]['sha256'],'text':cache[selected[path]['resolved_path']].decode('utf-8-sig')} for path in docs if Path(path).name=='adjudication.md' and path.startswith('data/nomenclature/batches/') and path!=A_DIR+'adjudication.md']
    mapping=[]
    for i,x in enumerate(p['item_records']):
        n,ar=amap[x['item_id']]; chain=x['effective_inherited_literary_chain']
        row={'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256'],'recommendation':None,'reason':None,'inherited_A_row_exact':ar,'inherited_A_row_locator':{'path':A_DIR+'item-adjudication.tsv','sha256':digest(need(A_DIR+'item-adjudication.tsv')),'line_1_based':n},'effective_inherited_literary_chain_exact':chain,'current_projection_pointer':f'/item_records/{i}/exact_current_projection','current_actual_uses_pointer':f'/item_records/{i}/actual_uses','complete_handoff_locator':{'path':attached['exact-P-scope-handoffs.jsonl'],'line_1_based':i+1},'new_C_disposition':None}
        row['complete_current_P_scope_handoff_exact']=handoffs[i]
        predecessor['item_reviews'].append(row)
        mapping.append({'item_id':x['item_id'],'producer_pointer':f'/item_records/{i}','item_subject_sha256':x['item_subject_sha256'],'historical_A_line_1_based':n,'historical_A_group':ar['A_group_ref'],'original_P_path':ar['A_covered_P_line_path'],'original_P_line_1_based':ar['producer_line'],'current_head':x['exact_current_projection']['selection']['english_main'],'historical_A_head':ar['reviewed_effective_rendering'],'head_differs_from_historical_A':x['exact_current_projection']['selection']['english_main']!=ar['reviewed_effective_rendering'],'v17_changed_item':x['item_id'] in CHANGED,'complete_handoff_line_1_based':i+1})
    outputs['counter-review.predecessor.json']=encode(predecessor)
    outputs['item-original-map.jsonl']=names.jsonl_bytes(mapping)

    # Mechanical operation verification against current nested projections.
    byid={x['item_id']:x for x in p['item_records']}; opchecks=[]
    for dn,fn in [('final-v8-titles-successor-20261013','exact-field-deltas.jsonl'),('local-celestial-bull-titles-20261013','exact-current-field-deltas.jsonl')]:
        for num,op in enumerate(jl(need(P_DIR+dn+'/'+fn)),1):
            q=byid[op['item_id']]['exact_current_projection']; table=op['table']; rows=None
            if table.endswith('english-main-selections.tsv'): rows=[q['selection']]
            elif table.endswith('rendering-candidates.tsv'):rows=q['rendering_candidates']
            elif table.endswith('name-analysis.tsv'):rows=q['name_analysis']
            elif table.endswith('english-precedents.tsv'):rows=q['english_precedents']
            elif table.endswith(('terms.tsv','entities.tsv')):rows=q['promotion']['owner_rows']
            if rows is None:
                opchecks.append({'source':P_DIR+dn+'/'+fn,'line':num,'mechanical_result':'table not represented by this projection; not judged'});continue
            hit=[r for r in rows if all(r.get(k)==v for k,v in op['row_key'].items())]
            assert len(hit)==1 and hit[0][op['field']]==op['after'],('current after not transmitted',op['item_id'],table,op['field'])
            opchecks.append({'source':P_DIR+dn+'/'+fn,'line':num,'item_id':op['item_id'],'field':op['field'],'mechanical_result':'exact after equals current projection'})

    # Existing lossless view: exact string dictionary and complete location/structure map.
    units=[]; exact={}; occurrences=[]; skeleton=[]; mechanical_values=[]
    def compact(v,path,ptr=''):
        if isinstance(v,dict):return {k:compact(x,path,ptr+'/'+names.esc(k)) for k,x in v.items()}
        if isinstance(v,list):return [compact(x,path,ptr+'/'+str(i)) for i,x in enumerate(v)]
        if not isinstance(v,str) or mechanical(v):
            mechanical_values.append({'path':path,'pointer':ptr,'value':v});return v
        if v not in exact:
            exact[v]=len(units)
            units.append({'n':len(units),'text':v,'first_location':{'path':path,'pointer':ptr}})
        n=exact[v];occurrences.append({'path':path,'pointer':ptr,'reference':n})
        return {'__exact_text_unit__':n}
    def expand(v):
        if isinstance(v,dict):
            if set(v)=={'__exact_text_unit__'}:return units[v['__exact_text_unit__']]['text']
            return {k:expand(x) for k,x in v.items()}
        if isinstance(v,list):return [expand(x) for x in v]
        return v
    source_aliases = {path:'S'+str(n).zfill(3) for n,path in enumerate(docs)}
    for path,obj in docs.items():
        c=compact(obj,path);assert expand(c)==obj
        skeleton.append({'path':path,'sha256':digest(read(selected[path]['resolved_path'])) if path in selected else P_SHA,'complete_structure':c})
    outputs['exact-text-units.jsonl']=names.jsonl_bytes(units)
    outputs['exact-text-references.jsonl']=names.jsonl_bytes(occurrences)
    outputs['lossless-view-map.json']=encode({'sources':skeleton,'unit_count':len(units),'meaning':'Exact full strings only; originals, all fields, order, values and relationships reconstruct exactly. Not a reading log.'})
    outputs['mechanical-field-map.jsonl']=names.jsonl_bytes(mechanical_values)
    chunks=[]; current=''; spans=[]
    for u in units:
        # Stable fixed-size slices: long unique text is fully shown, never abbreviated.
        for start in range(0,len(u['text']),6000):
            text=u['text'][start:start+6000]
            line=f"\n# exact {u['n']} chars {start}:{start+len(text)} | {source_aliases[u['first_location']['path']]}#{u['first_location']['pointer']}\n{text}\n"
            if current and len(current)+len(line)>14000:chunks.append(current);current=''
            spans.append({'unit':u['n'],'char_start':start,'char_end':start+len(text),'chunk':len(chunks)})
            current+=line
    if current:chunks.append(current)
    for i,s in enumerate(chunks):outputs[f'reading/read-chunk-{i:03d}.txt']=s.encode('utf8')
    outputs['reading-index.json']=encode({'chunks':[{'path':f'reading/read-chunk-{i:03d}.txt','chars':len(s),'sha256':digest(s.encode('utf8'))} for i,s in enumerate(chunks)],'unit_spans':spans,'source_order':list(docs),'source_aliases':source_aliases,'item_source_mapping':'item-original-map.jsonl','original_source_resolution':list(selected.values()),'reading_claim':'Prepared complete displays only. This mechanical task records no literary reading, adoption or judgment.'})
    archive_gaps=[]
    for path,info in selected.items():
        if not (info['view'] or Path(path).name in {'handoff-locks.json','input-locks.json'}) or not (path.startswith('build/cli-construction/') or path.startswith('data/nomenclature/batches/')):continue
        hits=[x for x in bypath.get(path,[]) if x['sha256']==info['sha256']]
        valid=None
        for x in hits:
            q=ROOT/x['candidate_local_path']
            if q.is_file() and digest(q.read_bytes())==info['sha256']:
                read(x['candidate_local_path'],info['sha256'],'same-hash directly needed existing archive copy')
                valid=x;break
        if valid:
            info['verified_archive_copy']={'path':valid['candidate_local_path'],'formal_target_path':valid['formal_target_path'],'sha256':valid['sha256']}
        else:
            rel='necessary-archive/'+path
            outputs[rel]=cache[info['resolved_path']]
            info['exact_job_copy']={'path':(JOB/rel).relative_to(ROOT).as_posix(),'sha256':info['sha256']}
            archive_gaps.append({'original_path':path,'sha256':info['sha256'],'bytes':info['bytes'],'exact_job_copy':info['exact_job_copy'],'reason':'required locked original is locally available; no verified same-hash copy at dispatched archive index'})
    outputs['necessary-originals.json']=encode({'files':list(selected.values()),'missing_required_exact_originals':issues,'archive_missing_but_exact_original_available':archive_gaps,'historical_absences_not_new_requirements':historical_absences,'archive_index':archive,'search_limit':'P-bound index, declared frozen outputs and directly required directories/references only; no repository rescan'})
    outputs['input-locks.json']=encode({'task_id':ev['thread_id'],'producer_sha256':P_SHA,'subject_sha256':SUBJECT,'manifest_sha256':MANIFEST,'files':sorted(inputs.values(),key=lambda x:x['path']),'meaning':'mechanical byte verification, not literary reading'})
    counts={'items':343,'current_aggregate_use_records':len(uses),'new_wrappers':9,'P_attachments':len(p['attachments']),'effective_view_sources':len(docs),'exact_unique_text_units':len(units),'text_occurrences':len(occurrences),'reading_chunks':len(chunks),'input_locks':len(inputs),'missing_required_originals':len(issues),'archive_gaps_exactly_copied_in_job':len(archive_gaps),'current_exact_operation_checks':len(opchecks)}
    outputs['limited-qa.json']=encode({'status':STATUS,'counts':counts,'exceptions_first':issues,'archive_gaps_exact_copies':archive_gaps,'checks':{'dispatch_hash_subject_manifest':True,'manifest_canonical_and_M2_item_bindings':True,'batch_subject_from_declared_item_hashes':True,'original_A_exact_343_item_membership':True,'whole_selected_view_reconstruction_exact':True,'all_new_C_signatures_and_recommendations_blank':all(x['recommendation'] is None and x['new_C_disposition'] is None for x in predecessor['item_reviews']),'nine_wrapper_source_keys_and_original_record_hashes':True,'343_handoff_line_mappings_and_selected_current_heads':True},'current_P_field_transmission':opchecks,'new_wrapper_source_anchor_checks':surface_checks,'limits':['No full canonical per-item recomputation from candidate ledgers: declared item hashes and exact projections retained.','969 aggregate records do not assert 969 distinct novel examples.','Full literary read and independent C/A decisions are still required.','Shared original-P JSONL packets retain complete selected TITLES records with exact original pointers; unrelated PERSONS/ORGANIZATIONS records are not an extra reading obligation. All current P/19 attachments are complete.','Unsigned exact P cannot be dispatched as a signed P.','No M2 guard, new guard, formal registry write or acceptance.']})
    outputs['handoff.md']=handoff(counts,ev['thread_id']).encode('utf8')
    return outputs,counts

def handoff(c,task):
    return f'''# TITLES343 下一轮独立 C 机械准备

整理身份：`{task}`，取本 job 第一条 thread.started。宿主实际启动配置 GPT-6.1 Sol/xhigh；日志不独立报告后端模型。仅机械准备，无文学实读、采用、C/A 签名或接受。

准确输入：v17 unsigned P，SHA `{P_SHA}`；subject `{SUBJECT}`；manifest `{MANIFEST}`。原 P `/root/m3_p_names_titles` 尚须由主任务核真实确认及准确最终稿。签名后若只有治理字段改变，343 item_records、19 附件及本读域同字节，可继承本视图；C 的 producer_output_sha256 必须改绑实际签稿 SHA，不能使用 unsigned SHA 冒充。

直接读法：先看 `reading-index.json` 的 source_order 与 item-original-map.jsonl，再按 reading/read-chunk-000.txt 起顺序读完 {c['reading_chunks']} 个小段。每段展示独有原文字节对应的完整字符范围；相同全文仅展示一次，exact-text-references.jsonl 保留所有复用位置，lossless-view-map.json 保留全部嵌套结构/原字段/关系。`python -B prepare_local_handoff.py --read-chunk 0` 或 `--item NOM-001360` 可直接显示，C 无需开发脚本。哈希、路径、ID等在 mechanical-field-map.jsonl，原锁定输入通过 necessary-originals.json 直达。

完整读域含当前343项、全部19附件与{c['current_aggregate_use_records']}条当前聚合用法、AH/AY/BS/BX/CB有效全文及直接附件、原A逐项/共同限制、有效长尊与五说明/接口后继、原P strategy/carrier补稿的全部TITLES完整记录及两个新后继完整论证。共享补稿的本包记录按已有结构ID定位，原pointer和完整记录均保留；无关PERSONS/ORGANIZATIONS记录不扩成读域。nine-new-source-wrappers.json 展开九包装并验证原记录/源键，不是九个独立小说用例。原 Heavenly Bull、Five-Phases A 原字节保留；新 Celestial Bull、Five-Element 是准确新P提案，待独立C/A处分。其他包所引文本仅保接口责任，本任务不裁词。

counter-review.predecessor.json 是现有 m3-n2-n4-naming-counter-review schema 的未填前件：343项逐条承入原A原行、原真实身份、有效链和当前映射，共同原A全文及接口限度完整承入。所有新 C recommendation、reason、new_C_disposition 与身份留空；预留收据不是签名。C须完整阅读有效链与当前完整内容，然后只交现有可读 review.md 和必要简短差异意见，明确未变有效判断/实际用法的处分及新选择判断；无需另填表或写工具。names整理按真实意见填本前件，使用现有独立C格式路径/本适配器 `--format-existing-review` 核标准稿，再由该真实C确认准确字节。不得从 inherited_A 自动生成新 recommendation。

短格式命令（整理者使用，C只交可读意见）：`python -B prepare_local_handoff.py --format-existing-review <已由真实意见整理的现有schema JSON> --signed-producer <准确签稿路径> --c-log <该C自己的stdout.jsonl> --out-dir <本job未冻结的新子目录>`。该命令只承接显式意见；signed P须保持本item/附件字节，且身份为原P。生成candidate与格式QA不代签；真实C最后确认candidate SHA，主任务绑定准确收据。原确认新字节不可沿旧锁冒充通过。

异常优先QA：limited-qa.json，必要原件缺失 {c['missing_required_originals']} 件；派单archive index缺少同SHA副本但本地原件准确可取的 {c['archive_gaps_exactly_copied_in_job']} 件已逐字复制到 necessary-archive/，necessary-originals.json 给准确路径/锁与缺档范围，不重扫全库。AH/AY无历史handoff不列新缺件，实际正文沿BS/A精确锁继承。输入、映射、去重重建和本次窄传递均是机械验证，不减文学判断。

复用来源：已冻 names prepare_local_handoff.py 的哈希/定位/本job写入机制；现成 prepare_lossless_view.py 的精确字典/映射/小段思想（本适配仅折叠完整相同字符串）；现成 organizations assemble_review.py 的标准键/覆盖/哈希路径。没有新协调协议、组合根、ID分配或管理层。复现 `python -B prepare_local_handoff.py --verify`；output-locks.json 冻结所有输出与脚本。本任务完成后安全结束；M3未验收，M4/试译未授权。
'''

def write(rel,b):
    names.JOB=JOB
    names.safe_write(rel,b)

def format_review(args):
    # Existing schema only; mechanical names formatter consumes actual C opinions.
    c_log = getattr(args, 'c_log', None)
    native_c = getattr(args, 'native_c_task_id', None)
    assert bool(c_log) != bool(native_c), 'choose exactly one of --c-log or --native-c-task-id'
    target=format_target(args.out_dir)
    p,old=checked_producer(args.signed_producer)
    assert p['subject_sha256']==SUBJECT and p['input_manifest_sha256']==MANIFEST
    if native_c:
        assert native_c == NATIVE_C_TASK_ID, 'only the explicitly dispatched native C is authorized'
        assert target.parent == C_OUTPUT_ROOT.resolve(), 'native mode requires a new direct child of the authorized C directory'
        c_task_id, ev = native_c, None
    else:
        ev=json.loads(Path(c_log).open('rb').readline());assert ev['type']=='thread.started'
        c_task_id=ev['thread_id']
    assert c_task_id not in {p['producer_task_id'],json.loads((JOB/'stdout.jsonl').open('rb').readline())['thread_id']}
    if target.parent == C_OUTPUT_ROOT.resolve():
        assert c_task_id == NATIVE_C_TASK_ID, 'authorized real C only'
    src=Path(args.format_existing_review).read_bytes();r=json.loads(src)
    assert r.get('counter_reviewer_task_id')==c_task_id
    assert r['producer_output_sha256']==digest(Path(args.signed_producer).read_bytes())
    assert r['subject_sha256']==SUBJECT and r['batch_id']==old['batch_id']
    assert r['schema_version']==1 and r['dossier_type']=='m3-n2-n4-naming-counter-review' and r['stage']=='M3'
    errors=pipeline._required_object_keys(r,pipeline.M3_N2N4_REVIEW_REQUIRED_KEYS,label='actual C formatted candidate')
    indexed=pipeline._records_by_declared_item_set(r['item_reviews'],[x['item_id'] for x in p['item_records']],label='item_reviews',errors=errors)
    byid={x['item_id']:x for x in p['item_records']}
    for item,(n,x) in indexed.items():
        errors+=pipeline._required_object_keys(x,pipeline.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS,label=item)
        if x.get('recommendation') not in {'accepted','rework-required','unresolved'}:errors.append(item+' requires actual explicit C recommendation')
        if x.get('item_subject_sha256')!=byid[item]['item_subject_sha256']:errors.append(item+' subject mismatch')
    assert not errors, errors
    predecessor=json.loads((SOURCE_JOB/'counter-review.predecessor.json').read_bytes())
    # Actual authored decisions replace only new-C fields; history remains exact.
    inherited={x['item_id']:x for x in predecessor['item_reviews']}
    for x in r['item_reviews']:
        base=inherited[x['item_id']]
        for k in ['inherited_A_row_exact','inherited_A_row_locator','effective_inherited_literary_chain_exact','current_projection_pointer','current_actual_uses_pointer','complete_handoff_locator','complete_current_P_scope_handoff_exact']:
            if k in x:assert x[k]==base[k],('historical/prepared field changed',x['item_id'],k)
            else:x[k]=base[k]
    for k in ['inherited_A_common_text_exact','inherited_A_interface_text_exact','original_chain_identities_exact','inherited_effective_adjudication_texts_exact']:
        if k in r:assert r[k]==predecessor[k],('historical common text changed',k)
        else:r[k]=predecessor[k]
    target.mkdir(parents=True, exist_ok=False)
    (target/'counter-review.candidate.json').write_bytes(encode(r))
    qa={'status':'mechanically formatted actual C candidate; awaits same real C exact-byte confirmation','actual_C_event':ev,'input_opinions_sha256':digest(src),'producer_sha256':r['producer_output_sha256'],'candidate_sha256':digest(encode(r)),'errors':errors,'registry_written':False,'literary_recommendations_added_by_formatter':False}
    if native_c:
        qa['actual_C_identity_source']={
            'mode':'native', 'canonical_task_name':c_task_id,
            'dispatch_source':'Main-task instruction reports actual collaboration.spawn_agent return with this canonical task_name.',
            'existence_verified_by_formatter':False, 'cli_thread_started_verified':False,
            'required_confirmation':'Same native C confirms the exact final counter-review.json; main task verifies actual identity and delivery before archiving or receipt registration.'}
    (target/'format-qa.json').write_bytes(encode(qa))
    print(json.dumps({'candidate':str(target/'counter-review.candidate.json'),'sha256':digest(encode(r)),'status':'not signed by this mechanical task'}))

def main():
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True)
    for flag in ['draft','verify','freeze']:g.add_argument('--'+flag,action='store_true')
    g.add_argument('--read-chunk',type=int);g.add_argument('--item');g.add_argument('--format-existing-review')
    ap.add_argument('--signed-producer');ap.add_argument('--out-dir')
    identity=ap.add_mutually_exclusive_group(required=True)
    identity.add_argument('--c-log',help='Actual CLI C stdout.jsonl; first record must be thread.started.')
    identity.add_argument('--native-c-task-id',help='Only the explicitly dispatched native canonical task_name is allowed; not proof of existence.')
    a=ap.parse_args()
    assert a.format_existing_review, 'this compatibility copy exposes only --format-existing-review; original reader stays at SOURCE_JOB'
    assert a.signed_producer and a.out_dir
    if a.read_chunk is not None:print((JOB/f'reading/read-chunk-{a.read_chunk:03d}.txt').read_text(encoding='utf8'));return
    if a.item:
        p=json.loads((ROOT/PRODUCER).read_bytes());x=next(x for x in p['item_records'] if x['item_id']==a.item)
        print(json.dumps(x,ensure_ascii=False,indent=2));return
    if a.format_existing_review:format_review(a);return
    lockpath=JOB/'output-locks.json'
    if a.draft or a.freeze:assert not lockpath.exists(),'frozen output cannot be rewritten'
    output,counts=prepare()
    if a.draft:
        # Remove only this task's previous unfrozen reading chunks, all resolved in JOB.
        for stale in (JOB/'reading').glob('read-chunk-*.txt'):
            assert stale.resolve().is_relative_to(JOB)
            if stale.relative_to(JOB).as_posix() not in output:stale.unlink()
    for rel,b in output.items():
        if a.draft:write(rel,b)
        else:assert (JOB/rel).read_bytes()==b,('output changed/nonreproducible',rel)
    if a.freeze:
        files=[{'path':(JOB/rel).relative_to(ROOT).as_posix(),'sha256':digest(b),'bytes':len(b)} for rel,b in sorted(output.items())]
        b=Path(__file__).read_bytes();files.append({'path':Path(__file__).relative_to(ROOT).as_posix(),'sha256':digest(b),'bytes':len(b)})
        write('output-locks.json',encode({'task_id':json.loads(output['identity.json'])['task_id'],'status':STATUS,'files':files}))
    if lockpath.exists():
        for f in json.loads(lockpath.read_bytes())['files']:assert digest((ROOT/f['path']).read_bytes())==f['sha256']
    print(json.dumps({'mode':vars(a),'counts':counts,'output_lock_sha256':digest(lockpath.read_bytes()) if lockpath.exists() else None},ensure_ascii=False))

if __name__=='__main__':main()
