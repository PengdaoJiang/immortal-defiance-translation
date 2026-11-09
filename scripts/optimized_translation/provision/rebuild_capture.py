#!/usr/bin/env python3
"""Rebuild the exact frozen R0 inputs from Git, never from an old workspace.

This is one-time technical provisioning. It creates no literary approval and
never changes a Git ref. The native core must still admit the new instance.
"""
import argparse,base64,hashlib,importlib.util,io,json,os,pathlib,subprocess,sys,time,types,zipfile,zlib
HERE=pathlib.Path(__file__).resolve().parent
PINS_SHA='beb2d612cde961d5ebd346400e03e70ae625cf49f86d0901d9a40cd47ebaf3ce'
HEAD='9f9d13d94eac30731142fdc1577bb298eb5ff2b9';DOMAIN='fixed-fullbook-readonly/v1'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
canon=lambda obj:json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def need(ok,message):
 if not ok:raise ValueError(message)
def metadata():
 raw=(HERE/'PINS.json').read_bytes();need(sha(raw)==PINS_SHA,'provision metadata pin');pins=json.loads(raw);out={}
 for name,row in pins.items():
  if 'stored_parts' in row:
   need(type(row['stored_parts']) is list and bool(row['stored_parts']),'nonempty ordered provision parts')
   chunks=[]
   for part in row['stored_parts']:
    data=(HERE/part['path']).read_bytes();need(len(data)==part['bytes'] and sha(data)==part['sha256'],'exact provision part');chunks.append(data)
   raw=b''.join(chunks)
  else:raw=(HERE/row['stored_path']).read_bytes()
  need(len(raw)==row['stored_bytes'] and sha(raw)==row['stored_sha256'],'stored provision file')
  if row['stored_path'].endswith('.b64'):
   encoded=base64.b64decode(raw,validate=True);decoder=zlib.decompressobj();raw=decoder.decompress(encoded,row['bytes']+1);need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'compressed provision boundary')
  need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'expanded provision identity');out[name]=raw
 return out
class Git:
 def __init__(self,repo,commit):self.repo=pathlib.Path(repo).resolve();self.commit=commit;self.bytes=0
 def run(self,*args):
  env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')};env.update(GIT_NO_REPLACE_OBJECTS='1',GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT='0')
  return subprocess.check_output(['git','-c','core.packedGitWindowSize=8m','-c','core.packedGitLimit=16m','-c','core.deltaBaseCacheLimit=8m','-C',str(self.repo),*args],env=env,stderr=subprocess.PIPE,timeout=60)
 def read(self,path):
  row=self.run('ls-tree','-z',self.commit,'--',path).rstrip(b'\0');meta,name=row.split(b'\t',1);mode,kind,oid=meta.decode().split();need(name.decode()==path and kind=='blob' and mode=='100644','plain exact Git original')
  raw=self.run('cat-file','blob',oid);need(hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==oid,'Git original identity');self.bytes+=len(raw);return raw,oid
class Budget:
 def __init__(self,timeout):self.start=time.monotonic();self.timeout=timeout
 def tick(self):need(time.monotonic()-self.start<self.timeout,'provision timeout')
