"""Configured single-version reading. No acceptance or publishing action."""
import argparse,hashlib,json,sys,tempfile,uuid,os,stat
from pathlib import Path
sys.dont_write_bytecode=True
sys.pycache_prefix=str(Path(tempfile.gettempdir())/('edition-no-cache-'+uuid.uuid4().hex))
ROOT=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def safe(p):
 p=Path(os.path.abspath(p))
 for x in (p,*p.parents):
  if x.is_symlink() or getattr(x,'is_junction',lambda:False)():raise RuntimeError('linked deployment path')
  if x.exists() and getattr(x.stat(follow_symlinks=False),'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024):raise RuntimeError('reparse deployment path')
 return p
def relative(root,n):
 if not isinstance(n,str) or not n or '\\' in n or ':' in n or n.startswith('/') or any(x in ('','.','..') for x in n.split('/')):raise RuntimeError('invalid state relative path')
 return safe(root/n)
def configured():
 ready=json.loads(safe(ROOT/'DEPLOYMENT-READY.json').read_bytes())
 raw=safe(ROOT/'RUNTIME-CONFIG.json').read_bytes()
 if ready.get('runtime_config_sha256')!=sha(raw):raise RuntimeError('deployment not ready/config drift')
 config=json.loads(raw);owner=safe(ROOT/'DEPLOYMENT-OWNER.json').read_bytes()
 state=safe(config['state_root'])
 if safe(state/'DEPLOYMENT-OWNER.json').read_bytes()!=owner or sha(owner)!=ready['owner_sha256']:raise RuntimeError('deployment ownership differs')
 manifest=safe(ROOT/'RUNTIME-FILES.json').read_bytes()
 if sha(manifest)!=config['runtime_files_sha256']:raise RuntimeError('runtime manifest differs')
 for n,m in json.loads(manifest)['files'].items():
  b=relative(ROOT,n).read_bytes()
  if len(b)!=m['bytes'] or sha(b)!=m['sha256']:raise RuntimeError('runtime source differs: '+n)
 raw=safe(state/'CONFIG.json').read_bytes()
 if sha(raw)!=config['state_config_sha256']:raise RuntimeError('state config differs')
 if safe(state/'READY').read_bytes()!=b'quiescent-workspace-stage-v1\n':raise RuntimeError('staged state not ready')
 config=json.loads(raw)
 if config.get('kind')!='edition-workflow-state-v1':raise RuntimeError('state configuration type differs')
 return state,config
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path);p.add_argument('--expected-token');p.add_argument('--note-sha256')
 modes=p.add_mutually_exclusive_group(required=True)
 modes.add_argument('--chapter');modes.add_argument('--metadata',action='store_true');modes.add_argument('--lookup-note');modes.add_argument('--lookup-original');modes.add_argument('--english',action='store_true');modes.add_argument('--bilingual',action='store_true');modes.add_argument('--manifest',action='store_true');modes.add_argument('--dictionary',choices=('entities.tsv','terms.tsv','aliases.tsv'))
 a=p.parse_args()
 if a.note_sha256 and not(a.lookup_note or a.lookup_original):p.error('note digest requires lookup')
 state,config=configured();sys.path.insert(0,str(ROOT))
 from acceptance import ObservedReviewAuthority,ReviewedRegistry
 from version_outlet import VersionOutlet
 from book_reader import BookReader
 from canonical_renderer import trusted_renderer
 authority=ObservedReviewAuthority(relative(state,config['authority_index']),config['authority_sha256'])
 _,observed=authority.read()
 if observed['work_id']!=config['work_id']:raise RuntimeError('authority work differs')
 registry=ReviewedRegistry(relative(state,config['registry']),authority)
 outlet=VersionOutlet(relative(state,config['outlet']),registry,expected_work_id=config['work_id'])
 output=safe(a.output) if a.output else None
 if output and (output.exists() or any(output==r or output.is_relative_to(r) for r in (ROOT,state))):raise RuntimeError('new output outside runtime/state required')
 with outlet.open_current(expected_token=a.expected_token) as version:
  if a.english:raw=version.read('immortal-defiance.en.txt')
  elif a.bilingual:raw=version.read('immortal-defiance.bilingual.jsonl')
  elif a.manifest:raw=version.read('manifest.json')
  elif a.dictionary:raw=version.read('dictionary/'+a.dictionary)
  else:raw=BookReader(version,trusted_renderer()).render(chapter=a.chapter,metadata=a.metadata,lookup_note=a.lookup_note,lookup_original=a.lookup_original,note_sha256=a.note_sha256)
  authority.read()
  if output:
   with output.open('xb') as f:f.write(raw)
  else:sys.stdout.buffer.write(raw)
  print(json.dumps({'binding_id':version.binding_id,'activation_token':version.token,'content_id':version.binding.content_id,'review_scope':observed['review_scope'],'scope':'configured externally reviewed binding; read grants no acceptance'}),file=sys.stderr)
if __name__=='__main__':main()
