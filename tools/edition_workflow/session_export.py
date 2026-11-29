"""Export a Core/Session candidate against a pinned accepted parent.

No acceptance is created here. Raw literary bytes live only inside a clearly
unaccepted archive; removing preview markers is not an acceptance operation.
Independent review must bind the resulting exact content/source/question set.
"""
import json
import tempfile
import zipfile
from pathlib import Path
from version_outlet import Conflict,digest,encode,path,hexhash
from prepare_technical_case import make_archive,technical_manifest
from book_contract import validate

AUTH_MARKER='Adapted import has no authenticated literary acceptance'
DICTIONARIES=('entities.tsv','terms.tsv','aliases.tsv')
READERS=('read_master_chapter.py','master_note_text.py','translation_presentation.py')
BASE_MEMBERS={'immortal-defiance.en.txt','immortal-defiance.bilingual.jsonl','manifest.json',
              *('dictionary/'+n for n in DICTIONARIES),*('reader/'+n for n in READERS)}

def _descriptor(session):
 d=session.descriptor
 if not isinstance(d,dict) or not hexhash(d.get('view_identity')) or type(d.get('revision')) is not int or d['revision']<0 or d.get('new_literary_acceptance') is not False:
  raise Conflict('invalid immutable session descriptor')
 status=d.get('status');unknown=status.get('unknowns') if isinstance(status,dict) else None
 if not isinstance(unknown,list) or any(not isinstance(q,str) or not q.strip() for q in unknown):raise Conflict('invalid question state')
 if status.get('view_identity')!=d['view_identity']:raise Conflict('session status/view differs')
 return d

def _raw(session):
 result={'immortal-defiance.en.txt':session.english().unsafe_raw_bytes(),
         'immortal-defiance.bilingual.jsonl':b''.join(session.unsafe_raw_bilingual_lines())}
 for name in DICTIONARIES:result['dictionary/'+name]=session.glossary(name).unsafe_raw_bytes()
 if any(not isinstance(b,bytes) for b in result.values()):raise Conflict('raw session output must be bytes')
 return result