def rebuild(repository,expected_base,output,platform_service,timeout=180):
 write_new=platform_service.write_exclusive
 need(expected_base==HEAD,'this frozen R0 requires its exact Git source commit')
 out=pathlib.Path(output).resolve();out.mkdir(mode=0o700,parents=False,exist_ok=False);platform_service.sync_directory(out.parent);budget=Budget(timeout);meta=metadata();contract=json.loads(meta['source-contract.json']);rows=[json.loads(x) for x in meta['owners.jsonl'].splitlines()];need(len(rows)==2079,'complete owner metadata')
 s=types.ModuleType('frozen_source_helpers');exec(compile(meta['source_helpers.py'],str(HERE/'source_helpers.py'),'exec'),s.__dict__)
 git=Git(repository,expected_base);need(git.run('cat-file','-t',expected_base).strip()==b'commit','exact source commit exists');blobs={}
 for pin in contract['source_pins']:
  raw,oid=git.read(pin['path']);need(oid==pin['oid'] and len(raw)==pin['bytes'] and sha(raw)==pin['sha256'].lower(),'source fixed pin');blobs[pin['path']]=raw
 sourcepins=sha(canon(contract['source_pins']));config=s.strict_json(blobs['project.json'],'project');patch=s.strict_json(blobs['data/editorial/patches.json'],'patch');issues=s.tsv(blobs['data/editorial/issues.tsv'],s.SOURCE_HEADER,'issues');original,records,ps=s.patched_records(blobs['仙逆.txt'],config,patch,issues,budget);del blobs['仙逆.txt']
 units,volumes,metadata_result,result=s.source_structure(original,records,config,budget);result['patches']=ps;need(result==contract['expected_source'],'entire admitted source structure')
 scopes=s.volume_scopes(s.tsv(blobs['data/editorial/translation-volume-plan.tsv'],s.VOLUME_HEADER,'volume'),units,volumes,metadata_result)
 for key,scope in scopes.items():need(s.canonsha(scope)==contract['source_scope_pins'][key]['ordered_members_sha256'],'ordered volume scope')
 archive_raw,archive_oid=git.read('data/editorial/history/M5-full-draft.zip');archive=zipfile.ZipFile(io.BytesIO(archive_raw))
 structural=[i for i,r in enumerate(records)if s.CHAPTER_RE.fullmatch(r[1])or s.VOLUME_RE.fullmatch(r[1])];nxt={a:b for a,b in zip(structural,structural[1:]+[len(records)])};markers=[i for i in structural if s.CHAPTER_RE.fullmatch(records[i][1])]
 def rec(i):
  line,text,pids,part=records[i];return {'record_index':i,'source_line':line,'critical':text,'diplomatic':original[line-1],'patch_ids':list(pids),'split_part':part}
 total=0;prior_count=0
 for u,row in zip(units,rows):
  budget.tick();uid=u['source_unit_id'];need(uid==row['owner'],'ordered owner identity');folder=out/uid;folder.mkdir(mode=0o700);start=markers[u['ordinal']-1];end=nxt[start];lo=start+1;hi=end
  while lo<hi and records[lo][1]=='':lo+=1
  while hi>lo and records[hi-1][1]=='':hi-=1
  shell={'domain':'fixed-independent-source-owner/v1','certificate_contract':'fixed-independent-source-certificate/v1','fixed_source_commit':HEAD,'source_pins_sha256':sourcepins,'source_unit':u,'heading':rec(start),'span':{'marker_index':start,'next_marker_index':end,'trim_start':lo,'trim_end':hi,'leading_blank_records':[rec(i)for i in range(start+1,lo)],'trailing_blank_records':[rec(i)for i in range(hi,end)],'next_marker':rec(end)if end<len(records)else None}}
  source_rows=[]
  for i in range(lo,hi):
   r=rec(i);source_rows.append([r['source_line'],r['critical'],None if r['diplomatic']==r['critical'] else r['diplomatic'],r['patch_ids'],r['split_part']])
  raw=canon({'domain':DOMAIN,'kind':'compact-source','encoding':'rows:[source_line,critical,diplomatic_or_null_same,patch_ids,split_part];record_index=trim_start+position;paragraph_id=SU-P+nonblank_ordinal','shell':shell,'rows':source_rows})
  raw_target,oid=git.read('translation/en/units/'+uid+'.json');stage=row['provenance']['stage_owner_receipt'];need(oid==stage['current_git_oid'],'current target Git identity')
  payloads={'source':raw,'current':raw_target}
  if stage['previous'] is not None:
   previous=archive.read('translation/en/units/'+uid+'.json');need(hashlib.sha1(f'blob {len(previous)}\0'.encode()+previous).hexdigest()==row['retained']['source_git_blob'],'M5 archive selected prior Git identity');payloads['previous']=previous;prior_count+=1
  for kind,raw in payloads.items():
   need(len(raw)==stage[kind]['stored_bytes'] and sha(raw)==stage[kind]['sha256'],'exact rebuilt '+kind+' '+uid);write_new(folder/(kind+'.raw.json'),raw);total+=len(raw)
  platform_service.sync_directory(folder)
 for name in ['owners.jsonl','receipt.json','inventory.json']:write_new(out/name,meta[name])
 report={'status':'PASS_EXACT_R0_REBUILT_FROM_GIT','source_commit':HEAD,'owners':len(units),'prior_targets':prior_count,'payload_bytes':total,'expected_payload_bytes':69286076,'all_payload_sha256_matched':True,'old_capture_payload_reads':0,'old_workspace_dependencies':0,'source_result':result,'m5_archive_git_blob':archive_oid,'git_read_bytes':git.bytes,'seconds':time.monotonic()-budget.start,'literary_approval_added':False,'native_instance_admitted':False,'provision_metadata_pin':PINS_SHA}
 need(total==69286076 and prior_count==111,'complete capture totals');write_new(out/'REBUILD_RESULT.json',canon(report));platform_service.sync_directory(out);return report
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repository',required=True);parser.add_argument('--expected-base',required=True);parser.add_argument('--output',required=True);parser.add_argument('--runtime',required=True);parser.add_argument('--runtime-sha256',required=True);parser.add_argument('--timeout',type=int,default=180);a=parser.parse_args()
 import build_runtime
 h=build_runtime.host(a.runtime,a.runtime_sha256)
 limits=h.platform.set_worker_limits(memory_bytes=512*1024**2,cpu_seconds=a.timeout,file_bytes=128*1024**2)
 result=rebuild(a.repository,a.expected_base,a.output,h.platform,a.timeout);result['worker_limits']=limits;print(json.dumps(result))
