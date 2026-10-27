"""Scoped A format/provenance checks. Does not install, mint receipts or judge meaning."""
from read_view import *
from review_tools import sha, PP
import ast, datetime, collections

JOB=Path(__file__).resolve().parent
if (JOB/'output-locks.json').exists():
    raise SystemExit('Frozen A: use read-only output-lock validation instead')
errors=[];checks={};locks={}
def check(ok, label, *context):
    if not ok:errors.append([label,*context])
def record(path,expected=None,purpose='scoped read or provenance verification'):
    p=resolve(path,expected);h=sha(p)
    check(not expected or h==expected,'input hash',str(path),h,expected)
    key=str(p.relative_to(ROOT)).replace('\\','/')
    locks[key]={'path':key,'sha256':h,'bytes':p.stat().st_size,'purpose':purpose}
    return p
def write(name,x):
    (JOB/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

ci=json.loads((CBASE/'input-locks.json').read_text('utf-8-sig'))
for r in ci['files']:record(r['path'],r['sha256'],'Exact chain/provenance input; actual read extent is in reading-scope.md')
co=record(str((CBASE/'output-locks.json').relative_to(ROOT)), '785870F7FA565597666B2F4BA85B5F034813EF95A807B6B9B744FE1316C62A6A','Complete C bundle lock')
cl=json.loads(co.read_text('utf-8-sig'))
for r in cl['files']:
    q=CBASE/r['path'];record(str(q.relative_to(ROOT)),r['sha256'],'C locked deliverable or read-only reproduction source; scope in reading-scope.md')
    check(q.stat().st_size==r['bytes'],'C output size',r['path'])
check(len(cl['files'])==20,'C output count')
base='build/native-construction/m3-p-names-titles-20261013/final-standard-0080-v8-20261013/'
for name,h in [('input-locks.json','6508992E1D063116266795F6811FD06CBDA76E3D5076065089F10D6EA4D0E4CE'),('output-locks.json','E6369DE3D98188B0930528425B01CB873B1B80F3E72A4F54CD3F19164F5E47C7')]:
    q=record(base+name,h,'Exact original-P signature bundle')
    for r in json.loads(q.read_text('utf-8-sig'))['files']:record(r['path'],r['sha256'],'Original-P exact confirmation/provenance binding')
record('data/cli-construction/m3-final-remaining-adjudicators-common-20261013.txt',purpose='Full common adjudicator instructions')
record('build/zh-critical.txt','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','Hash only; paragraph table supplies the 108 local paragraphs read')
paragraph_file=record('build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','108 explicit local source paragraphs read')

pipeline=ROOT/'scripts/novel_pipeline.py'
tree=ast.parse(pipeline.read_text('utf-8-sig'));constants={}
for node in tree.body:
    if isinstance(node,ast.Assign):
        for t in node.targets:
            if isinstance(t,ast.Name) and t.id in ['M3_N2N4_ADJUDICATION_REQUIRED_KEYS','M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS']:
                constants[t.id]=ast.literal_eval(node.value)
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['canonical_payload_sha256','sha256_text','sha256_bytes']]
ns={'json':json,'hashlib':hashlib,'Any':object};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pipeline),'exec'),ns)
canonical=ns['canonical_payload_sha256']
A=json.loads((JOB/'adjudication.json').read_text('utf-8'))
identity=json.loads((JOB/'identity.json').read_text('utf-8'))
event=json.loads((JOB/'stdout.jsonl').read_text('utf-8').splitlines()[0])
check(event['type']=='thread.started' and event['thread_id']==A['adjudicator_task_id']==identity['task_id'],'own identity')
check(len({event['thread_id'],P['producer_task_id'],C['counter_reviewer_task_id']})==3,'three distinct identities')
check(A['context_policy']=='full-context','context policy')
expected={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':P['batch_id'],
 'producer_receipt_id':'RCP-20261013-6007','review_receipt_id':'RCP-20261013-6008','review_output_sha256':sha(CBASE/'counter-review.json'),
 'producer_output_sha256':sha(ROOT/PP),'subject_sha256':P['subject_sha256'],'input_manifest_sha256':P['input_manifest_sha256'],'disposition':'rework-required'}
