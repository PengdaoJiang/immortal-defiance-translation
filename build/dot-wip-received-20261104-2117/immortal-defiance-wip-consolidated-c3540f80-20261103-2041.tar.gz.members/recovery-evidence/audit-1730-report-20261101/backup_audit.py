"""Bounded local evidence audit only; no download, restore, extraction or project write."""
import argparse,datetime,hashlib,json,pathlib,re,subprocess,tarfile
W=pathlib.Path(__file__).resolve().parent.parent
B=W/'backups'; A=W/'attachments'; R=W/'immortal-defiance-translation'
def sha(b): return hashlib.sha256(b).hexdigest()
def descriptor(p):
 b=p.read_bytes(); return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def local_raw_cmp(name,errors):
 p=B/name;b=p.read_bytes(); candidates=sorted(list(A.glob('*/'+name))+list(A.glob('*/'+name+'.bin')))
 if not candidates: errors.append(['no stored remote raw download',name]);return {'local':descriptor(p),'downloads':[],'all_equal':False}
 out=[]
 for c in candidates:
  d=descriptor(c);d['byte_equal']=c.read_bytes()==b;out.append(d)
  if not d['byte_equal']:errors.append(['stored download bytes differ',str(c)])
 return {'local':descriptor(p),'downloads':out,'all_equal':all(x['byte_equal'] for x in out)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--receipt',required=True);ap.add_argument('--output',required=True);args=ap.parse_args();errors=[]
 receipt=pathlib.Path(args.receipt);text=receipt.read_text();receipt_cmp=local_raw_cmp(receipt.name,errors)
 checkpoint=re.search(r'Formal checkpoint ([a-f0-9]{40}); Git prerequisite ([a-f0-9]{40})',text)
 if not checkpoint:raise ValueError('unrecognized exact checkpoint/prerequisite receipt format')
 target,prereq=checkpoint.groups();counts=re.search(r'(\d+) complete draft units / (\d+) source paragraphs',text)
 archives=[];membercheck=None
 rows=re.findall(r'(Git|WIP) ([^\s:]+):\s*(\d+) bytes; SHA256 ([a-f0-9]{64}); Drive\s*([a-zA-Z0-9_-]+)',text)
 if not rows:
  rows=[('Git' if name.endswith('.bundle') else 'WIP',name,n,h,did) for name,n,h,did in re.findall(r'^(immortal-defiance-(?:increment-[^\n]+\.bundle|wip-delta-[^\n]+\.tar\.gz))\n(\d+) bytes; SHA256 ([a-f0-9]{64})\nDrive: ([a-zA-Z0-9_-]+)$',text,re.M)]
 for role,name,n,h,did in rows:
  cmp=local_raw_cmp(name,errors);p=B/name;b=p.read_bytes()
  if len(b)!=int(n) or sha(b)!=h:errors.append(['archive lock mismatch',name])
  row={'role':role,'drive_id':did,'lock_bytes':int(n),'lock_sha256':h,'stored_raw_cmp':cmp}
  if role=='Git':
   for command in [['bundle','verify',str(p)],['bundle','list-heads',str(p)]]:
    q=subprocess.run(['git',*command],cwd=R,capture_output=True,text=True);row[' '.join(command[:2])]={'exit_code':q.returncode,'stdout':q.stdout,'stderr':q.stderr}
    if q.returncode:errors.append(['bundle command failed',command,q.stderr])
   if target not in row['bundle list-heads']['stdout']:errors.append('bundle target not present')
   if prereq not in row['bundle verify']['stdout']+row['bundle verify']['stderr']:errors.append('bundle prerequisite not reported')
  if role=='WIP':
   with tarfile.open(p) as tf:
    members=tf.getmembers();lookup={m.name:m for m in members}
    if len(lookup)!=len(members):errors.append('duplicate WIP tar member names')
    if any(not m.isfile() or pathlib.PurePosixPath(m.name).is_absolute() or '..' in pathlib.PurePosixPath(m.name).parts for m in members):errors.append('nonregular/unsafe WIP member')
    manifest=json.load(tf.extractfile('RESTORE-WIP.json'));files=manifest['files'];total=0;checked=[]
    if set(lookup)!={x['path'] for x in files}|{'RESTORE-WIP.json'}:errors.append('WIP manifest/archive membership mismatch')
    for x in files:
     mb=tf.extractfile(x['path']).read();ok=len(mb)==x['bytes'] and sha(mb)==x['sha256'].lower();total+=len(mb)
     if not ok:errors.append(['WIP member lock mismatch',x['path']])
     checked.append({'path':x['path'],'bytes':len(mb),'sha256':sha(mb),'passed':ok})
    if manifest['formal_base']!=target:errors.append('WIP formal pin mismatch')
    if manifest['required_wip_base']!='private-drive-4c98d2468c8b920ac4':errors.append('WIP no longer uses standalone25 logical base; inspect new base')
    membercheck={'members':len(files),'all_data_members_rehashed':True,'total_data_bytes':total,'formal_base':manifest['formal_base'],'required_wip_base':manifest['required_wip_base'],'required_wip_base_locator_kind':manifest['required_wip_base_locator_kind'],'preceding_delta_ids':manifest['required_wip_deltas'],'small_delta_number':manifest['small_delta_number_after_standalone_base'],'collection_started_utc':manifest['collection_started_utc'],'file_capture_finished_utc':manifest['file_capture_finished_utc'],'changed_after_capture_not_included':manifest['changed_after_capture_not_included'],'new_after_inventory_not_included':manifest['new_after_inventory_not_included'],'member_checks':checked}
  archives.append(row)
 if len(archives)!=2:errors.append('did not identify exactly Git and WIP archives')
 result={'kind':'bounded-stored-download-and-small-increment-evidence-audit-NOT-new-remote-download-or-full-restore','checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'receipt':receipt_cmp,'formal_checkpoint':target,'git_prerequisite':prereq,'receipt_claimed_drafts':int(counts[1]) if counts else None,'receipt_claimed_source_paragraphs':int(counts[2]) if counts else None,'archives':archives,'wip':membercheck,'errors':errors,'limits':'Compared existing actual raw-download bytes independently; did not redownload from Drive, recreate a restore, reread original 1GB full, or establish coverage for any later formal commit. Later WIP candidate changes explicitly remain unbacked by this fixed capture.'}
 with pathlib.Path(args.output).open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ['wip','archives']},ensure_ascii=False,indent=2));print('MEMBERS',membercheck['members'] if membercheck else None,'ERRORS',errors)
 return bool(errors)
if __name__=='__main__':raise SystemExit(main())
