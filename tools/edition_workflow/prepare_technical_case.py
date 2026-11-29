"""Prepare a necessary metadata-only workflow migration for REAL technical review.

This produces no acceptance decision. All literary, note, reader and glossary
bytes remain unchanged. Only the new version's own manifest.json changes; the
old accepted master and its historical native manifest are never overwritten.
"""
import argparse,json,sys,zipfile
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from version_outlet import path,encode,digest,filehash,Conflict
from change_scope import derive
from book_contract import index_for,validate
from chunk_storage import build_members

V5_PACKAGE='2d0f3da4766c6f54b78241a24f843da5aad1cca5c5661f35d8d7757c29d7f0e3'

def technical_manifest(payload,source_basis):
 return encode({'kind':'bound-master-content-manifest-v1','purpose':'content/source identity for the new versioned workflow, not a replacement claim about old M7 receipt history',
  'source_basis':source_basis,'english_sha256':digest(payload['immortal-defiance.en.txt']),
  'bilingual_sha256':digest(payload['immortal-defiance.bilingual.jsonl']),
  'bilingual_index':index_for(payload['immortal-defiance.bilingual.jsonl']),
  'reader_contract':{n:digest(v) for n,v in payload.items() if n.startswith('reader/')},
  'auxiliary_dictionary_snapshot':{n:digest(v) for n,v in payload.items() if n.startswith('dictionary/')},
  'inherited_frozen_manifest_sha256':digest(payload['manifest.json']),
  'scope':'unchanged previously accepted literary bytes; current auxiliary dictionaries remain source-bound, not newly adjudicated',
  'new_literary_acceptance':False})

def make_archive(dest,work_id,source_basis,payload):
 m={'kind':'complete-content-version-v1','work_id':work_id,'source_basis':source_basis,
    'members':build_members(dict(sorted(payload.items())))}
 raw=encode(m)
 with path(dest).open('xb') as f:
  with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
   z.writestr('MANIFEST.json',raw)
   for name,data in sorted(payload.items()):z.writestr(name,data)
 return {'content_id':digest(raw),'manifest_sha256':digest(raw),'archive_sha256':filehash(dest),'manifest':m}


def source_file_payload(repo,record,source_paths):
 """Read originals bound by an already externally pinned qualification.

 source_paths comes from the fixed verified migration kit, not an archive.
 This verifies member bytes, deliberately not the old ZIP transport identity.
 """
 repo=path(repo).resolve(strict=True)
 if set(record['source_members'])!=set(source_paths):raise Conflict('qualified source inventory differs')
 payload={}
 for name,rel in source_paths.items():
  meta=record['source_members'][name]
  if meta['path']!=rel:raise Conflict('qualified source path differs')
  member=path(repo/rel)
  if not member.is_relative_to(repo) or not member.is_file():raise Conflict('missing qualified source file: '+rel)
  raw=member.read_bytes()
  if type(meta['bytes']) is not int or len(raw)!=meta['bytes'] or digest(raw)!=meta['sha256']:raise Conflict('qualified source bytes differ: '+rel)
  payload[name]=raw
 return payload