def export_candidate(outlet,expected_token,base_session,candidate_session,destination):
 """One mechanical full export. Does not invoke a whole-book acceptance checker.

 The caller owns review authority and the publish CAS. Parent/current drift is
 rejected; any resulting archive remains unaccepted and is never installed.
 """
 destination=path(destination)
 protected=[path(outlet.root)]
 for s in (base_session,candidate_session):
  store=getattr(s,'_store',None)
  for attr in ('root','repo'):
   value=getattr(store,attr,None)
   if value is not None:protected.append(path(value))
 if any(destination==r or destination.is_relative_to(r) for r in protected):raise Conflict('export destination overlaps source/store/outlet')
 if destination.exists():raise Conflict('new export path required')
 if not destination.parent.is_dir():raise Conflict('existing export parent required')
 base_d=_descriptor(base_session);new_d=_descriptor(candidate_session)
 if base_d.get('baseline_object_identity')!=new_d.get('baseline_object_identity') or not base_d.get('baseline_object_identity'):
  raise Conflict('candidate belongs to a different imported baseline')
 if new_d['revision']<base_d['revision']:raise Conflict('candidate predates base session')
 base_raw=_raw(base_session);new_raw=_raw(candidate_session)
 overlay=candidate_session.source_overlay()
 if not isinstance(overlay,dict) or encode(overlay.get('descriptor'))!=encode(new_d) or overlay.get('new_literary_acceptance') is not False:
  raise Conflict('source overlay does not bind candidate session')
 # Session flags are a historical capture, never the current publication state.
 overlay_bytes=encode({'kind':'captured-candidate-source-provenance-v1',
                       'captured_candidate_provenance':overlay,
                       'export_grants_acceptance':False})+b'\n'
 with outlet.open_current(expected_token=expected_token) as parent:
  if parent.token!=expected_token:raise Conflict('explicit accepted parent token required')
  members=set(parent.manifest['members'])
  if members not in (BASE_MEMBERS,BASE_MEMBERS|{'source-corrections.json'}):raise Conflict('parent is not the complete supported book contract')
  for name,raw in base_raw.items():
   if parent.read(name)!=raw:raise Conflict('base session is not byte-equivalent to accepted parent: '+name)
  parent_basis=parent.manifest['source_basis'];bound_view=parent_basis.get('candidate_source_view_identity')
  if bound_view is not None:
   if bound_view!=base_d['view_identity']:raise Conflict('base view differs from accepted parent source binding')
  else:
   initial=parent_basis.get('initial_core_binding')
   base_overlay=base_session.source_overlay()
   if not isinstance(base_overlay,dict) or encode(base_overlay.get('descriptor'))!=encode(base_d) or base_overlay.get('new_literary_acceptance') is not False:
    raise Conflict('initial source overlay does not bind base session')
   expected_initial={'view_identity':base_d['view_identity'],
                     'baseline_object_identity':base_d['baseline_object_identity'],
                     'source_overlay_sha256':digest(encode(base_overlay))}
   if initial!=expected_initial:raise Conflict('initial imported source is not mapped by accepted parent')
   if base_d['revision']!=0 or any(q!=AUTH_MARKER for q in base_d['status']['unknowns']):
    raise Conflict('only mapped initial import with no other unresolved questions may inherit byte equality')
  # Unknown strings have no scope/context identities. Do not subtract an old
  # identically worded question from a new candidate. Only the administrative
  # initial-import marker is resolved by this exact accepted-parent relation.
  questions=list(dict.fromkeys(q for q in new_d['status']['unknowns'] if q!=AUTH_MARKER))
  source_basis={'kind':'source-session-candidate-v1','export_state':'NOT ACCEPTED AT EXPORT','start':'corrected-source',
                'short_forward':'immutable original -> approved anchored corrections -> corrected source',
                'parent_content_id':parent.binding.content_id,
                'parent_source_basis_sha256':digest(encode(parent_basis)),
                'base_source_view_identity':base_d['view_identity'],
                'candidate_source_view_identity':new_d['view_identity'],
                'source_overlay_sha256':digest(overlay_bytes),
                'questions_requiring_independent_resolution':questions,
                'export_grants_acceptance':False}
  payload=dict(new_raw)
  for name in READERS:payload['reader/'+name]=parent.read('reader/'+name)
  native_parent=parent.read('manifest.json');payload['manifest.json']=native_parent
  payload['source-corrections.json']=overlay_bytes
  native=json.loads(technical_manifest(payload,source_basis))
  native['purpose']='candidate content/source identity requiring independent review; not acceptance'
  native['scope']='changed content candidate; requires independent review'
  native.pop('new_literary_acceptance',None)
  native['export_grants_acceptance']=False
  native['acceptance_authority']='external reviewed binding'
  native['questions_requiring_independent_resolution']=questions
  payload['manifest.json']=encode(native)
  exported=make_archive(destination,parent.binding.work_id,source_basis,payload)
  # Validate against the native manifest bytes read from the SAME parent handle.
  # Do not reopen a mutable source path to obtain the expected parent metadata.
  with tempfile.TemporaryDirectory(prefix='candidate-contract-',dir=destination.parent) as td:
   original=Path(td)/'parent-metadata.zip'
   with zipfile.ZipFile(original,'w') as z:z.writestr('manifest.json',native_parent)
   validate(destination,original)
  if _descriptor(base_session)!=base_d or _descriptor(candidate_session)!=new_d:raise Conflict('session descriptor changed during export')
  if outlet.current_token()!=expected_token:raise Conflict('accepted parent advanced during export; rebase and review again')
  return {'kind':'unaccepted-session-export-v1','status':'NOT ACCEPTED; independent review and publication authorization still required',
          'archive':str(destination),'parent_activation_token':expected_token,'parent_binding_id':parent.binding_id,
          'parent_content_id':parent.binding.content_id,'work_id':parent.binding.work_id,**exported,
          'source_basis':source_basis,'questions_requiring_independent_resolution':questions,
          'export_grants_acceptance':False}
