"""Format the A's authored judgments and check exact delivery linkage.

Only this job is writable. This does not install data or bypass the formal
novel_pipeline validator: its checks are explicitly local and mechanical.
"""
import ast, collections, csv, datetime, hashlib, io, json, pathlib, sys
import readnav as n

JOB, ROOT, P, C = n.JOB, n.ROOT, n.P, n.C
AID = '01a13477-c492-7d42-9343-24d50b9a2281'
PID = '/root/m3_p_culture_techniques'
CID = '01a13436-53e3-7c91-8b43-62db077869f2'
P_HASH = '51EEEA60290C2F1CEB057847EC2943C5759D31854241E7F35488A46B9823182C'
C_HASH = 'D1851E3E93860351D0BE44AB0A232B2994A07CED9EE48D59217D8945E2C4FB2C'
C_LOCK = '02C5D64FBE2FCA4BD84608AA357B7A698D48C4E68CC0DD27C2A2345ACEB83DA0'
SUBJECT = '1DDC8ECD7DF2AF5E971D806DDA6FAFC3AC422DD35104DE6AFF319744B90DD221'
MANIFEST = '9C442980E2E612AB552DE628E1E3FE19979DB17D11825178C871378743B7C6F9'
COMMON = 'data/cli-construction/m3-final-remaining-adjudicators-common-20261013.txt'
REWORK = {'NOM-001361', 'NOM-001667'}

