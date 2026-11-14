"""Standard pure input calculations only; no receipt, decision, or formal write."""
from pathlib import Path
import csv, io, json, sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'candidate'))
from scripts import novel_pipeline as p
root=Path(sys.argv[1]).resolve(strict=True); proposal=Path(sys.argv[2]).resolve(strict=True)
out=HERE/'calculated-proposal'; out.mkdir(exist_ok=True)
p.ROOT=p.Path(root); p.CONFIG_PATH=p.ROOT/'project.json'
config=p.load_config(); _,_,lines,_=p.read_and_validate_baseline(config)
records,_=p.apply_patches(lines,config); corpus=p.segment_corpus(records,lines,config)
batch=next(b for b in p.chinese_alignment_batches(corpus) if b['batch_id']=='M1-V13-07')
previous={name:(root/name).read_bytes() for name in p.M1_ALIGNMENT_INPUT_PATHS}; after=dict(previous)
filemap={'data/editorial/issues.tsv':'issue-rows.proposed.tsv','data/editorial/issue-scopes.tsv':'issue-scope-rows.proposed.tsv'}
for logical,filename in filemap.items():
    raw=(proposal/filename).read_bytes(); header, appended=raw.split(b'\n',1)
    assert header==previous[logical].split(b'\n',1)[0].rstrip(b'\r') and appended.endswith(b'\n') and previous[logical].endswith(b'\n')
    after[logical]+=appended
    (out/Path(logical).name).write_bytes(after[logical])
manifest=p.chinese_alignment_batch_input_manifest(corpus,batch)
manifest['locked_inputs']=[{'path':name,'sha256':p.sha256_bytes(after[name])} for name in p.M1_ALIGNMENT_INPUT_PATHS]
priorraw=(root/'data/alignment/zh-review.tsv').read_bytes(); prior=list(csv.DictReader(io.StringIO(priorraw.decode()),delimiter='\t'))
byid={r['scope_id']:r for r in prior}; content=json.loads((proposal/'scope-record-content.proposed.json').read_bytes())
assert [r['scope_id'] for r in content['scope_records']]==batch['scope_ids']
projected={}; changed=[]
for r in content['scope_records']:
    sid=r['scope_id']; row={**byid[sid],**{k:r[k] for k in ['review_status','source_critical_sha256','notes']},'issue_ids':';'.join(r['issue_ids'])}
    subject=p.governed_subject_sha256(row,exclude_status=False)
    assert r['scope_subject_sha256'] in (None,subject)
    if subject!=p.governed_subject_sha256(byid[sid],exclude_status=False): changed.append(sid)
    projected[sid]=row; r['scope_subject_sha256']=subject
assert changed==['SU-002073','SU-002074']
subject=p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],projected)
full=[projected.get(r['scope_id'],r) for r in prior]
# Retained old governance fields here are a subject-only projection, not a new accepted chain.
def tsv(h,rs):return ('\t'.join(h)+'\n'+''.join('\t'.join(r[k] for k in h)+'\n' for r in rs)).encode()
(out/'zh-review.subject-projection.tsv').write_bytes(tsv(p.CHINESE_REVIEW_HEADER,full))
for name,obj in [('canonical-input-manifest.json',manifest),('scope-records.calculated.json',content['scope_records'])]:
    (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
source={'baseline':(root/'仙逆.txt').read_bytes(),'critical':(root/'data/source/history/zh-critical-B180D6461297.txt').read_bytes(), 'paragraphs':(root/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').read_bytes(),'source_units':(root/'data/source/history/source-units-8E0A7047DCB2.jsonl').read_bytes()}
issues=list(csv.DictReader(io.StringIO((proposal/'issue-rows.proposed.tsv').read_text()),delimiter='\t'));links=list(csv.DictReader(io.StringIO((proposal/'issue-scope-rows.proposed.tsv').read_text()),delimiter='\t'))
anchors=[]
for issue,pid,line,start,end,word,sha in [(issues[0],'SU-002073-P0029',126563,61,63,'犯人','4F7144359BCF1CCE6C883E1FC753BBAE3EDD852A5F9F08DAA533DF7413CB1461'),(issues[1],'SU-002073-P0034',126568,40,44,'一切未知','B5E14C1E8FB4D23D8C1DEAF4CEEA6460D582E42241373337D09E70B7BFF7CD13'),(issues[2],'SU-002074-P0001',126601,53,55,'凄后','3179C1244E85966165C75770C557C4986579431ED728D26682FE51287996F3DB')]:
    anchors.append(dict(issue_id=issue['issue_id'],paragraph_id=pid,source_line=line,start=start,end=end,observed=word,paragraph_sha256=sha))
reviewed=dict(schema_version=1,source_sha256s={k:p.sha256_bytes(v) for k,v in source.items()},issues=issues,issue_scopes=links,anchors=anchors,scope_notes={sid:projected[sid]['notes'] for sid in changed})
comparison=p._source_preserved_issue_delta(previous,after,reviewed,before_source=source,after_source=source,before_alignment=priorraw,after_alignment=tsv(p.CHINESE_REVIEW_HEADER,full),batch_scope_ids=batch['scope_ids'])
(out/'reviewed-delta.calculated.json').write_text(json.dumps(reviewed,ensure_ascii=False,indent=2)+'\n')
result=dict(kind='PURE CALCULATIONS FROM REAL P PROPOSAL; no receipt or acceptance',proposal_files=[dict(path=str(proposal/n),sha256=p.sha256_bytes((proposal/n).read_bytes())) for n in [*filemap.values(),'scope-record-content.proposed.json']],before_ledger_locks=[dict(path=n,sha256=p.sha256_bytes(v)) for n,v in previous.items()],after_ledger_locks=manifest['locked_inputs'],input_manifest_sha256=p.canonical_payload_sha256(manifest),subject_sha256=subject,changed_scope_subjects={sid:p.governed_subject_sha256(projected[sid],exclude_status=False) for sid in changed},batch_scope_ids=batch['scope_ids'],comparison=comparison,formal_writes=0,new_receipts=0)
(out/'calculation-report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False,indent=2))