check(constants['M3_N2N4_ADJUDICATION_REQUIRED_KEYS']<=set(A),'required root keys')
for k,v in expected.items():check(A.get(k)==v,'root binding',k)
PI={x['item_id']:x for x in P['item_records']};AI={x['item_id']:x for x in A['item_adjudications']};CI={x['item_id']:x for x in C['item_reviews']}
check(len(AI)==len(A['item_adjudications'])==280 and set(AI)==set(PI)==set(CI),'all 280 unique')
repair_ids={'NOM-000951','NOM-001847','NOM-002266','NOM-003061','NOM-003272'}
for n,a in AI.items():
    p=PI[n];x=p['exact_current_projection'];s=x['selection']
    check(constants['M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS']<=set(a),'item required keys',n)
    check(a['item_subject_sha256']==p['item_subject_sha256']==CI[n]['item_subject_sha256'],'item subject',n)
    check(a['selected_rendering_id']==p['selected_rendering_id']==s['rendering_id'],'selected REND',n)
    check(a['canonical_owner_id']==x['item']['canonical_owner_id']==s['standard_owner_id']==p['n4_system_review']['canonical_owner_id'],'owner',n)
    check(a['selected_english']==s['english_main']==p['n4_system_review']['canonical_rendering'],'main',n)
    check(p['n3_rendering_design']['selected_rendering_id']==a['selected_rendering_id'],'N3 selected',n)
    check(set(p['n3_rendering_design']['candidate_ids'])=={r['rendering_id'] for r in x['rendering_candidates']},'N3 candidate set',n)
    check(a['disposition']==('rework-required' if n in repair_ids else 'accepted'),'authored A disposition',n)
    check(len(a['reason'])>30 and a['counter_review_reason_as_locked']==CI[n]['reason'],'substantive/attributed reason',n)
subject=canonical([{'item_id':n,'item_subject_sha256':PI[n]['item_subject_sha256']} for n in sorted(PI)])
check(subject==P['subject_sha256'],'declared batch subject')
manifest=asset('input-manifest.json');manifest_hash=canonical(manifest)
check(manifest_hash==P['input_manifest_sha256'],'manifest canonical')
for r in manifest['item_inputs']:check(PI[r['item_id']]['m2_item_subject_sha256']==r['m2_item_subject_sha256'],'M2 binding',r['item_id'])
for n in asset('N2-pinyin-source-dispositions.jsonl'):
    x=PI[n['item_id']]['exact_current_projection']
    check(n['source_language']=='zh' and n['N2_disposition']=='proper-name-pinyin-route','N2 boundary',n['item_id'])
    s=next(x for x in x['linked_sources'] if x['source_id']==n['source_id'])
    e=next(x for x in x['english_precedents'] if x['precedent_id']==n['precedent_id'])
    check(s['language']=='zh' and e['source_id']==s['source_id'] and e['english_form']==n['english_form'],'N2 row binding',n['item_id'])

F=json.loads((JOB/'findings-disposition.json').read_text('utf-8'))['findings']
for f in F:
    check(f['item_id'] in repair_ids,'finding item')
    for field in f['exact_current_P_fields_as_C_located_and_A_verified']:
        node=P
        for part in field['pointer'].split('/')[1:]:node=node[int(part)] if isinstance(node,list) else node[part]
        check(node==field['value'],'finding exact P pointer',f['item_id'],field['pointer'])
g=F[0]['nine_historical_use_rows_as_locked']
gf=record(g[0]['path'],g[0]['sha256'],'Exactly nine targeted historical rows; remainder inherited')
gl=gf.read_text('utf-8-sig').splitlines()
paragraphs={r['paragraph_id']:r for r in map(json.loads,paragraph_file.read_text('utf-8-sig').splitlines())}
for row in g:
    raw=json.loads(gl[row['line_1_based']-1]);r=row['record']
    check(raw==r,'nine original rows',row['line_1_based'])
    check(r['disposition']=='different-person-form' and r['local_referent_item_id'] is None and r['local_english_adaptation'] is None,'old nine negative unchanged',row['line_1_based'])
    lo,hi=r['span_0_based'];source=paragraphs[r['anchor']]['zh_critical']
    check(source[lo:hi]==r['surface']=='许芸','nine current source spans',r['anchor'])
check(F[0]['new_english_surface_selected_by_A'] is False,'A not selecting nine surfaces')

