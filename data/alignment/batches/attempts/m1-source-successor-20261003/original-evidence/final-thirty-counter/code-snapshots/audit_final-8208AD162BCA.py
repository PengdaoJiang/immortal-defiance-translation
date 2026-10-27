"""Independent read-only audit of the frozen 30-paragraph M1 producer.

All mutation and test fixtures stay under this job. No assembler is invoked.
Run with python -B audit_final.py; existing audit output is never overwritten.
"""
import copy
import argparse
import csv
import difflib
import hashlib
import importlib.util
import itertools
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
PJOB = ROOT / 'build/cli-construction/resume-m1-final-thirty-producer-20261003-a/job-01'
PRIOR = ROOT / 'build/cli-construction/resume-m1-dependency-two-counter-20261003-a/job-02'
PKG = PJOB / 'package'
OUT = JOB / 'audit'
ISO = OUT / 'isolated'
EXPECTED_CODE = 'E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3'

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def put(path, value):
    path.relative_to(JOB)
    path.parent.mkdir(parents=True, exist_ok=True)
    assert not path.exists(), path
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))

def table(path):
    with path.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, delimiter='\t')
        return reader.fieldnames, list(reader)

def checklock(root, row):
    q = root / row['path']
    data = q.read_bytes()
    assert len(data) == row.get('bytes', row.get('length')), q
    assert sha(data) == row['sha256'], q

def thread(job, identity):
    request = load(job / 'request.json')
    assert request['status'] == 'completed' and request['exit_code'] == 0
    found = [json.loads(line)['thread_id'] for line in (job / 'stdout.jsonl').read_text(encoding='utf-8').splitlines()
             if json.loads(line).get('type') == 'thread.started']
    assert found == [identity] and request['task_id'] == identity
    return {'request_status': request['status'], 'thread_started': found[0], 'exit_code': request['exit_code']}

