"""Install only real frozen role outputs and P-approved data in an isolated root."""
from pathlib import Path
import csv,io,json,shutil,hashlib,sys
HERE=Path(__file__).resolve().parent;formal=HERE.parent/'immortal-defiance-translation';root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE/'integration-new'
if not root.resolve().is_relative_to(HERE) or root.resolve()==formal.resolve() or not (root/'.git').exists():
 raise RuntimeError('isolated candidate root is not an independent task-local checkout')
domain=Path('data/alignment/batches/attempts/m1-v13-07-recovery-source-issues-20261104')
code=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else HERE/'candidate/scripts'
# Prove no write-through BEFORE the first copy or write, not after it.
write_names=[Path('scripts')/name for name in ['novel_pipeline.py','source_preserved_successor.py']]
write_names += [Path(name) for name in ['data/governance/task-receipts.tsv','data/editorial/issues.tsv','data/editorial/issue-scopes.tsv']]
for source in (formal/domain).rglob('*'):
 if source.is_symlink():raise RuntimeError('source role attachment must be a regular retained file')
 if source.is_file():write_names.append(source.relative_to(formal))
for name in write_names:
 target=root/name
 if not target.resolve().is_relative_to(root.resolve()):raise RuntimeError('candidate output escapes isolated root')
 for part in [target,*target.parents]:
  if part==root:break
  if part.is_symlink():raise RuntimeError('candidate write-through symlink is forbidden')
 if target.exists():
  stat=target.stat()
  if stat.st_nlink!=1:raise RuntimeError('candidate output has shared hard links')
  original=formal/name
  if original.exists() and (stat.st_dev,stat.st_ino)==(original.stat().st_dev,original.stat().st_ino):raise RuntimeError('candidate output aliases formal original')
if (root/'data/alignment/zh-review.tsv').read_bytes()!=(formal/domain/'predecessor/zh-review.tsv').read_bytes():
 raise RuntimeError('candidate must begin at exact predecessor alignment')
shutil.copytree(formal/domain,root/domain,dirs_exist_ok=True)
for name in ['novel_pipeline.py','source_preserved_successor.py']:
 shutil.copy2(code/name,root/'scripts'/name)
raw=(root/domain/'predecessor/task-receipts.tsv').read_bytes();rows=list(csv.DictReader(io.StringIO(raw.decode()),delimiter='\t'));header=list(rows[0]);prior={'RCP-20261011-1181','RCP-20261011-2181','RCP-20261011-3181'}
for row in rows:
 if row['receipt_id'] in prior:row['status']='superseded'
added=[]
for role in ['producer','counter','adjudicator']:
 new=list(csv.DictReader((root/domain/(role+'-receipt.proposed.tsv')).open(),delimiter='\t'));assert len(new)==1;row=new[0]
 assert row['receipt_id'] not in {r['receipt_id'] for r in rows}
 assert hashlib.sha256((root/row['output_path']).read_bytes()).hexdigest().upper()==row['output_sha256']
 rows.append(row);added.append(row['receipt_id'])
producer=json.loads((root/domain/'M1-V13-07.production.json').read_bytes());delta=producer['source_preserved_successor']['reviewed_delta']
for name,key in [('issues.tsv','issues'),('issue-scopes.tsv','issue_scopes')]:
 before=(root/domain/'predecessor'/name).read_bytes();head=before.split(b'\n',1)[0].decode().rstrip('\r').split('\t')
 appended=''.join('\t'.join(row[k] for k in head)+'\n' for row in delta[key]).encode()
 (root/'data/editorial'/name).write_bytes(before+appended)
(root/'data/governance/task-receipts.tsv').write_text('\t'.join(header)+'\n'+''.join('\t'.join(row[k] for k in header)+'\n' for row in rows))
# Deliberately leave the physical ledger at the exact accepted predecessor.
assert (root/'data/alignment/zh-review.tsv').read_bytes()==(root/domain/'predecessor/zh-review.tsv').read_bytes()
for name in ['data/governance/task-receipts.tsv','data/editorial/issues.tsv','data/editorial/issue-scopes.tsv','data/alignment/zh-review.tsv']:
 a,b=(formal/name).stat(),(root/name).stat();assert (a.st_dev,a.st_ino)!=(b.st_dev,b.st_ino)
print(json.dumps(dict(candidate_root=str(root),real_added_ids=added,formal_writes=0,physical_alignment='exact predecessor; standard assembler must project new rows'),indent=2))
