from review_tools import *
import ast,csv,datetime

errors=[];checks={};locks={}
def record(path,expected=None,purpose='read or scoped evidence'):
    p=resolve(path,expected);h=sha(p)
    if expected and h!=expected:errors.append(['hash',path,h,expected])
    locks[str(p.relative_to(ROOT)).replace('\\','/')]={'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':h,'bytes':p.stat().st_size,'purpose':purpose}
    return p
initial=json.loads((JOB/'binding-input-locks-draft.json').read_text('utf-8'))
for path,v in initial.items():record(path,v['sha256'],'exact producer/attachment or scoped correspondence input; reading extent in reading-scope.md')
base='build/native-construction/m3-p-names-titles-20261013/final-standard-0080-v8-20261013/'
for filename,h in [('input-locks.json','6508992E1D063116266795F6811FD06CBDA76E3D5076065089F10D6EA4D0E4CE'),('output-locks.json','E6369DE3D98188B0930528425B01CB873B1B80F3E72A4F54CD3F19164F5E47C7')]:
    p=record(base+filename,h,'producer exact signature lock')
    for f in json.loads(p.read_text('utf-8-sig'))['files']:record(f['path'],f['sha256'],'producer lock verification; unsigned component is provenance only, not reviewed P')
literary_paths=[
 'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/producer.md',
 'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/counter-review.md',
 'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md',
 'build/cli-construction/m3-reviewed-representation-20261007-n/job-03/base-P-producer.md',
 'build/cli-construction/m3-reviewed-representation-20261007-n/job-03/source-notes.md',
 'build/cli-construction/m3-reviewed-representation-20261007-n/job-03/representation.md',
 'build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02/producer.md',
 'build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02/precise-delta.json',
 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-04/counter-review.md',
 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-04/item-review.tsv',
 'build/native-construction/m3-p-names-titles-20261013/carrier-source-confirmation-20261013/producer-confirmation.md',
 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02/producer.md',
 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02/counter-review.md',
 'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/adjudication.md',
]
for path in literary_paths:
    entries=[a for a in ARCH['files'] if a['original_path']==path]
    expected=entries[0]['sha256'] if len(entries)==1 else None
    record(path,expected,'literary reading: complete or specifically bounded as reading-scope.md states')
record('build/cli-construction/m3-han-uses-continue-20261006-g/job-02/use-map.jsonl','104A8F0E1C53E5CA2384F48DD65CD33532757E6F0B930931DE2AAE0B1F9862D3','nine Xu Yun rows read in full; remaining mapping inherited')
record('build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','96 listed source paragraphs read; not whole-book reread')
for path in ['AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md']:
    record(path,purpose='governance read')
pipeline=record('scripts/novel_pipeline.py',purpose='only current applicable M3 C constants, canonical hashing and validation clauses; no formal pipeline run')
tree=ast.parse(pipeline.read_text('utf-8-sig'))
constants={}
for node in tree.body:
    if isinstance(node,ast.Assign):
        for t in node.targets:
            if isinstance(t,ast.Name) and t.id in ['M3_N2N4_REVIEW_REQUIRED_KEYS','M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS']:
                constants[t.id]=ast.literal_eval(node.value)
canon_nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['canonical_payload_sha256','sha256_text','sha256_bytes']]
namespace={'json':json,'hashlib':hashlib,'Any':object}
exec(compile(ast.Module(body=canon_nodes,type_ignores=[]),str(pipeline),'exec'),namespace)
canonical=namespace['canonical_payload_sha256']
c=json.loads((JOB/'counter-review.json').read_text('utf-8'))
for k in constants['M3_N2N4_REVIEW_REQUIRED_KEYS']:
    if k not in c:errors.append(['required_root_key',k])