def import_pipeline(root, name):
    sys.path.insert(0, str(root / 'scripts'))
    spec = importlib.util.spec_from_file_location(name, root / 'scripts/novel_pipeline.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def main():
    global OUT, ISO
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=OUT)
    args = parser.parse_args()
    OUT = args.output_dir.resolve()
    OUT.relative_to(JOB)
    ISO = OUT / 'isolated'
    assert not OUT.exists(), 'fresh audit required'
    identities = {'final_P': thread(PJOB, '01a101dc-83b5-7a00-baff-6673b965334a'),
                  'prior_29_P': thread(PRIOR, '01a101be-2d5a-7551-8a6d-35d71ad08425')}
    freeze_counts = {}
    for job in [PJOB, PRIOR]:
        frozen = load(job / 'frozen-files.json')
        for row in frozen['files']:
            checklock(job, row)
        freeze_counts[job.relative_to(ROOT).as_posix()] = len(frozen['files'])
    locks = load(PKG / 'input-locks.json')
    protected = {}
    formal_drift = []
    shared_root = ROOT / 'build/staging/m1-source-merge-20261003-a'
    for label, root in [('formal', ROOT), ('shared', shared_root)]:
        for rel, row in locks[label].items():
            actual = {'length': (root / rel).stat().st_size, 'sha256': sha((root / rel).read_bytes())}
            protected[str(root / rel)] = actual
            if actual != {k: row[k] for k in ['length', 'sha256']}:
                formal_drift.append({'label': label, 'path': rel, 'locked': row, 'actual': actual})
    print('all frozen bytes verified; external drift paths:', [r['path'] for r in formal_drift], flush=True)
    shutil.copytree(PKG / 'isolated', ISO)
    p = import_pipeline(ISO, 'independent_m1_pipeline')
    assert sha((ISO / 'scripts/novel_pipeline.py').read_bytes()) == EXPECTED_CODE
    config, _, lines, records, corpus, critical = p._current_corpus_for_assembly()
    _, logs = p.apply_patches(lines, config)
    assert critical == 'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00'
    assert sha(('\r\n'.join(r.text for r in records) + '\r\n').encode('utf-8')) == critical
    assert sha((PKG / 'build/zh-critical.txt').read_bytes()) == critical
    corpora = {'final': corpus}
    logsets = {'final': logs}
    hashes = {'final': critical}
    for label, root, digest in [('formal', ROOT, 'AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46'),
                                ('29', PRIOR / 'package/isolated', '35F024FBF4BE06768A0AB8982E62BD2B9B78265DDE7B99D95F74680E78EB4B99')]:
        with mock.patch.object(p, 'ROOT', root), mock.patch.object(p, 'CONFIG_PATH', root / 'project.json'):
            c, _, l, _, co, digest_actual = p._current_corpus_for_assembly()
            _, log = p.apply_patches(l, c)
        assert digest_actual == digest and l == lines
        corpora[label], logsets[label], hashes[label] = co, log, digest_actual
    paras = {label: {r.paragraph_id: r for r in co.paragraphs} for label, co in corpora.items()}
    changes = {}
    for label in ['formal', '29']:
        changed = []
        for a, b in itertools.zip_longest(corpora[label].paragraphs, corpus.paragraphs):
            assert a is not None and b is not None
            aa, bb = asdict(a), asdict(b)
            fields = {k for k in aa if aa[k] != bb[k]}
            assert fields <= {'zh_critical', 'critical_sha256', 'patch_ids'}, (a.paragraph_id, fields)
            if fields:
                changed.append(a.paragraph_id)
        changes[label] = changed
        assert corpora[label].volumes == corpus.volumes
        assert corpora[label].paratext_paragraphs == corpus.paratext_paragraphs
        for a, b in zip(corpora[label].units, corpus.units, strict=True):
            aa, bb = asdict(a), asdict(b)
            assert {k for k in aa if aa[k] != bb[k]} <= {'critical_sha256', 'character_count'}
        currentlog = {r['patch_id']: r for r in logs}
        assert all(currentlog[r['patch_id']] == r for r in logsets[label])
    assert len(changes['formal']) == 30 and changes['29'] == ['SU-001029-P0026']
    declared = load(PKG / 'source-verification.json')
    assert changes['formal'] == [r.paragraph_id for r in corpus.paragraphs if r.paragraph_id in {x['paragraph_id'] for x in declared['paragraph_changes']}]
    for r in declared['paragraph_changes']:
        assert asdict(paras['formal'][r['paragraph_id']]) == r['before']
        assert asdict(paras['final'][r['paragraph_id']]) == r['after']
    assert len(corpus.paragraphs) == 120697
    patch = load(ISO / 'data/editorial/patches.json')
    oldpatch = load(ROOT / 'data/editorial/patches.json')
    patch29 = load(PRIOR / 'package/isolated/data/editorial/patches.json')
    assert patch['patches'][:len(oldpatch['patches'])] == oldpatch['patches']
    assert patch['patches'][:-1] == patch29['patches']
    assert (len(oldpatch['patches']), len(patch29['patches']), len(patch['patches'])) == (370, 399, 400)
    assert tuple(len(logsets[k]) for k in ['formal', '29', 'final']) == (358, 387, 388)
    _, issues = table(ISO / 'data/editorial/issues.tsv')
    _, links = table(ISO / 'data/editorial/issue-scopes.tsv')
    _, oldissues = table(ROOT / 'data/editorial/issues.tsv')
    _, oldlinks = table(ROOT / 'data/editorial/issue-scopes.tsv')
    assert issues[:len(oldissues)] == oldissues and links[:len(oldlinks)] == oldlinks
    assert len(issues) - len(oldissues) == 21
    noteedits = load(PKG / 'table-note-diff.json')
    _, links29 = table(PRIOR / 'package/isolated/data/editorial/issue-scopes.tsv')
    assert len(noteedits) == 6
    for r in noteedits:
        a = next(v for v in links29 if (v['scope_id'],v['issue_id']) == (r['scope_id'],r['issue_id']))
        b = next(v for v in links if (v['scope_id'],v['issue_id']) == (r['scope_id'],r['issue_id']))
        assert a['notes'] == r['before'] and b['notes'] == r['after']
        assert {k:v for k,v in a.items() if k!='notes'} == {k:v for k,v in b.items() if k!='notes'}
        assert r['before'].removesuffix('仅隔离候选，现行正式表与范围接受状态未改。') == r['after'].removesuffix('该提案形成时尚未实施；现行处置以本次锁定补丁、生成文本及收据为准。')
    scopes = p.chinese_alignment_scopes(corpus)
    evidence = p.chinese_alignment_scope_evidence(corpus)
    batches = p.chinese_alignment_batches(corpus)
    assert all(batches == p.chinese_alignment_batches(corpora[k]) for k in ['formal','29'])
    rows = {r['scope_id']: r for r in load(PKG / 'scope-payload-projection.json')}
    _, formalrows_list = table(ROOT / 'data/alignment/zh-review.tsv')
    formalrows = {r['scope_id']: p.governed_subject_payload(r,exclude_status=False) for r in formalrows_list}
    rows29 = {r['scope_id']: r for r in load(PRIOR / 'package/scope-payload-projection.json')}
    _, oldreceipts = table(PKG / 'prestate/registry.tsv')
    receiptsbyid = {r['receipt_id']:r for r in oldreceipts}
    _, Ptemplates = table(PKG / 'candidate-producer-receipts.unbound.tsv')
    index = load(PKG / 'batch-index.json')
    batch_audit = []
    seen = []
    changed_scopes = []
    manifest_sets = {k: {} for k in ['formal','29','final']}
    cached = {k:(p.chinese_alignment_scopes(co),p.chinese_alignment_scope_evidence(co)) for k,co in corpora.items()}
    for i,(batch,e,template) in enumerate(zip(batches,index,Ptemplates,strict=True)):
        bid,sids = batch['batch_id'],batch['scope_ids']
        assert bid == e['batch_id'] == template['scope_id'] and sids == e['scope_ids']
        doc = load(PKG / 'delivery' / e['producer_path'])
        mapping = load(PKG / 'delivery' / e['mapping_path'])
        assert sha((PKG/'delivery'/e['producer_path']).read_bytes()) == e['producer_sha256'] == template['output_sha256']
        assert sha((PKG/'delivery'/e['mapping_path']).read_bytes()) == e['mapping_sha256'] == doc['inheritance']['mapping_sha256']
        assert doc['subject_sha256'] == e['candidate_subject_sha256'] == p.chinese_alignment_batch_subject_sha256(sids,rows)
        assert template['receipt_id'] == mapping['producer_receipt_id_reserved'] == f'RCP-20261003-{4000+i}'
        assert template['task_id'] == '' and template['role']=='producer' and template['status']=='completed'
        assert template['receipt_id'] not in receiptsbyid
        chain = mapping['original_chain_receipts_P_C_A']
        assert len(chain) == 3 and len({r['task_id'] for r in chain}) == 3
        assert [r['role'] for r in chain] == ['producer','counter-reviewer','adjudicator']
        assert [r['status'] for r in chain] == ['completed','completed','accepted']
        for r in chain:
            assert r == receiptsbyid[r['receipt_id']]
        for a,b in zip(chain,chain[1:]):
            assert b['input_sha256'] == a['output_sha256'] and b['review_of_receipt_id'] == a['receipt_id']
        for r in mapping['original_output_locks_P_C_A']:
            checklock(ROOT,r)
        for field in ['frozen_29_mapping_lock','frozen_29_producer_lock']:
            checklock(ROOT,mapping[field])
        assert mapping['original_manifest'] == {'availability':'missing-body-in-locked-producer', 'sha256':chain[0]['input_sha256'], 'not_reconstructed_from_today':True}
        assert 'input_manifest' not in load(ROOT / chain[0]['output_path'])
        for label,name in [('formal','actual-formal-prestate'),('29','candidate-29'),('final','final-30')]:
            info=mapping['manifests'][name]
            man=load(PKG/'delivery'/info['path'])
            assert p.canonical_payload_sha256(man)==info['canonical_sha256']
            root = {'formal':ROOT,'29':PRIOR/'package/isolated','final':ISO}[label]
            ss,ev=cached[label]
            with mock.patch.object(p,'ROOT',root),mock.patch.object(p,'chinese_alignment_scopes',return_value=ss),mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=ev):
                recomputed = p.chinese_alignment_batch_input_manifest(corpora[label],batch)
            assert recomputed == man, (bid,label)
            manifest_sets[label][bid]=info['canonical_sha256']
        assert doc['input_manifest_sha256']==template['input_sha256']==mapping['manifests']['final-30']['canonical_sha256']
        assert [r['scope_id'] for r in doc['scope_records']]==sids
        for r in doc['scope_records']:
            row=rows[r['scope_id']]
            assert r['scope_subject_sha256']==p.governed_subject_sha256(row,exclude_status=False)
            for field in ['source_critical_sha256','review_status','notes']:
                assert r[field]==row[field]
            assert r['issue_ids']==list(filter(None,row['issue_ids'].split(';')))
        diffs=lambda before: [{'scope_id':s,'fields':{k:{'before':before[s][k],'after':rows[s][k]} for k in rows[s] if before[s][k]!=rows[s][k]}} for s in sids if before[s]!=rows[s]]
        assert mapping['formal_to_final_scope_payload_changes']==diffs(formalrows)
        assert mapping['candidate29_to_final_scope_payload_changes']==diffs(rows29)
        changed=[s for s in sids if rows[s]!=formalrows[s]]
        changed_scopes.extend(changed)
        seen.extend(sids)
        batch_audit.append({'batch_id':bid,'scope_ids':sids,'producer_sha256':e['producer_sha256'],'mapping_sha256':e['mapping_sha256'],
            'current_manifest_sha256':doc['input_manifest_sha256'],'subject_sha256':doc['subject_sha256'],
            'changed_governed_scopes':changed,'original_chain_receipt_ids':[r['receipt_id'] for r in chain],
            'old_responsibility_inherited':True,'new_full_book_reading':False,'checked':'all scope fields; exact original identity/outputs; all three current recomputed manifests'})
    assert len(index)==182 and len(seen)==len(set(seen))==2093
    assert seen==[s['scope_id'] for s in scopes]
    assert len(changed_scopes)==27 and sum(bool(r['changed_governed_scopes']) for r in batch_audit)==13
    new_unresolved = sorted(s for s in rows if rows[s]['review_status']=='unresolvable' and formalrows[s]['review_status']!='unresolvable')
    assert new_unresolved==['SU-000949','SU-000951','SU-001006','SU-001008','SU-001024','SU-001056','SU-001086']
    old_unresolved = [s for s in formalrows if formalrows[s]['review_status']=='unresolvable']
    assert len(old_unresolved)==50 and all(rows[s]==formalrows[s] for s in old_unresolved)
    issuesbyid={r['issue_id']:r for r in issues}
    routes={(r['issue_id'],r['scope_id'],r['relation']) for r in links}
    for s in new_unresolved:
        for iid in rows[s]['issue_ids'].split(';'):
            assert issuesbyid[iid]['status']=='accepted' and (iid,s,'unresolved-source-condition') in routes
            assert (iid,s,'repair-applied') not in routes
    authority=load(PKG/'delivery/data/alignment/carryover/r1-source-merge-30-20261003/authority-inheritance.json')
    for group in authority['frozen_29_authority_inheritance']['authorities']:
        for r in group['artifacts']:
            checklock(ROOT,r)
        assert len(set(group['original_task_ids_P_C_A']))==3
        pointer=group['accepted_component_pointer']
        d=load(ROOT / next(r['path'] for r in group['artifacts'] if r['path'].endswith('producer.json')))
        if pointer=='/{proposals,evidence}': component={k:d[k] for k in ['proposals','evidence']}
        elif pointer=='/decisions': component=load(ROOT/'data/nomenclature/discovery/r1-20261003-six-source-questions.adjudication-diff.json')['decisions']
        else: component=d[pointer[1:]]
        assert p.canonical_payload_sha256(component)==group['accepted_component_sha256']
    for r in authority['two_questions']['artifacts']:
        checklock(ROOT,r)
    two=load(ROOT/'data/nomenclature/discovery/r1-20261003-two-source-questions.proposal.json')
    assert p.canonical_payload_sha256(two['payload'])==two['subject_sha256']
    expected_new=copy.deepcopy(two['payload']['patch_document']['patches'][0]);expected_new['status']='approved'
    assert patch['patches'][-1]==expected_new
    assert paras['final']['SU-001024-P0017']==paras['formal']['SU-001024-P0017'] and paras['final']['SU-001024-P0017'].patch_ids==[]
    for pid in ['SU-001029-P0004','SU-001029-P0025','SU-000988-P0013','SU-000988-P0016','SU-000988-P0037','SU-000974-P0036','SU-001056-P0031']:
        assert paras['final'][pid]==paras['formal'][pid]
    assert '那了' in paras['final']['SU-001029-P0025'].zh_critical and '不是同一物' in paras['final']['SU-001029-P0004'].zh_critical
    assert '两道是窥涅初期' in paras['final']['SU-000949-P0031'].zh_critical
    assert next(u for u in corpus.units if u.source_unit_id=='SU-001006').heading_critical == next(u for u in corpora['formal'].units if u.source_unit_id=='SU-001006').heading_critical
    registry=(PKG/'prestate/registry.tsv').read_bytes()
    assert registry==(ROOT/'data/governance/task-receipts.tsv').read_bytes()
    assert sha(registry)=='6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB' and len(registry)==839933 and len(oldreceipts)==1737
    _, candidate=table(PKG/'registry-with-P.unbound.tsv')
    lifecycle={r['receipt_id']:r for r in load(PKG/'lifecycle-proposal.json')}
    assert len(lifecycle)==546
    for a,b in zip(oldreceipts,candidate[:1737],strict=True):
        if a['receipt_id'] in lifecycle:
            assert {k:v for k,v in a.items() if k not in ['status','notes']}=={k:v for k,v in b.items() if k not in ['status','notes']}
            assert b['status']=='stale' and b['notes']==lifecycle[a['receipt_id']]['after_notes']
        else: assert a==b
    assert sum(r['stage']=='M1' and r['status']=='stale' for r in oldreceipts)==42
    assert candidate[1737:]==Ptemplates
    transition=load(PKG/'registry-transition-P-only.json')
    raw=(PKG/'registry-with-P.unbound.tsv').read_bytes().splitlines(keepends=True)
    changes_raw={r['line_index']:r for r in transition['lifecycle_changes']}
    assert sha(b''.join(raw))==transition['after_sha256']
    assert raw[1738:]==[s.encode('utf-8') for s in transition['appended_raw_lines']]
    restored=b''.join(changes_raw[i]['before_raw_line'].encode('utf-8') if i in changes_raw else v for i,v in enumerate(raw[:1738]))
    assert restored==registry
    volume_path='data/editorial/translation-volume-plan.tsv'
    h,oldvol=table(ROOT/volume_path);_,finalvol=table(ISO/volume_path)
    voldiffs=[]
    for a,b in zip(oldvol,finalvol,strict=True):
        if a!=b:
            assert a['volume_id']=='V12' and a['zh_characters_reference']=='635602' and b['zh_characters_reference']=='635601'
            assert {k:v for k,v in a.items() if k!='zh_characters_reference'}=={k:v for k,v in b.items() if k!='zh_characters_reference'}
            voldiffs.append({'before':a,'after':b})
    assert len(voldiffs)==1
    oldcontract=p.translation_volume_plan_contract_sha256(ROOT/volume_path)
    finalcontract=p.translation_volume_plan_contract_sha256(ISO/volume_path)
    assert oldcontract==finalcontract
    merges=load(PKG/'merge-file-set.json')['ready_bytes']
    for r in merges:
        q=PKG/r['source']; assert sha(q.read_bytes())==r['after']['sha256'] and len(q.read_bytes())==r['after']['length']
    assert volume_path not in {r['path'] for r in merges}
    put(OUT/'volume-plan-addition.json',{'kind':'mechanical-merge-file-set-addition','path':volume_path,
        'before':{'bytes':(ROOT/volume_path).stat().st_size,'sha256':sha((ROOT/volume_path).read_bytes())},
        'after':{'bytes':(ISO/volume_path).stat().st_size,'sha256':sha((ISO/volume_path).read_bytes())},
        'producer_source':'package/isolated/'+volume_path,'deltas':voldiffs,'M0_contract_unchanged':True})
    guard=(ISO/'scripts/novel_pipeline.py').read_text(encoding='utf-8')
    live=(ROOT/'scripts/novel_pipeline.py').read_text(encoding='utf-8')
    put(OUT/'pipeline-version-observation.json',{'specified_sha256':EXPECTED_CODE,'main_observed_sha256':sha((ROOT/'scripts/novel_pipeline.py').read_bytes()),
        'frozen_has_producer_current_comparison': 'if producer_input != input_manifest_sha256:' in guard,
        'frozen_has_receipt_current_comparison': 'if producer_receipt.get("input_sha256") != input_manifest_sha256:' in guard,
        'main_has_producer_current_comparison': 'if producer_input != input_manifest_sha256:' in live,
        'main_has_receipt_current_comparison': 'if producer_receipt.get("input_sha256") != input_manifest_sha256:' in live,
        'diff':list(difflib.unified_diff(guard.splitlines(),live.splitlines(),fromfile='frozen-E595',tofile='observed-main',n=3))})
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TEMP=str(OUT),TMP=str(OUT),
             PYTHONPATH=os.pathsep.join([str(ISO),str(ISO/'scripts'),str(ISO/'tests')]))
    tests=subprocess.run([sys.executable,'-B','-m','unittest','test_m1_current_manifest_guard'],cwd=ISO/'tests',env=env,capture_output=True)
    (OUT/'guard-tests.stdout.txt').write_bytes(tests.stdout)
    (OUT/'guard-tests.stderr.txt').write_bytes(tests.stderr)
    assert tests.returncode==0, tests.stderr.decode(errors='replace')
    # Source guard cases use the existing standard patch validator, in memory.
    negatives=[]; loader=p.load_json
    for label,field,value in [('baseline','baseline_sha256','F'*64),('wrong-line','source_line',64747),('wrong-expected','expected','在握住这铁键的刹那'),('wrong-count','expected_occurrences',2),('unknown-issue','issue_id','ISSUE-NONEXISTENT-COUNTER')]:
        d=copy.deepcopy(patch)
        if field=='baseline_sha256':d[field]=value
        else:d['patches'][-1][field]=value
        with mock.patch.object(p,'load_json',side_effect=lambda path,d=d: d if path==ISO/'data/editorial/patches.json' else loader(path)):
            try: p.apply_patches(lines,config)
            except p.PipelineError as exc: negatives.append({'case':label,'error':str(exc)})
            else: raise AssertionError('negative accepted '+label)
    for path,expected in protected.items():
        q=Path(path)
        assert {'length':q.stat().st_size,'sha256':sha(q.read_bytes())}==expected, 'external changed during audit '+path
    put(OUT/'batch-audit.json',batch_audit)
    put(OUT/'checks.json',{'checked_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'producer_identities':identities,'frozen_file_counts':freeze_counts,'external_input_drift':formal_drift,
        'critical_sha256':hashes,'source_changes_vs_formal':changes['formal'],'source_changes_vs29':changes['29'],
        'unchanged_paragraphs':120667,'old_patch_records_preserved':370,'all29_records_preserved':399,
        'application_log_counts':{k:len(v) for k,v in logsets.items()},'scope_count':len(seen),'batch_count':len(batches),
        'changed_governed_scopes':changed_scopes,'source_hash_changed_scopes':sum(rows[s]['source_critical_sha256']!=formalrows[s]['source_critical_sha256'] for s in rows),
        'status_recommendation_counts':dict(Counter(r['review_status'] for r in rows.values())),
        'new_issues':21,'new_unresolvable_scopes':new_unresolved,'original50_unresolvable_unchanged':True,
        'historical_manifest_bodies_absent_in182_locked_oldP':True,'registry_original_rows':1737,'lifecycle_changes_only_status_notes':546,
        'historical_M1_stale_not_revived':42,'registry_reverse_exact':True,'six_notes_only_historical_tense':6,
        'guard_tests_returncode':tests.returncode,'guard_tests_count':6,'new_patch_negative_cases':negatives,
        'M0_and_M1_74_tests_inherited_from_host_for_E595':True,'no_assembler_invoked':True,
        'M1_formal_acceptance':False,'no_M2_promotion':True,'read_boundary':'frozen implementation and responsibility inheritance; no new full-book discovery or historical reread claim'})
    print('independent audit complete: 182 batches / 2093 scopes; 30 changes; 6 guard tests and 5 patch negatives passed',flush=True)

if __name__=='__main__':
    main()
