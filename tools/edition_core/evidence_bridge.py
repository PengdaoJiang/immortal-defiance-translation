"""On-demand current-view lexical evidence, never completeness or acceptance."""
from common import *
class EvidenceBridge:
    def __init__(self,session,repo=None):
        self.session=session;self.descriptor=session.descriptor
        self.locator=None
        if repo is not None:
            if session._store.adapter.identity!='immortal-defiance-frozen-normalized-v1' or session._store.repo is None or Path(repo).resolve()!=session._store.repo.resolve():raise Pending('domain locator is supported only for this session project adapter')
            from evidence_locator import EvidenceLocator
            self.locator=EvidenceLocator(repo,session)
    def query(self,owner,limit=12):
        if self.locator is None:raise Pending('project has no domain evidence locator')
        packet=self.locator.query(owner,limit=min(max(int(limit),0),12))
        return {'view':copy.deepcopy(self.descriptor),'coverage':'unknown','confirmed_uses':[],
                'candidates':packet,'interpretive_relations':[],
                'unknowns':packet['unknowns']+['Domain research tables are external context, not atomically bound current facts.','Lexical samples and interpretations do not establish semantic completeness.']}
    def adjudicate_use(self,*,row_id,before_sha256,sense,decision_basis,relation='confirmed-use'):
        if relation not in ('confirmed-use','interpretive-relation'):raise Pending('explicit semantic relation type required')
        row=self.session._rows.get(row_id)
        if row is None or rowsha(row)!=before_sha256:raise Conflict('stale evidence row')
        if not isinstance(sense,str) or not sense.strip() or not isinstance(decision_basis,str) or not decision_basis.strip():raise Pending('specific semantic decision and basis required')
        # A caller-supplied judgment, not authenticated independent acceptance.
        return dict(id=row_id,before_sha256=before_sha256,sense=sense,decision_basis=decision_basis,relation=relation,view_identity=self.descriptor['view_identity'],authority='caller-supplied judgment; not new literary acceptance')
    def glossary_change(self,*,file,key,after,confirmed_uses,basis):
        if not confirmed_uses:raise Pending('empty judgment list is not proven zero coverage')
        ids=[];uses=[]
        for u in confirmed_uses:
            if u.get('relation')!='confirmed-use' or u.get('view_identity')!=self.descriptor['view_identity']:raise Pending('candidate/interpretation/stale claim cannot become a confirmed use')
            checked=self.adjudicate_use(row_id=u['id'],before_sha256=u['before_sha256'],sense=u['sense'],decision_basis=u['decision_basis'])
            if checked['id'] in ids:raise Conflict('duplicate confirmed row')
            ids.append(checked['id']);uses.append(checked)
        rows=tsv_rows(self.session._terms[file]);column=next(iter(rows[0]));found=[r for r in rows if r[column]==key]
        if len(found)!=1:raise Conflict('dictionary owner not unique')
        return dict(file=file,key=key,before=found[0],after=copy.deepcopy(after),coverage=dict(status='confirmed-subset',basis=basis,ids=ids,confirmed_uses=uses,view_identity=self.descriptor['view_identity']))
    def plan(self,*,patches,reviewed,decision,glossary_changes=()):
        return dict(expected_revision=self.descriptor['revision'],experiment=True,unknowns=['Confirmed subset only; semantic recall, omitted uses and all-project completeness remain unknown.'],decision=decision,patches=copy.deepcopy(patches),reviewed=dict(reviewed),glossary_changes=copy.deepcopy(glossary_changes))