def j(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(name, obj):
    assert not (JOB/'output-locks.json').exists(), 'frozen; no rewrites'
    (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def canon(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()
def read_rows(name):
    return list(csv.DictReader(io.StringIO((JOB/name).read_text(encoding='utf-8')),delimiter='\t'))
def pointer(obj, ptr):
    for k in ptr.strip('/').split('/'):
        k=k.replace('~1','/').replace('~0','~')
        obj=obj[int(k)] if isinstance(obj,list) else obj[k]
    return obj
def identity():
    with (JOB/'stdout.jsonl').open('rb') as f:
        for raw in f:
            e=json.loads(raw)
            if e.get('type')=='thread.started': break
        else: raise AssertionError('missing own thread.started')
    assert e['thread_id']==AID
    req=j(JOB/'request.json')
    assert req['requested_model']=='gpt-6-astra' and req['requested_effort']=='xhigh'
    args=req['args']; assert args[args.index('--model')+1]=='gpt-6-astra'
    assert 'model_reasoning_effort="xhigh"' in args
    return {'task_id':AID,'role':'adjudicator','context_policy':'full-context',
            'identity_source':'host stdout.jsonl thread.started only','event':e,
            'event_sha256_utf8_no_eol':hashlib.sha256(raw.rstrip(b'\r\n')).hexdigest().upper(),
            'producer_task_id':PID,'counter_task_id':CID,'reserved_receipt_id':'RCP-20261013-6048',
            'not_a_formal_receipt':True,'requested_model':req['requested_model'],
            'requested_effort':req['requested_effort'],'observed_launch_args':args,
            'model_evidence_limit':'Requested and launched CLI model/effort verified; no separate backend attestation or owner/environment identity used.'}

def build():
    assert not (JOB/'output-locks.json').exists()
    authored=read_rows('authored-decisions.tsv')
    assert len(authored)==77
    for name in ['decisions-077-234.tsv','decisions-235-444.tsv']:
        for r in read_rows(name):
            i=int(r.pop('index0')); assert i==len(authored)
            r['item_id']=P['item_records'][i]['item_id'];authored.append(r)
    assert len(authored)==445
    items=[]
    for i,(r,p,c) in enumerate(zip(authored,P['item_records'],C['item_reviews'])):
        assert r['item_id']==p['item_id']==c['item_id']
        items.append({'item_id':r['item_id'],'item_subject_sha256':p['item_subject_sha256'],
          'selected_rendering_id':p['selected_rendering_id'],'disposition':r['disposition'],
          'adjudicator_reason':r['adjudicator_reason'],
          'selected_english_main':p['exact_current_projection']['selection']['english_main'],
          'producer_item_pointer':f'/item_records/{i}', 'counter_item_pointer':f'/item_reviews/{i}',
          'counter_recommendation':c['recommendation'],
          'counter_opinion_disposition':'adopted-after-independent-literary-adjudication',
          'finding_ids':[f['finding_id'] for f in j(JOB/'findings.json')['findings'] if f['item_id']==r['item_id']],
          'actual_use_source_key_sha256s':p['actual_uses']['source_key_sha256s'],
          'effective_inherited_literary_chain':p['effective_inherited_literary_chain'],
          'limits_reference':'adjudication.md; exact current P and effective source-bounded P/C/A attachments; F01/F02 override current erroneous claims only',
          'future_bytes_preapproved':False})
    root={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3',
      'batch_id':P['batch_id'],'producer_receipt_id':'RCP-20261013-6046','review_receipt_id':'RCP-20261013-6047',
      'reserved_adjudication_receipt_id':'RCP-20261013-6048','producer_output_sha256':P_HASH,
      'review_output_sha256':C_HASH,'subject_sha256':SUBJECT,'input_manifest_sha256':MANIFEST,
      'producer_task_id':PID,'reviewer_task_id':CID,'adjudicator_task_id':AID,'context_policy':'full-context',
      'date':'2026-10-13','disposition':'rework-required','item_adjudications':items,
      'counts':dict(collections.Counter(r['disposition'] for r in items)),
      'attempt_status':'closed-rework-required-for-exact-51EEEA-P-and-D1851E-C',
      'future_bytes_preapproved':False,'formal_registry_written':False,'M3_project_accepted':False,
      'findings':j(JOB/'findings.json')['findings'],'readable_adjudication':'adjudication.md',
      'reading_scope':'reading-scope.md','identity':'identity.json','input_locks':'input-locks.json','qa':'qa-report.json',
      'acceptance_limit':'443 item dispositions are confined to this exact subject and effective bounded uses. The package attempt is rejected for rework; no installation, automatic receipt, later-byte signature or project acceptance.'}
    dump('adjudication.json',root);dump('identity.json',identity())
    fields=['item_id','item_subject_sha256','selected_rendering_id','selected_english_main','disposition','adjudicator_reason','producer_item_pointer','counter_item_pointer','counter_recommendation']
    with (JOB/'item-adjudications.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(items)
    locks=[]
    for r in n.LOCKS:
        locks.append({'path':r['path'],'readable_path':r['readable_path'],'sha256':r['sha256'],'kind':'locked-C-input; literary read domain in reading-scope.md'})
    cl=j(ROOT/n.CP/'output-locks.json')
    for r in cl['files']:
        locks.append({'path':n.CP+r['path'],'readable_path':n.CP+r['path'],'sha256':r['sha256'],'kind':'exact-C-archive-output'})
    for p in [n.CP+'output-locks.json',COMMON]:
        locks.append({'path':p,'readable_path':p,'sha256':n.sha(ROOT/p),'kind':'scope-or-output-lock'})
    dump('input-locks.json',{'adjudicator_task_id':AID,'C_input_entries':len(n.LOCKS),'C_output_entries':len(cl['files']),'files':locks,
         'reading_claim':'Hashes do not establish literary reading; see reading-scope.md and original display log.'})

def verify():
    errors=[]; checks={}
    def ck(label,ok):
        checks[label]=bool(ok)
        if not ok:errors.append(label)
    a=j(JOB/'adjudication.json');items=a['item_adjudications']
    ident=identity(); ck('identity_equals_own_host_event',j(JOB/'identity.json')==ident)
    ck('three_distinct_real_tasks',len({PID,CID,AID})==3 and P['producer_task_id']==PID and C['reviewer_task_id']==CID)
    ck('exact_P_hash',n.sha(ROOT/n.PP)==P_HASH)
    ck('exact_C_hash',n.sha(ROOT/n.CP/'counter-review.json')==C_HASH)
    ck('exact_C_output_lock',n.sha(ROOT/n.CP/'output-locks.json')==C_LOCK)
    ck('exact_subject_binding',a['subject_sha256']==P['subject_sha256']==C['subject_sha256']==SUBJECT)
    ck('batch_subject_recomputed_from_P_item_hashes',canon([{'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256']} for r in sorted(P['item_records'],key=lambda r:r['item_id'])])==SUBJECT)
    ck('manifest_canonical_recomputed',canon(n.js(n.path(7)))==MANIFEST==P['input_manifest_sha256']==C['input_manifest_sha256'])
    ck('445_unique_items',len(items)==445 and len({r['item_id'] for r in items})==445)
    ck('445_exact_P_C_item_subject_pairs',[(r['item_id'],r['item_subject_sha256']) for r in items]==[(r['item_id'],r['item_subject_sha256']) for r in P['item_records']]==[(r['item_id'],r['item_subject_sha256']) for r in C['item_reviews']])
    ck('445_exact_selected_REND',[(r['item_id'],r['selected_rendering_id']) for r in items]==[(r['item_id'],r['selected_rendering_id']) for r in P['item_records']])
    ck('substantive_authored_reasons_all_present',all(len(r['adjudicator_reason'])>=20 for r in items))
    ck('exact_rework_members',{r['item_id'] for r in items if r['disposition']=='rework-required'}==REWORK)
    ck('443_accepted_2_rework',dict(collections.Counter(r['disposition'] for r in items))=={'accepted':443,'rework-required':2})
    ck('package_rework_closed_not_conditional',a['disposition']=='rework-required' and not a['future_bytes_preapproved'] and not a['M3_project_accepted'])
    required={}
    for st in ast.parse(n.read('scripts/novel_pipeline.py')).body:
        if isinstance(st,ast.Assign):
            for t in st.targets:
                if isinstance(t,ast.Name) and t.id in ('M3_N2N4_ADJUDICATION_REQUIRED_KEYS','M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS'):
                    required[t.id]=ast.literal_eval(st.value)
    ck('current_pipeline_A_root_required_keys',required['M3_N2N4_ADJUDICATION_REQUIRED_KEYS']<=a.keys())
    ck('current_pipeline_A_item_required_keys',all(required['M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS']<=r.keys() for r in items))
    ck('A_root_contract',a['schema_version']==1 and a['dossier_type']=='m3-n2-n4-naming-adjudication' and a['stage']=='M3' and a['batch_id']==P['batch_id'] and a['producer_receipt_id']=='RCP-20261013-6046' and a['review_receipt_id']=='RCP-20261013-6047' and a['review_output_sha256']==C_HASH)
    fields=['item_id','item_subject_sha256','selected_rendering_id','selected_english_main','disposition','adjudicator_reason','producer_item_pointer','counter_item_pointer','counter_recommendation']
    ck('TSV_exactly_matches_JSON',read_rows('item-adjudications.tsv')==[{k:r[k] for k in fields} for r in items])
    lockrows=j(JOB/'input-locks.json')['files'];bad=[]
    for r in lockrows:
        p=ROOT/r['readable_path']
        if not p.is_file() or n.sha(p)!=r['sha256']:bad.append(r['path'])
    ck('all_input_and_C_output_bytes_match',not bad)
    findings=j(JOB/'findings.json')['findings'];ck('findings_match_A',findings==a['findings'])
    uses=[json.loads(s) for s in n.read(n.path(1)).splitlines()]
    for f in findings:
        obj=P if f['finding_id']=='F01' else uses[f['line_1based']-1]
        ck(f['finding_id']+'_exact_conflicting_field_present',pointer(obj,f['json_pointer'])==f['observed'])
    ck('905_aggregate_records',len(uses)==905)
    ck('7_N4_records',len(n.read(n.path(6)).splitlines())==7)
    ck('8_P_operations',len(n.read(n.path(5)).splitlines())==8)
    ck('4_lineage_records',len(n.read(n.path(12)).splitlines())==4)
    opchecks=[]
    for op in map(json.loads,n.read(n.path(5)).splitlines()):
        u=uses[op['standard_package_line_1_based']-1]['current_projection']
        opchecks.append(pointer(u,op['json_pointer'])==op['after'])
    ck('8_operations_match_current_fields',all(opchecks))
    srows=n.js(n.CP+'source-window-1.json');target={r['paragraph_id']:r for r in srows};found={}
    with (ROOT/n.path(212)).open(encoding='utf-8-sig') as f:
        for line in f:
            r=json.loads(line)
            if r['paragraph_id'] in target:found[r['paragraph_id']]=r
            if len(found)==len(target):break
    ck('69_source_window_paragraphs',len(target)==len(srows)==69)
    ck('69_current_critical_text_matches',len(found)==69 and all(found[k]['zh_critical']==r['zh_critical'] and found[k]['critical_sha256']==r['critical_sha256'] for k,r in target.items()))
    out_bad=[]
    if (JOB/'output-locks.json').exists():
        for r in j(JOB/'output-locks.json')['files']:
            p=JOB/r['path']
            if not p.is_file() or n.sha(p)!=r['sha256']:out_bad.append(r['path'])
        ck('frozen_output_bytes_match',not out_bad)
    report={'adjudicator_task_id':AID,'status':'pass' if not errors else 'fail','scope':'local mechanical format, exact linkage, source-window equivalence and locked bytes only',
      'checks':checks,'errors':errors,'input_lock_entries':len(lockrows),'input_hash_mismatches':bad,
      'C_output_files':len(j(ROOT/n.CP/'output-locks.json')['files']),'item_count':445,'counts':dict(collections.Counter(r['disposition'] for r in items)),
      'substantive_issues_disposition':'F01/F02 remain real rework findings; a passing delivery-format check does not accept the attempted package.',
      'pipeline_schema_constants':{k:sorted(v) for k,v in required.items()},'source_window_paragraphs':len(srows),
      'checks_not_claimed':['full validate_m3_n2n4_batch_artifacts against installed formal tables and registered receipts','individual subject regeneration from formal tables','new M2 guard or whole M2 acceptance','literary truth by deterministic code','all-18-package delivery acceptance','M3 PROJECT acceptance'],
      'output_hash_mismatches':out_bad}
    return report

def freeze():
    assert not (JOB/'output-locks.json').exists(), 'already frozen'
    q=verify();assert q['status']=='pass',q['errors']
    dump('qa-report.json',q)
    names=['adjudication.json','adjudication.md','item-adjudications.tsv','findings.json','reading-scope.md','identity.json','input-locks.json','qa-report.json',
           'authored-decisions.tsv','decisions-077-234.tsv','decisions-235-444.tsv','read-navigation-log.jsonl',
           'grouped-reasons-178.json','residual-second-level-map.json','readnav.py','extra_nav.py','build_adjudication.py']
    lock={'schema_version':1,'stage':'M3','batch_id':P['batch_id'],'role':'adjudicator','task_id':AID,
      'frozen_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
      'state':'frozen-final-adjudication-exact-attempt-closed-for-rework','disposition':'rework-required','counts':{'accepted':443,'rework-required':2},
      'input_P_sha256':P_HASH,'input_C_sha256':C_HASH,'subject_sha256':SUBJECT,'manifest_sha256':MANIFEST,
      'future_bytes_preapproved':False,'formal_registry_written':False,'M3_project_accepted':False,
      'excluded':['output-locks.json self-reference','host-maintained files','__pycache__'],
      'files':[{'path':s,'bytes':(JOB/s).stat().st_size,'sha256':n.sha(JOB/s),'role':'final-deliverable' if i<8 else 'authorship-or-reproducibility-evidence'} for i,s in enumerate(names)]}
    dump('output-locks.json',lock)
    print(json.dumps({'frozen':True,'output_lock_sha256':n.sha(JOB/'output-locks.json'),'files':len(names),'counts':lock['counts']},ensure_ascii=False))

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else '--check'
    if mode=='--build':
        build();q=verify();dump('qa-report.json',q);print(json.dumps(q,ensure_ascii=False));raise SystemExit(bool(q['errors']))
    elif mode=='--freeze':freeze()
    elif mode=='--check':
        q=verify();print(json.dumps(q,ensure_ascii=False));raise SystemExit(bool(q['errors']))
    else:raise SystemExit('unknown mode')
