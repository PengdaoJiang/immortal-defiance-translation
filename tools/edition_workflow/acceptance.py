"""Bind independently observed review originals to one exact content change.

Identity trust comes from an OUT-OF-BAND PINNED coordinator observation index,
created from actual runtime task admissions/completions, not receipt strings.
This offline module cannot authenticate invented runtime facts. Test indexes are
synthetic and MUST NOT be installed as real work authorities. No default policy,
self-signed accepted flag, or implicit literary judgment is provided.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import zipfile
import tempfile
import shutil
from version_outlet import AcceptedBinding, Conflict, digest, encode, filehash, path, manifest

ROLES=('producer','counter_reviewer','adjudicator')

@dataclass(frozen=True)
class ObservedReviewAuthority:
    index: Path
    expected_sha256: str
    def read(self):
        raw=path(self.index).read_bytes()
        if digest(raw)!=self.expected_sha256:raise Conflict('runtime observation authority changed')
        d=json.loads(raw)
        if d.get('kind')!='coordinator-observed-review-runtime-v1':raise Conflict('unsupported observation authority')
        if not d.get('work_id') or not d.get('authority_id') or not isinstance(d.get('observations'),dict):raise Conflict('incomplete authority')
        if d.get('review_scope') not in ('technical-metadata-only','content-change','synthetic-content-test'):raise Conflict('explicit review authority scope required')
        if d['review_scope']=='synthetic-content-test' and not d['work_id'].startswith('synthetic-'):raise Conflict('test authority cannot apply to real work')
        return raw,d


def _scope_guard(scope,mechanical,current_scope,work_id):
    allowed={'technical-metadata-only':{'technical-metadata-only'},
             'content-change':{'technical-metadata-only','content-change'},
             'synthetic-content-test':{'synthetic-content-test'}}
    if scope not in allowed.get(current_scope,set()):raise Conflict('record scope not authorized by current trust root')
    if scope=='synthetic-content-test' and not work_id.startswith('synthetic-'):raise Conflict('synthetic authority cannot accept real work')
    if scope=='technical-metadata-only':
        if ([x['member'] for x in mechanical['changed_members']]!=['manifest.json'] or encode(mechanical['before_source_basis'])!=encode(mechanical['after_source_basis'])):
            raise Conflict('technical-only authority cannot accept literary/source/auxiliary changes')


def _review_chain(subject, originals, authority):
    if len(originals)!=3:raise Conflict('three independent original reviews required')
    impact=subject.get('impact',{});basis=subject.get('source_basis',{})
    if not isinstance(impact,dict) or impact.get('unresolved')!=[] or not impact.get('semantic_scope_statement') or not impact.get('mechanical_scope_sha256'):raise Conflict('reviewed impact is unresolved or missing')
    questions=basis.get('questions_requiring_independent_resolution',[])
    if not isinstance(questions,list) or any(not isinstance(q,str) or not q for q in questions) or len(set(questions))!=len(questions):raise Conflict('invalid unresolved source question inventory')
    resolutions=impact.get('resolved_source_questions',{})
    if not isinstance(resolutions,dict) or set(resolutions)!={digest(q.encode('utf-8')) for q in questions} or any(not isinstance(v,str) or not v.strip() for v in resolutions.values()):raise Conflict('source questions lack exact independently reviewed resolutions')

    _,index=authority.read();tasks=set();events=set();previous=None
    if subject['work_id']!=index['work_id']:raise Conflict('wrong review authority work')
    for role,raw in zip(ROLES,originals):
        identity=digest(raw);w=index['observations'].get(identity)
        # The witness is pinned by the caller's TRUSTED coordinator policy, not
        # inferred from identifiers appearing in an uploaded review document.
        if not isinstance(w,dict) or w.get('role')!=role or w.get('artifact_sha256')!=identity:
            raise Conflict('review original lacks trusted runtime observation')
        if w.get('completion')!='completed' or w.get('context_mode')!='fresh-independent':
            raise Conflict('task completion/independent input context unobserved')
        task=w.get('task_id');event=w.get('completion_observation_sha256')
        if not isinstance(task,str) or not task or task in tasks or not isinstance(event,str) or len(event)!=64 or any(c not in '0123456789abcdef' for c in event) or event in events:
            raise Conflict('review tasks/events are not distinct')
        tasks.add(task);events.add(event)
        d=json.loads(raw)
        if set(d)!={'kind','role','task_id','subject','review_of_sha256','verdict','unresolved','rationale'} or d['kind']!='content-change-review-v1':
            raise Conflict('review schema differs')
        if d['role']!=role or d['task_id']!=task or encode(d['subject'])!=encode(subject) or d['review_of_sha256']!=previous:
            raise Conflict('review subject/chain identity differs')
        expected=('proposed' if role=='producer' else 'approved' if role=='counter_reviewer' else 'accepted')
        if d['verdict']!=expected or d['unresolved']!=[] or not isinstance(d['rationale'],str) or not d['rationale'].strip():
            raise Conflict('review did not resolve and accept this exact change')
        previous=identity
    return index['authority_id']


class ReviewedRegistry:
    """Append-only small binding records; no arbitrary acceptance flag API.

    Baselines are exact identifiers externally inherited from a genuine trusted
    migration, not created by this class. Decisions are supplied as originals;
    their identities must already exist in the pinned runtime observation index.
    Every resolve rechecks three small originals against that trust root. No
    whole-book verification is placed in this read hot path.
    """
    def __init__(self,root,authority):
        self.root=path(root)
        if not self.root.is_dir():raise Conflict('registry directory missing')
        self.authority=authority
        _,d=authority.read();self.work_id=d['work_id']
    @classmethod
    def create(cls,root,authority):
        authority.read();path(root).mkdir(exist_ok=False);return cls(root,authority)
    def _baseline(self,identity):
        _,d=self.authority.read();b=d.get('inherited_baselines',{}).get(identity)
        if not b:return None
        if b.get('work_id')!=self.work_id or not b.get('verification_reference'):
            raise Conflict('invalid inherited baseline trust')
        return b
    def _parent_content(self,identity):
        b=self._baseline(identity)
        return b['content_id'] if b is not None else self.resolve(identity).content_id
    def register(self,archive,*,parent_binding_id,parent_archive,review_originals,impact):
        """Register only after actual observed P/C/A originals exist.

        impact is the explicitly reviewed scope/semantic coverage statement. It
        is bound in every review, not claimed mechanically complete by this API.
        The workflow adapter must derive mechanical changed rows/dependencies.
        """
        archive=path(archive);parent_archive=path(parent_archive)
        # Capture each transport once. All verification consumers below receive
        # these private snapshots, never paths that an external writer can swap.
        # The final source-path hashes are drift detection, not the trust anchor.
        with tempfile.TemporaryDirectory(prefix='acceptance-input-') as td:
            captured=[]
            for source,name in ((archive,'candidate.zip'),(parent_archive,'parent.zip')):
                target=Path(td)/name
                with source.open('rb') as src,target.open('xb') as dst:
                    shutil.copyfileobj(src,dst)
                captured.append((source,target,filehash(target)))
            return self._register_snapshot(captured[0][1],parent_binding_id=parent_binding_id,
                parent_archive=captured[1][1],review_originals=review_originals,
                impact=impact,source_captures=captured)

    def _register_snapshot(self,archive,*,parent_binding_id,parent_archive,
                           review_originals,impact,source_captures):
        _,authority_before=self.authority.read()
        raw_originals=[path(p).read_bytes() for p in review_originals]
        archive_sha=filehash(archive)
        parent_binding=self.resolve(parent_binding_id)
        if filehash(parent_archive)!=parent_binding.archive_sha256:raise Conflict('parent archive differs from accepted binding')
        with zipfile.ZipFile(parent_archive) as parent_zip:manifest(parent_zip,parent_binding)
        from change_scope import derive
        mechanical_scope=derive(parent_archive,archive)
        if self.work_id=='immortal-defiance':
            from book_contract import validate
            validate(archive,parent_archive)
        if impact.get('mechanical_scope_sha256')!=digest(encode(mechanical_scope)):raise Conflict('mechanical impact scope differs')
        _scope_guard(authority_before['review_scope'],mechanical_scope,authority_before['review_scope'],self.work_id)
        with zipfile.ZipFile(archive) as z:
            raw=z.read('MANIFEST.json');d=json.loads(raw);content=digest(raw)
            parent_content=self._parent_content(parent_binding_id)
            if content==parent_content:raise Conflict('no-change migration needs no new review')
            # Reuse complete archive structural validation, then hash all payloads
            # once at acceptance/publication time, never each ordinary read.
            probe=AcceptedBinding(self.work_id,content,content,archive_sha,'validation-only',parent_content)
            m=manifest(z,probe)
            for name,meta in m['members'].items():
                data=z.read(name)
                if len(data)!=meta['bytes'] or digest(data)!=meta['sha256']:raise Conflict('candidate member differs')
                offset=0
                for chunk in meta['chunks']:
                    if digest(data[offset:offset+chunk['bytes']])!=chunk['sha256']:raise Conflict('candidate chunk differs')
                    offset+=chunk['bytes']
            if not isinstance(impact,dict) or not impact.get('mechanical_scope_sha256') or impact.get('unresolved')!=[] or not impact.get('semantic_scope_statement'):
                raise Conflict('explicit reviewed impact scope required')
            subject={'work_id':self.work_id,'parent_binding_id':parent_binding_id,'parent_content_id':parent_content,'content_id':content,
                     'source_basis':m['source_basis'],'impact':impact}
            authority_id=_review_chain(subject,raw_originals,self.authority)
        if (any(filehash(source)!=expected or filehash(snapshot)!=expected
                for source,snapshot,expected in source_captures)
                or self.authority.read()[1]!=authority_before):
            raise Conflict('candidate/parent/authority changed')
        record={'kind':'observed-independent-change-binding-v1','subject':subject,'parent_binding_id':parent_binding_id,
                'manifest_sha256':content,'archive_sha256':archive_sha,'acceptance_root_id':authority_id,
                'authority_index_sha256':self.authority.expected_sha256,'review_scope':authority_before['review_scope'],
                'mechanical_scope':mechanical_scope}
        # Preserve original receipt bytes, not a JSON reserialization of evidence.
        record['review_bytes_hex']=[x.hex() for x in raw_originals]
        blob=encode(record);identity=digest(blob);dest=self.root/(identity+'.json')
        if dest.exists():
            if dest.read_bytes()!=blob:raise Conflict('immutable binding collision')
        else:
            with dest.open('xb') as f:f.write(blob)
        self.resolve(identity)
        return identity
    def resolve(self,identity):
        baseline=self._baseline(identity)
        if baseline is not None:
            return AcceptedBinding(self.work_id,baseline['content_id'],baseline['manifest_sha256'],baseline['archive_sha256'],baseline['verification_reference'],None)
        if not isinstance(identity,str) or len(identity)!=64 or any(c not in '0123456789abcdef' for c in identity):raise Conflict('explicit registered binding digest required')
        raw=path(self.root/(identity+'.json')).read_bytes()
        if digest(raw)!=identity:raise Conflict('binding record changed')
        d=json.loads(raw)
        if d.get('kind')!='observed-independent-change-binding-v1':raise Conflict('binding authority differs')
        # The current pinned observation index may append newly observed reviews.
        # Historical index hash is provenance; existing originals must still be
        # authenticated by the current stable authority and retained witnesses.
        if digest(encode(d['mechanical_scope']))!=d['subject']['impact']['mechanical_scope_sha256']:raise Conflict('stored impact scope differs')
        _scope_guard(d['review_scope'],d['mechanical_scope'],self.authority.read()[1]['review_scope'],self.work_id)
        originals=[bytes.fromhex(x) for x in d['review_bytes_hex']]
        root=_review_chain(d['subject'],originals,self.authority)
        if root!=d['acceptance_root_id'] or d['subject']['content_id']!=d['manifest_sha256'] or d['subject'].get('parent_binding_id')!=d['parent_binding_id']:
            raise Conflict('binding content/root differs')
        # A receipt cannot change its declared parent after being observed.
        parent=self._baseline(d['parent_binding_id'])
        if parent is None:
            parent_id=d['parent_binding_id']
            if not isinstance(parent_id,str) or len(parent_id)!=64 or any(c not in '0123456789abcdef' for c in parent_id):raise Conflict('invalid parent digest')
            parent_raw=path(self.root/(parent_id+'.json')).read_bytes()
            if digest(parent_raw)!=parent_id:raise Conflict('parent record differs')
            parent_record=json.loads(parent_raw)
            if parent_record.get('kind')!='observed-independent-change-binding-v1':raise Conflict('parent is not an accepted record')
            if digest(encode(parent_record['mechanical_scope']))!=parent_record['subject']['impact']['mechanical_scope_sha256']:raise Conflict('parent scope differs')
            _scope_guard(parent_record['review_scope'],parent_record['mechanical_scope'],self.authority.read()[1]['review_scope'],self.work_id)
            parent_reviews=[bytes.fromhex(x) for x in parent_record['review_bytes_hex']]
            parent_root=_review_chain(parent_record['subject'],parent_reviews,self.authority)
            if (parent_record['subject']['work_id']!=self.work_id or parent_root!=parent_record['acceptance_root_id'] or parent_record['subject']['content_id']!=parent_record['manifest_sha256'] or parent_record['subject'].get('parent_binding_id')!=parent_record['parent_binding_id']):raise Conflict('parent authority differs')
            parent_content=parent_record['subject']['content_id']
        else:parent_content=parent['content_id']
        if parent_content!=d['subject']['parent_content_id']:raise Conflict('parent binding differs')
        return AcceptedBinding(self.work_id,d['subject']['content_id'],d['manifest_sha256'],d['archive_sha256'],root,parent_content)