expected={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':P['batch_id'],'producer_receipt_id':'RCP-20261013-6007','producer_output_sha256':sha(ROOT/PP),'subject_sha256':P['subject_sha256']}
for k,v in expected.items():
    if c.get(k)!=v:errors.append(['root_value',k])
original={x['item_id']:x for x in P['item_records']}
actual={x['item_id']:x for x in c['item_reviews']}
if len(actual)!=280 or len(c['item_reviews'])!=280 or set(actual)!=set(original):errors.append(['item_coverage'])
for n,r in actual.items():
    for k in constants['M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS']:
        if k not in r:errors.append(['required_item_key',n,k])
    if r['item_subject_sha256']!=original[n]['item_subject_sha256']:errors.append(['item_subject',n])
    if r['recommendation'] not in ['accepted','rework-required','unresolved']:errors.append(['recommendation',n])
    if not r.get('reason') or len(r['reason'])<20:errors.append(['substantive_reason_missing',n])
declared=canonical([{'item_id':n,'item_subject_sha256':original[n]['item_subject_sha256']} for n in sorted(original)])
if declared!=P['subject_sha256']:errors.append(['declared_batch_subject',declared])
manifest=asset('input-manifest.json');mh=canonical(manifest)
if mh!=P['input_manifest_sha256']:errors.append(['manifest_canonical',mh])
manifest_items={x['item_id']:x['m2_item_subject_sha256'] for x in manifest['item_inputs']}
for n,x in original.items():
    if manifest_items.get(n)!=x['m2_item_subject_sha256']:errors.append(['manifest_item',n])
for x in asset('N2-pinyin-source-dispositions.jsonl'):
    if x['source_language']!='zh' or x['N2_disposition']!='proper-name-pinyin-route':errors.append(['n2_disposition',x['item_id']])
    current=original[x['item_id']]['exact_current_projection']
    s=next(y for y in current['linked_sources'] if y['source_id']==x['source_id'])
    if s['language']!='zh':errors.append(['source_language',x['item_id']])
    enpr=next(y for y in current['english_precedents'] if y['precedent_id']==x['precedent_id'])
    if enpr['english_form']!=x['english_form'] or enpr['source_id']!=x['source_id']:errors.append(['N2_current_binding',x['item_id']])
findings=json.loads((JOB/'findings.json').read_text('utf-8'))['findings']
for f in findings:
    for field in f['current_fields']:
        node=P
        for part in field['pointer'].split('/')[1:]:node=node[int(part)] if isinstance(node,list) else node[part]
        if node!=field['value']:errors.append(['finding_pointer',f['finding_id'],field['pointer']])
    if actual[f['item_id']]['recommendation']!='rework-required':errors.append(['finding_disposition',f['item_id']])
identity=json.loads((JOB/'stdout.jsonl').read_text('utf-8').splitlines()[0])['thread_id']
if identity!=c['counter_reviewer_task_id'] or identity==P['producer_task_id']:errors.append(['identity'])
tsv=list(csv.DictReader((JOB/'item-review.tsv').open(encoding='utf-8'),delimiter='\t'))
for row in tsv:
    r=actual[row['item_id']]
    if any(row[k]!=r[k] for k in ['item_subject_sha256','recommendation','reason']):errors.append(['tsv_consistency',row['item_id']])
binding=json.loads((JOB/'binding-qa-draft.json').read_text('utf-8'))
errors+=binding['errors']
checks.update({'required_root_keys':sorted(constants['M3_N2N4_REVIEW_REQUIRED_KEYS']),'required_item_keys':sorted(constants['M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS']),'exact_item_coverage':len(actual),'unique_substantive_reasons':len({x['reason'] for x in actual.values()}),'recommendations':dict(collections.Counter(x['recommendation'] for x in actual.values())),'declared_item_hash_aggregate_subject':declared,'canonical_input_manifest_sha256':mh,'manifest_M2_item_bindings':len(manifest_items),'N2_GB_zh_orthographic_bindings':273,'findings_with_exact_P_pointers':len(findings),'identity_from_thread_started':identity,'locked_input_files':len(locks),'pipeline_file_sha256':sha(pipeline)})
write('input-locks.json',{'task_id':identity,'batch_id':P['batch_id'],'producer_output_sha256':sha(ROOT/PP),'note':'Locks of accessed/verified inputs, not a claim to have read every locked file in full. Scope is in reading-scope.md. stdout identity is recorded by event, not a moving logfile hash.','files':list(locks.values())})
write('binding-qa.json',binding)
qa={'status':'passed' if not errors else 'failed','scope':'Exact C format, identity, input bytes, declared P subject correspondence, current operations and inherited effective-use copies. Not an installation acceptance validator, full termbase test, fresh M2 guard or literary A.','checks':checks,'errors':errors,'literary_rework_findings_remain':5,'not_performed':'No receipt registry mutation or simulated A; no recomputation of M3 per-item subjects from a new final installed root; C binds exact subjects in the verified P.','checked_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()}
write('qa.json',qa)
print(dump(qa))
if errors:raise SystemExit(1)