uses=asset('actual-use-current.jsonl')
eff={p['delta_id']:p for x in uses if 'effective_use_after' in (p:=x['current_projection']['payload'])}
cov=[p for x in uses if 'selected_delta_id' in (p:=x['current_projection']['payload'])]
counts=collections.Counter()
for c in cov:
    e=eff[c['selected_delta_id']]['effective_use_after']
    keys=['delta_id','item_ids','anchor','span_0_based','surface','route']
    if all(c[k]==e[k] for k in keys):counts['exact_relevant_fields']+=1
    else:
        counts['nonidentical_mappings']+=1
        if c['delta_id']!=e['delta_id']:counts['nested_distinct_delta']+=1
    check(c['anchor']==e['anchor'],'coverage anchor',c['delta_id'])
    check(set(c['item_ids'])<=set(e['item_ids']),'coverage owner inclusion',c['delta_id'])
    check(e['span_0_based'][0]<=c['span_0_based'][0]<c['span_0_based'][1]<=e['span_0_based'][1],'coverage span inclusion',c['delta_id'])
    check(c['route']==e['route'],'coverage route',c['delta_id'])
check(len(eff)==487 and len(cov)==553 and len(uses)==1552,'aggregate composition counts')
check(counts['exact_relevant_fields']==485 and counts['nonidentical_mappings']==68 and counts['nested_distinct_delta']==66,'coverage category counts',dict(counts))
tsv=list(csv.DictReader((JOB/'item-adjudications.tsv').open(encoding='utf-8'),delimiter='\t'))
check(len(tsv)==280,'item tsv count')
for row in tsv:
    a=AI[row['item_id']]
    for k in row:check(row[k]==a[k],'item tsv byte value',row['item_id'],k)
ut=list(csv.DictReader((JOB/'use-adjudications.tsv').open(encoding='utf-8'),delimiter='\t'))
check(len(ut)==487 and {r['delta_id'] for r in ut}==set(eff),'use tsv coverage')
for row in ut:
    p=eff[row['delta_id']];e=p['effective_use_after']
    for k in ['anchor','surface','english','role','route','note']:check(row[k]==e[k],'use tsv value',row['delta_id'],k)
    check(row['inherited_A_task_id']==p['A_task_id'] and row['inherited_A_sha256']==p['A_adjudication_sha256'],'inherited A identity',row['delta_id'])
ledger=json.loads((JOB/'reading-ledger.json').read_text('utf-8'))
check(len(set(ledger['current_source_paragraphs']['anchors']))==108,'108 distinct read anchors')
check(all(a in paragraphs for a in ledger['current_source_paragraphs']['anchors']),'read source anchors exist')
binding=json.loads((JOB/'binding-qa-A.json').read_text('utf-8'))
errors+=binding['errors']
checks.update({'required_root_keys':sorted(constants['M3_N2N4_ADJUDICATION_REQUIRED_KEYS']),
 'required_item_keys':sorted(constants['M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS']),
 'all_items':280,'dispositions':dict(collections.Counter(x['disposition'] for x in AI.values())),
 'declared_P_batch_subject_recomputed':subject,'manifest_canonical_sha256':manifest_hash,
 'M2_item_subject_bindings':280,'N2_zh_orthographic_bindings':273,
 'C_bundle_outputs_verified':len(cl['files']),'C_declared_input_files_verified':len(ci['files']),
 'coverage':dict(counts),'nine_original_rows_and_current_zh_spans':9,
 'current_source_paragraphs_read_and_anchored':108,'binding_checker':binding['checks'],
 'pipeline_sha256':sha(pipeline),'locked_input_files':len(locks)})
write('input-locks.json',{'task_id':event['thread_id'],'batch_id':P['batch_id'],'files':list(locks.values()),
 'note':'Hash locks of actual-chain inputs; scope is separately declared. Mutable host stdout/request are observed by event/config, not frozen as files.'})
qa={'status':'passed' if not errors else 'failed','scope':'Scoped standard-A schema/provenance/identity/subject/correspondence check for a rework-required attempt; not final installed-root acceptance or M2 guard.',
 'checks':checks,'errors':errors,'literary_findings_requiring_rework':5,
 'reused_mechanical_checker':'binding-qa-A.json was rerun by A from locked C check_bindings.py, with writes redirected only to own job. No independent algorithm claim and no literary decision by that code.',
 'not_performed':'No per-item subject recomputation from a future installed root; bound to exact verified P item subjects. No formal receipt, registry, installation, M2 guard, technical-channel or 18-package acceptance.',
 'checked_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()}
write('qa.json',qa)
print(json.dumps(qa,ensure_ascii=False))
if errors:raise SystemExit(1)
