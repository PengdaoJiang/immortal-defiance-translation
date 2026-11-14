"""Finite existing-bytes/proof-lock audit, not another full restore or remote fetch."""
import hashlib,json,pathlib,re,datetime
W=pathlib.Path(__file__).resolve().parent.parent;B=W/'backups';A=W/'attachments';errors=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def bind(p,expected_size=None,expected_sha=None):
 b=p.read_bytes();ds=list(A.glob('*/'+p.name))+list(A.glob('*/'+p.name+'.bin'))
 good=bool(ds) and all(q.read_bytes()==b for q in ds)
 if expected_size is not None and len(b)!=expected_size:errors.append([p.name,'size mismatch'])
 if expected_sha is not None and sha(b)!=expected_sha:errors.append([p.name,'sha mismatch'])
 if not good:errors.append([p.name,'missing/different stored raw download'])
 return {'name':p.name,'bytes':len(b),'sha256':sha(b),'stored_raw_paths':[str(q) for q in ds],'all_stored_raw_download_bytes_equal':good}
receipt=B/'RESTORE-twentyfifth-adca4fc2-20261101.md';text=receipt.read_text();receiptd=bind(receipt,7457,'0eadf1605965f4ca68037d22cc71e3bb957af2b8d6be5db472ec8c4dfcbf1894')
proofs=[]
for name,n,h in re.findall(r'^- ((?:VERIFY-|AUDIT-|CAPTURE-)[^:]+): (\d+) B / ([a-f0-9]{64})$',text,re.M):
 p=B/name;b=p.read_bytes();good=len(b)==int(n) and sha(b)==h
 if not good:errors.append([name,'proof lock mismatch'])
 proofs.append({'name':name,'bytes':len(b),'sha256':sha(b),'passed':good})
records=json.loads((B/'REMOTE-PARTS-twentyfifth-20261101-164700.json').read_bytes());rec={x['name']:x for x in records};manifests=[];parts=[];whole=[]
for name,n,h in [('immortal-defiance-cumulative-e237f01b-twentyfifth-20261101-164700.bundle.complete.transport.json',1954,'b5312add080e11b7b1a5e4eb2283625125ffb35d87f611ce9e7e69c35124f053'),('immortal-defiance-wip-consolidated-twentyfifth-adca4fc2-20261101-164700.tar.gz.complete.transport.json',2575,'fb201bd91e712afedd49b33c0b4966df7a9d264c3d64aa0fea8e86c1154e2322')]:
 p=B/name;manifests.append(bind(p,n,h));d=json.loads(p.read_bytes());total=0;digest=hashlib.sha256()
 for x in sorted(d['transport_files'],key=lambda x:x['index']):
  q=pathlib.Path(rec[x['name']]['path']);b=q.read_bytes();good=len(b)==x['bytes'] and sha(b)==x['sha256'] and b==(B/x['name']).read_bytes() and rec[x['name']]['id']==x['drive_id'];digest.update(b);total+=len(b)
  if not good:errors.append([x['name'],'part raw bytes/id/lock mismatch'])
  parts.append({'name':x['name'],'drive_id':x['drive_id'],'bytes':len(b),'sha256':sha(b),'passed':good})
 good=total==d['logical_archive']['bytes'] and digest.hexdigest()==d['logical_archive']['sha256']
 if not good:errors.append([name,'ordered stored raw whole digest mismatch'])
 whole.append({'logical_archive':d['logical_archive']['name'],'bytes':total,'sha256':digest.hexdigest(),'passed':good})
result={'kind':'bounded-standalone25-existing-stored-raw-and-proof-lock-audit-NOT-new-restore-or-remote-fetch','checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'receipt':receiptd,'proof_locks':proofs,'manifests':manifests,'parts':parts,'ordered_raw_part_logical_whole_digests':whole,'errors':errors,'limits':'No original 1GB full read, no WIP extraction or new bare restore, no new remote operation. Restore claims remain bound to actual existing VERIFY evidence; independent work here rechecks exact proof locks, stored actual downloads, both manifests, 8 parts and ordered whole digests.'}
out=pathlib.Path(__file__).resolve().parent/'standalone25-preparation-evidence.json'
with out.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'receipt':receiptd,'proof_locks':len(proofs),'manifests':len(manifests),'parts':len(parts),'whole':whole,'errors':errors},ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
