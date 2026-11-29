"""One status-bound session for all views; never promotes literary acceptance."""
import html
from common import *
class Artifact:
    def __init__(self,payload,descriptor,media='text'):
        self._payload=payload;self._descriptor=copy.deepcopy(descriptor);self.media=media
    @property
    def descriptor(self):return copy.deepcopy(self._descriptor)
    def preview_bytes(self):
        label=('INHERITED FROZEN ORIGINAL' if self._descriptor['status']['kind']=='imported-frozen-baseline' else 'UNACCEPTED DRAFT')+' - revision '+str(self._descriptor['revision'])
        if self.media=='html':
            page=self._payload.decode('utf-8');body=page.find('<body');pos=page.find('>',body)+1 if body>=0 else 0
            if pos<=0:raise Pending('HTML preview missing visible body')
            return (page[:pos]+'<aside role="alert">'+html.escape(label)+'</aside>'+page[pos:]).encode()
        return (label+'\n').encode()+self._payload
    def unsafe_raw_bytes(self):
        """Explicit research escape hatch: removes marking, not acceptance."""
        return self._payload
class Session:
    def __init__(self,store,inspect_candidate=False):
        self._store=store
        with store.lock():
            h,state,base,self._rows,self._terms,volumes=store._read()
            status=checked_status(h,state)
            if status['kind']!='imported-frozen-baseline' and not inspect_candidate:raise Pending('candidate is not accepted')
            self._plain=store.object_bytes(h['plain'])
        self._corrections=state.get('corrections',{})
        self._source_basis=state.get('source_basis',{})
        self._local_questions=state.get('local_questions',{})
        self._descriptor={'revision':h['revision'],'view_identity':status['view_identity'],'status':status,'baseline_object_identity':h['base'],'new_literary_acceptance':False}
    @property
    def descriptor(self):return copy.deepcopy(self._descriptor)
    def chapter(self,unit):
        payload=self._store.adapter.chapter(self._rows,unit)
        return Artifact(payload,self._descriptor,'html')
    def english(self):return Artifact(self._plain,self._descriptor)
    def glossary(self,name):return Artifact(self._terms[name],self._descriptor)
    def bilingual_lines(self):
        yield Artifact(b'',self._descriptor).preview_bytes()
        yield from self.unsafe_raw_bilingual_lines()
    def unsafe_raw_bilingual_lines(self):
        for row in self._rows.values():yield (enc(row)+'\n').encode()
    def note_lookup(self,origin,original=False):
        payload=self._store.adapter.note_lookup(self._rows,origin,original)
        return Artifact(payload,self._descriptor,'text' if original else 'html')
    def source_overlay(self):
        return {'descriptor':self.descriptor,'corrections':copy.deepcopy(self._corrections),'source_basis':copy.deepcopy(self._source_basis),'new_literary_acceptance':False}
    def accepted_install(self,*args,**kwargs):raise Pending('no accepted production installer')

    def native_preview(self):
        if not hasattr(self._store.adapter,'native_preview'):raise Pending('native preview unsupported')
        return Artifact(self._store.adapter.native_preview(self._rows),self._descriptor)

    def evidence(self,repo=None):
        from evidence_bridge import EvidenceBridge
        return EvidenceBridge(self,repo)

    def local_questions(self):
        return {'descriptor':self.descriptor,'questions':copy.deepcopy(self._local_questions),'new_literary_acceptance':False}

    def install_isolated(self,outlet,*,expected_edition,max_archive_bytes=40_000_000,failpoint=None):
        return outlet.publish(self,expected_edition=expected_edition,max_archive_bytes=max_archive_bytes,failpoint=failpoint)
