"""Main input: corrected source. Raw + approved patches are its short forward extension.
Existing domain translations are explicitly reused, never derived from a master file.
"""
from book_adapter import BookAdapter
from common import *
class SourceBookAdapter(BookAdapter):
    identity='immortal-defiance-corrected-source-v1'
    inherits_frozen_original=False
    def __init__(self,repo):
        super().__init__(repo)
    def _load_pipeline(self):
        import novel_pipeline as p
        if p.ROOT.resolve()!=self.repo.resolve():raise Conflict('parser belongs to another checkout')
        self.pipeline=p
    def load_source(self):
        if not hasattr(self,'pipeline'):self._load_pipeline()
        p=self.pipeline;c=p.load_config()
        raw,text,lines,stats=p.read_and_validate_baseline(c)
        records,log=p.apply_patches(lines,c)
        self.corpus=p.segment_corpus(records,lines,c)
        self.critical_sha256=p.sha256_bytes(('\r\n'.join(r.text for r in records)+'\r\n').encode())
        ledger_raw=(self.repo/c['patches_path']).read_bytes();ledger=json.loads(ledger_raw)
        self.source_basis=dict(main_start='corrected-source',endpoint='candidate-master',baseline_path=c['source_path'],baseline_sha256=sha(raw),critical_sha256=self.critical_sha256,patch_ledger_path=c['patches_path'],patch_ledger_sha256=sha(ledger_raw),applied_patches=[x['patch_id'] for x in ledger['patches'] if x['status']=='approved'],translation_mode='existing-domain-target-reuse-not-new-translation',short_forward='immutable baseline -> approved anchored corrections -> corrected source',new_literary_acceptance=False)
        self.initial_corrections={}
        items=[(x.paragraph_id,x.zh_diplomatic,x.zh_critical,x.source_line,x.patch_ids) for x in self.corpus.paragraphs+self.corpus.paratext_paragraphs]
        items += [(x.source_unit_id,x.heading_diplomatic,x.heading_critical,x.source_line_start,x.patch_ids) for x in self.corpus.units]
        items += [(x.volume_id+'-H',x.heading_diplomatic,x.heading_critical,x.source_line,x.patch_ids) for x in self.corpus.volumes]
        for sid,before,after,line,patches in items:
            if before!=after:self.initial_corrections[sid]=dict(before=before,after=after,baseline=before,source_line=line,patch_ids=patches)
        return self.corpus
    def source_work_items(self):
        """Source-only work inventory; reads neither target translations nor master."""
        if not hasattr(self,'corpus'):self.load_source()
        return [dict(source_id=x.paragraph_id,unit=x.source_unit_id,zh_critical=x.zh_critical) for x in self.corpus.paragraphs]
    @staticmethod
    def require_complete_source_coverage(rows,expected):
        seen=set()
        for row in rows:
            ids=row['source_ids']
            if len(ids)!=len(set(ids)):raise Conflict('duplicate source in target')
            if len(ids)!=len(row['zh_critical']):raise Conflict('source text alignment length differs')
            for sid,zh in zip(ids,row['zh_critical']):
                if sid not in expected or expected[sid]!=zh:raise Conflict('target source projection drift')
                if sid in seen:raise Conflict('source covered by multiple targets')
                seen.add(sid)
        if seen!=set(expected):raise Pending('untranslated source remains; no complete master')
    @staticmethod
    def require_target_basis(document, identity, digest, *, metadata=False):
        field='source_metadata_sha256' if metadata else 'source_critical_sha256'
        if not metadata and document.get('source_unit_id')!=identity:
            raise Conflict('target unit identity differs: '+identity)
        if document.get(field)!=digest:
            raise Pending('source basis changed; literary re-evaluation required: '+identity)

    def render_reused_targets(self):
        # Scope the existing renderer's domain-target loader to this call. Do not
        # mutate the shared pipeline module or read the targets twice: the exact
        # document whose basis is checked is the document rendered.
        from types import FunctionType
        p=self.pipeline
        units={u.source_unit_id:u for u in self.corpus.units}
        metadata=p.build_metadata_source(self.corpus)
        def bound_load(path):
            d=p.load_json(path)
            if path==p.METADATA_TRANSLATION_PATH:
                self.require_target_basis(d,'metadata',metadata['source_metadata_sha256'],metadata=True)
            elif path.parent==p.TRANSLATION_DIR:
                sid=path.stem
                if sid not in units:raise Conflict('unexpected target unit')
                self.require_target_basis(d,sid,units[sid].critical_sha256)
            return d
        original=p.build_expected_master_artifacts
        renderer=FunctionType(original.__code__,{**original.__globals__,'load_json':bound_load},original.__name__,original.__defaults__,original.__closure__)
        renderer.__kwdefaults__=original.__kwdefaults__
        return renderer(self.corpus,critical_sha256=self.critical_sha256,translation_snapshot='source-first-reuse-unaccepted',artifact_dir='translation/en/master')

    def load_project(self):
        if not hasattr(self,'corpus'):self.load_source()
        p=self.pipeline
        # Book-specific renderer only, no milestone admission/review gates.
        artifacts=self.render_reused_targets()
        raw=artifacts['translation/en/master/immortal-defiance.bilingual.jsonl'];rows=[json.loads(x) for x in raw.splitlines()]
        expected={x.paragraph_id:x.zh_critical for x in self.corpus.paragraphs}
        expected.update({x.source_unit_id:x.heading_critical for x in self.corpus.units})
        expected.update({x['source_id']:x['zh_critical'] for x in p.build_metadata_source(self.corpus)['items']})
        self.require_complete_source_coverage(rows,expected)
        terms={n:(self.repo/'data/termbase'/n).read_bytes() for n in ('entities.tsv','terms.tsv','aliases.tsv')}
        volumes={u.source_unit_id:u.volume_id for u in self.corpus.units}
        return raw,rows,terms,volumes,artifacts['translation/en/master/immortal-defiance.en.txt']