def main():
 p=argparse.ArgumentParser();p.add_argument('--source-repo',required=True,type=Path);p.add_argument('--migration-tools',required=True,type=Path);transport=p.add_mutually_exclusive_group(required=True);transport.add_argument('--qualified-archive',type=Path);transport.add_argument('--qualified-source-files',action='store_true',help='Read exact qualification-bound members from source-repo, not the original ZIP');p.add_argument('--qualification',required=True,type=Path);p.add_argument('--qualification-sha256',required=True);p.add_argument('--work',required=True,type=Path);p.add_argument('--work-id',default='immortal-defiance');a=p.parse_args()
 if not sys.flags.isolated or not sys.flags.no_site:raise Conflict('launch -I -S -B')
 if a.work_id!='immortal-defiance':raise Conflict('this verified source bridge is specific to immortal-defiance')
 kit=path(a.migration_tools);raw=(kit/'PACKAGE.json').read_bytes()
 if digest(raw)!=V5_PACKAGE:raise Conflict('migration package identity differs')
 for n,meta in json.loads(raw)['files'].items():
  data=path(kit/n).read_bytes()
  if len(data)!=meta['bytes'] or digest(data)!=meta['sha256']:raise Conflict('migration code differs')
 work=path(a.work);source_repo=path(a.source_repo).resolve(strict=True)
 if work.is_relative_to(source_repo) or source_repo.is_relative_to(work) or work.is_relative_to(kit) or kit.is_relative_to(work):raise Conflict('work overlaps protected source/code root')
 work.mkdir(exist_ok=False);sys.pycache_prefix=str(work/'never-cache')
 sys.path.insert(0,str(kit))
 from qualification import load,QualifiedReader,SOURCE_PATHS,MASTER_PATHS,KIND
 q=load(a.qualification,expected_qualification_sha256=a.qualification_sha256)
 if q.record.get('kind')!=KIND or set(q.record['source_members'])!=set(SOURCE_PATHS) or 'accepted' in q.record or 'literarily_accepted' in q.record:raise Conflict('unsupported source qualification scope')
 for name,rel in SOURCE_PATHS.items():
  meta=q.record['source_members'][name]
  if meta.get('path')!=rel or meta.get('role')!=('inherited-master-bytes' if name in MASTER_PATHS else 'source-bound-auxiliary'):raise Conflict('source qualification role/path differs')
 if a.qualified_source_files:
  payload=source_file_payload(source_repo,q.record,SOURCE_PATHS)
  transport_evidence='qualification-bound original members verified; original archive transport not checked'
 else:
  with QualifiedReader(a.qualified_archive,q,expected_archive=q.record['archive_sha256']) as reader:
   payload={n:reader.read(n) for n in q.record['source_members']}
  transport_evidence='original qualified archive transport and members verified'
 from initial_source_binding import create as create_initial_binding,auxiliary_basis
 initial_binding=create_initial_binding(source_repo,q.record,work_parent=work)
 source_basis={'current_source_bound_auxiliary_inputs':auxiliary_basis(),'initial_core_binding':initial_binding,'start':'corrected-source','inherited_qualification_sha256':q.sha256,
  'accepted_roots':q.record['accepted_root_sha256'],'accepted_source_dependency_set_sha256':digest(encode(q.record['observed_inputs']))}
 baseline=make_archive(work/'baseline.zip',a.work_id,source_basis,payload)
 new=dict(payload);new['manifest.json']=technical_manifest(payload,source_basis)
 candidate=make_archive(work/'candidate.zip',a.work_id,source_basis,new)
 validate(work/'candidate.zip',work/'baseline.zip')
 baseline_id=digest(encode({'work_id':a.work_id,'qualified_baseline':q.sha256,'content_id':baseline['content_id'],'archive_sha256':baseline['archive_sha256']}))
 mechanical=derive(work/'baseline.zip',work/'candidate.zip')
 if [m['member'] for m in mechanical['changed_members']]!=['manifest.json']:raise Conflict('unexpected non-metadata change')
 impact={'mechanical_scope_sha256':digest(encode(mechanical)),
  'semantic_scope_statement':'Technical manifest-only migration. Exactly eight content/reader/dictionary members stay byte-identical; no translation, source correction, original note, release position, style, or glossary decision changes. Independent technical P/C/A must verify provenance and metadata meaning, not grant new literary acceptance.',
  'unresolved':[]}
 subject={'work_id':a.work_id,'parent_binding_id':baseline_id,'parent_content_id':baseline['content_id'],'content_id':candidate['content_id'],'source_basis':source_basis,'impact':impact}
 dossier={'input_transport_verification':transport_evidence,'kind':'real-technical-metadata-review-input-v1','subject':subject,'baseline':baseline,'candidate':candidate,
  'inherited_baseline_binding_id':baseline_id,'inherited_baseline_binding':{'work_id':a.work_id,'content_id':baseline['content_id'],'manifest_sha256':baseline['manifest_sha256'],'archive_sha256':baseline['archive_sha256'],'verification_reference':'technical-qualification:'+q.sha256},
  'mechanical_scope':mechanical,'original_native_manifest':json.loads(payload['manifest.json']),
  'proposed_native_manifest':json.loads(new['manifest.json']),'literary_bytes_unchanged':True,
  'acceptance_state':'NOT REVIEWED; requires actual independent task originals and coordinator runtime observations',
  'source_scope':'existing accepted literary bytes; auxiliary dictionaries are only source-bound'}
 (work/'technical-review-input.json').write_bytes(encode(dossier))
 print(json.dumps({'review_input_sha256':filehash(work/'technical-review-input.json'),'baseline_id':baseline_id,'candidate_content_id':candidate['content_id'],'changed_members':['manifest.json'],'new_literary_acceptance':False}))
if __name__=='__main__':main()
