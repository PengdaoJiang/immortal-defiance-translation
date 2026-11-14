from pathlib import Path
import sys,json,csv,io,hashlib,dataclasses,copy,datetime
ROOT=Path('immortal-defiance-translation').resolve()
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as n
D=ROOT/'data/alignment/batches/attempts/m1-v13-07-recovery-source-issues-20261104'
OUT=Path('m1-v13-07-source-A')
h=lambda x:hashlib.sha256(x).hexdigest().upper()
J=lambda p:json.loads(Path(p).read_bytes())
def refs(x):
 if isinstance(x,dict):
  if 'path'in x and 'sha256'in x: yield x
  for v in x.values():yield from refs(v)
 elif isinstance(x,list):
  for v in x:yield from refs(v)
def tsv(raw):return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
P=J(D/'M1-V13-07.production.json');C=J(D/'M1-V13-07.counter-review.json')
assert h((D/'M1-V13-07.production.json').read_bytes())=='47C5D2D4E8AA249E5D5E8E1B56EF1799A1CF8CCD899B32D7A96B531629DE0CF6'
assert h((D/'M1-V13-07.counter-review.json').read_bytes())=='0DE77A45D5D9D1CF62BE76AAA5E2E70597194F688E8E1C84E8A9558538EDA1E3'
checks={'task_id':'/root/adjudicate_source_2073','checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'scope':'Independent source-preserved M1-V13-07 successor verification, not full-stage QA or literary rereading','script_sha256':h((ROOT/'scripts/novel_pipeline.py').read_bytes())}
refrows=[]
for role,x in [('P',P),('C',C)]:
 for r in refs(x):
  p=ROOT/r['path']; actual=h(p.read_bytes());assert actual==r['sha256'],(role,r['path'],actual)
  refrows.append({'role':role,'path':r['path'],'sha256':actual})
checks['direct_pinned_refs']=refrows
freezes={}
for name,expected in [('producer-domain-freeze-confirmation.md','1FB0986D7407230D78490BED7ED5542DE762C596A480FCA93AE3C267E9082DD6'),('counter-domain-freeze-confirmation.md','495AF8113777EF4D4117982C6EC93B6E764202A2024469398A7AEC579004C266'),('counter-domain-byte-check.json','DDFA29873ED5FA6120A4E6835B48205A3D2F375AFA6EF3FF2839517B4CEAC4F6')]:
 actual=h((D/name).read_bytes());assert actual==expected;freezes[name]=actual
checks['actual_role_confirmation_sha256s']=freezes
S=P['source_preserved_successor'];assert set(S)=={'schema_version','reviewed_delta','predecessor_files'} and S['schema_version']==1
pre={}
for logical,r in S['predecessor_files'].items():
 raw=(ROOT/r['path']).read_bytes();assert h(raw)==r['sha256'];assert raw==(ROOT/logical).read_bytes(),logical;pre[logical]=raw
checks['six_predecessors_match_current_bytes']=True
checks['predecessor_row_counts']={k:len(tsv(v)) for k,v in pre.items() if k.endswith('.tsv')}
old=[J(ROOT/P['inheritance']['prior_artifacts'][k]['path']) for k in ['production','counter-review','adjudication']]
oldp,oldc,olda=old
oldreceipts={r['receipt_id']:r for r in tsv(pre['data/governance/task-receipts.tsv'])}
for r in P['inheritance']['prior_chain']:
 assert r==oldreceipts[r['receipt_id']]
 assert h((ROOT/r['output_path']).read_bytes())==r['output_sha256']
oldchain=P['inheritance']['prior_chain']
assert len(set(x['task_id'] for x in oldchain))==3
for i in [1,2]:
 assert oldchain[i]['input_sha256']==oldchain[i-1]['output_sha256'];assert oldchain[i]['review_of_receipt_id']==oldchain[i-1]['receipt_id']
assert [x['status'] for x in oldchain]==['completed','completed','accepted']
for suffix in ['4101','4102','4103']:assert 'RCP-20261104-'+suffix not in oldreceipts
checks['prior_chain_rows_and_edges_exact']=True
checks['new_receipt_ids_absent_from_predecessor']=True
scopeids=[f'SU-{i:06d}' for i in range(2064,2076)]
for doc,k in [(P,'scope_records'),(C,'scope_reviews'),(oldp,'scope_records'),(oldc,'scope_reviews'),(olda,'scope_adjudications')]:
 assert [r['scope_id'] for r in doc[k]]==scopeids
np={r['scope_id']:r for r in P['scope_records']};op={r['scope_id']:r for r in oldp['scope_records']};nc={r['scope_id']:r for r in C['scope_reviews']}
changed={}
for s in scopeids:
 assert np[s]['source_critical_sha256']==op[s]['source_critical_sha256']
 assert nc[s]['scope_subject_sha256']==np[s]['scope_subject_sha256'] and nc[s]['recommendation']==np[s]['review_status']
 diffs=[k for k in set(np[s])|set(op[s]) if np[s].get(k)!=op[s].get(k)]
 if diffs: changed[s]=sorted(diffs)
assert set(changed)=={'SU-002073','SU-002074'}
assert all(v==['issue_ids','notes','review_status','scope_subject_sha256'] for v in changed.values())
assert [s for s in scopeids if s not in changed]==P['inheritance']['unchanged_scope_ids']
checks['changed_scope_fields']=changed
checks['ten_unchanged_scope_records_exact']=[s for s in scopeids if s not in changed]
config=n.load_config(); raw,rawhash,lines,stats=n.read_and_validate_baseline(config);records,applied=n.apply_patches(lines,config);corpus=n.segment_corpus(records,lines,config)
delta=S['reviewed_delta']
assert h(raw)==delta['source_sha256s']['baseline']
critical=('\r\n'.join(x.text for x in records)+'\r\n').encode()
assert h(critical)==delta['source_sha256s']['critical']
assert critical==(ROOT/'data/source/history/zh-critical-B180D6461297.txt').read_bytes()
retained_paras=[json.loads(x) for x in (ROOT/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').read_text().splitlines()]
retained_units=[json.loads(x) for x in (ROOT/'data/source/history/source-units-8E0A7047DCB2.jsonl').read_text().splitlines()]
assert [dataclasses.asdict(x) for x in corpus.paragraphs]==retained_paras
assert [dataclasses.asdict(x) for x in corpus.units]==retained_units
checks['source_objects_equal']={'baseline':h(raw),'critical':h(critical),'paragraph_count':len(retained_paras),'unit_count':len(retained_units)}
bypara={r['paragraph_id']:r for r in retained_paras}
for a in delta['anchors']:
 r=bypara[a['paragraph_id']];assert r['source_line']==a['source_line'];assert r['critical_sha256']==a['paragraph_sha256']
 assert r['zh_diplomatic']==r['zh_critical']==lines[a['source_line']-1];assert r['zh_critical'][a['start']:a['end']]==a['observed'];assert not r['patch_ids']
checks['anchors']=delta['anchors']
assert len(delta['issues'])==len(delta['issue_scopes'])==len(delta['anchors'])==3
ids={r['issue_id'] for r in delta['issues']};assert len(ids)==3;assert ids.isdisjoint({r['issue_id'] for r in tsv(pre['data/editorial/issues.tsv'])})
assert ids=={r['issue_id'] for r in delta['issue_scopes']}=={r['issue_id'] for r in delta['anchors']}
for r in delta['issues']:assert (r['severity'],r['category'],r['status'])==('high','interpretive','accepted')
for r in delta['issue_scopes']:assert r['relation']=='unresolved-source-condition' and r['scope_id'] in changed
for s in changed:
 assert set(np[s]['issue_ids'])=={r['issue_id'] for r in delta['issue_scopes'] if r['scope_id']==s}
 assert np[s]['review_status']=='unresolvable' and np[s]['notes']==delta['scope_notes'][s] and np[s]['notes']
target=dict(pre)
for logical,key in [('data/editorial/issues.tsv','issues'),('data/editorial/issue-scopes.tsv','issue_scopes')]:
 oldraw=pre[logical];assert oldraw.endswith(b'\n');header=oldraw.decode('utf-8-sig').splitlines()[0].split('\t')
 for row in delta[key]:assert set(row)==set(header) and all(not any(ch in str(v) for ch in '\t\r\n') for v in row.values())
 append=''.join('\t'.join(row[k] for k in header)+'\n' for row in delta[key]).encode();target[logical]=oldraw+append
 assert tsv(target[logical])==tsv(oldraw)+delta[key]
checks['target_ledger_hashes']={k:h(target[k]) for k in n.M1_ALIGNMENT_INPUT_PATHS}
batch=next(b for b in n.chinese_alignment_batches(corpus) if b['batch_id']=='M1-V13-07')
manifest=n.chinese_alignment_batch_input_manifest(corpus,batch)
for r in manifest['locked_inputs']:r['sha256']=h(target[r['path']])
assert manifest==J(D/'canonical-input-manifest.json')
assert n.canonical_payload_sha256(manifest)==P['input_manifest_sha256']
checks['manifest_payload_sha256']=n.canonical_payload_sha256(manifest);checks['manifest_file_sha256']=h((D/'canonical-input-manifest.json').read_bytes())
rows={r['scope_id']:r for r in tsv(pre['data/alignment/zh-review.tsv'])}
subj={}
for s in scopeids:
 r=copy.deepcopy(rows[s]);r.update({'review_status':np[s]['review_status'],'issue_ids':';'.join(np[s]['issue_ids']),'notes':np[s]['notes']});rows[s]=r
 subj[s]=n.governed_subject_sha256(r,exclude_status=False);assert subj[s]==np[s]['scope_subject_sha256']
assert n.chinese_alignment_batch_subject_sha256(scopeids,rows)==P['subject_sha256']==C['subject_sha256']
checks['scope_subjects']=subj;checks['batch_subject_sha256']=P['subject_sha256']
for name,tid,role,inp,outname,upstream in [('producer','/root/resolve_source_2073_p','producer',P['input_manifest_sha256'],'M1-V13-07.production.json',''),('counter','/root/resolve_source_2074_c','counter-reviewer',h((D/'M1-V13-07.production.json').read_bytes()),'M1-V13-07.counter-review.json','RCP-20261104-4101')]:
 rr=tsv((D/(name+'-receipt.proposed.tsv')).read_bytes());assert len(rr)==1;r=rr[0]
 assert r['task_id']==tid and r['role']==role and r['stage']=='M1' and r['scope_id']=='M1-V13-07' and r['input_sha256']==inp and r['output_sha256']==h((D/outname).read_bytes()) and r['review_of_receipt_id']==upstream and r['status']=='completed'
 assert r['output_path']==(D/outname).relative_to(ROOT).as_posix()
checks['new_P_C_receipt_bindings_exact']=True
checks['historical_manifest_present']=(ROOT/oldp['input_manifest_path']).exists()
checks['not_performed']=['source changes','formal writes','registry append','182-batch technical inheritance preflight','m1-assemble','chinese-qa','English or hold acceptance']
(OUT/'adjudicator-input-verification.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in checks.items() if k not in ['direct_pinned_refs','anchors','scope_subjects']},ensure_ascii=False,indent=2))
