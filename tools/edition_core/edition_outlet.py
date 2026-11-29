"""One replaceable complete edition archive. Isolated draft installation only."""
import os,json,uuid,zipfile,hashlib,re
from pathlib import Path
from common import Conflict,Pending,enc
from process_lock import locked,Busy
KIND='isolated-complete-edition-v1'
class LimitedFile:
    def __init__(self,f,limit):self.f=f;self.limit=limit;self.high=0
    def write(self,data):
        end=self.f.tell()+len(data)
        if max(self.high,end)>self.limit:raise Pending('edition staging byte budget exhausted; current unchanged')
        n=self.f.write(data);self.high=max(self.high,self.f.tell());return n
    def __getattr__(self,k):return getattr(self.f,k)
class EditionOutlet:
    def __init__(self,path):
        self.root=Path(path)
        marker=self.root/'OUTLET.json'
        if not marker.is_file() or json.loads(marker.read_text(encoding='utf-8')).get('kind')!=KIND:raise Conflict('not an initialized isolated edition outlet')
    @classmethod
    def create(cls,path):
        root=Path(path)
        if root.exists():raise Conflict('outlet creation requires a new directory')
        root.mkdir(parents=True)
        (root/'OUTLET.json').write_text(enc({'kind':KIND,'reserved':['CURRENT.edition.zip','PREPARING.zip','WRITE.lock'],'scope':'isolated unaccepted outputs; no production acceptance'}),encoding='utf-8')
        (root/'README.txt').write_text('Open CURRENT.edition.zip for the complete installed reading edition. All members belong to one revision. This outlet is an isolated unaccepted experiment, not a production accepted master. Original notes are preserved in the bilingual master; corrections are in source-corrections.json. Use EditionOutlet.read for status-aware inspection. Do not repoint legacy accepted paths here.\n',encoding='utf-8')
        return cls(root)
    @staticmethod
    def _manifest(z):
        try:
            d=json.loads(z.read('EDITION.json'));view=d['source_view'];status=view['status'];members=d['members']
            if d.get('kind')!=KIND or d.get('literarily_accepted') is not False or not re.fullmatch('[0-9a-f]{32}',d.get('edition_id','')):raise ValueError('invalid edition identity/status')
            if status.get('kind') not in ('imported-frozen-baseline','candidate','experiment') or not isinstance(status.get('unknowns'),list) or view.get('new_literary_acceptance') is not False:raise ValueError('invalid source status')
            if not isinstance(view.get('baseline_object_identity'),str) or not view['baseline_object_identity']:raise ValueError('baseline identity missing')
            if not re.fullmatch('[0-9a-f]{64}',view.get('view_identity','')) or status.get('view_identity')!=view['view_identity'] or type(view.get('revision')) is not int or view['revision']<0:raise ValueError('source view identity missing')
            if status['kind']!='imported-frozen-baseline' and status.get('literarily_accepted') is not False:raise ValueError('candidate accepted claim')
            dictionaries=d.get('dictionary_files')
            if not isinstance(dictionaries,list) or not dictionaries or any(not isinstance(n,str) for n in dictionaries) or len(dictionaries)!=len(set(dictionaries)):raise ValueError('dictionary set missing')
            if type(d.get('record_count')) is not int or d['record_count']<1:raise ValueError('record count missing')
            if status['kind']=='imported-frozen-baseline' and (status.get('literarily_accepted')!='inherited-not-newly-adjudicated' or view['revision']!=0 or status['unknowns']):raise ValueError('invalid inherited original status')
            required={'UNACCEPTED/master.en.txt','UNACCEPTED/master.bilingual.jsonl','UNACCEPTED/source-corrections.json','UNACCEPTED/READ-ME.txt'}
            if not isinstance(members,dict) or not required<=set(members):raise ValueError('missing complete edition members')
            for name,meta in members.items():
                if name not in required and (not name.startswith('UNACCEPTED/dictionary/') or '/' in name[len('UNACCEPTED/dictionary/'):] or '\\' in name or not name.endswith('.tsv')):raise ValueError('invalid member path')
                if type(meta.get('bytes')) is not int or meta['bytes']<0 or not re.fullmatch('[0-9a-f]{64}',meta.get('sha256','')):raise ValueError('invalid member digest/length')
            if {n for n in members if n.startswith('UNACCEPTED/dictionary/')}!={'UNACCEPTED/dictionary/'+n for n in dictionaries}:raise ValueError('dictionary member set mismatch')
            chunks=d.get('bilingual_chunks')
            if chunks is not None:
                offset=d.get('bilingual_marker_bytes')
                if type(offset) is not int or offset<1 or not isinstance(chunks,list) or not chunks:raise ValueError('invalid bilingual chunks')
                count=0;units=set()
                for c in chunks:
                    if not isinstance(c,dict) or not isinstance(c.get('unit'),str) or type(c.get('offset')) is not int or c['offset']!=offset or type(c.get('bytes')) is not int or c['bytes']<1 or type(c.get('records')) is not int or c['records']<1 or not re.fullmatch('[0-9a-f]{64}',c.get('sha256','')):raise ValueError('invalid bilingual chunk')
                    if c['unit'] in units:raise ValueError('noncontiguous repeated unit')
                    units.add(c['unit']);offset+=c['bytes'];count+=c['records']
                if offset!=members['UNACCEPTED/master.bilingual.jsonl']['bytes'] or count!=d['record_count']:raise ValueError('bilingual chunk coverage differs')
            names=z.namelist()
            if len(names)!=len(set(names)) or set(names)!=set(members)|{'EDITION.json'}:raise ValueError('missing/duplicate/extra archive members')
            if any(z.getinfo(n).file_size!=m['bytes'] for n,m in members.items()):raise ValueError('member length differs')
            return d
        except (ValueError,KeyError,TypeError,zipfile.BadZipFile) as ex:raise Conflict('invalid edition descriptor or archive structure') from ex
    def descriptor(self):
        p=self.root/'CURRENT.edition.zip'
        if not p.exists():return None
        with zipfile.ZipFile(p) as z:return self._manifest(z)
    def publish(self,session,*,expected_edition,max_archive_bytes=40_000_000,failpoint=None):
        # A single destination writer; source Core lock is not held during export.
        # Readers can keep opening old complete archive until the one replace.
        try:
            with locked(self.root/'WRITE.lock'):
                current=self.descriptor();actual=current['edition_id'] if current else None
                if actual!=expected_edition:raise Conflict('installed edition changed; refresh before retry')
                stage=self.root/'PREPARING.zip'
                if stage.exists():raise Conflict('unfinished stage exists; explicit recover first')
                identity=uuid.uuid4().hex;members={};descriptor={'kind':KIND,'edition_id':identity,'source_view':session.descriptor,'literarily_accepted':False,'scope':'complete isolated draft edition, not formal production','dictionary_files':sorted(session._terms),'record_count':len(session._rows),'members':members}
                try:
                    with stage.open('xb') as f:
                        limited=LimitedFile(f,int(max_archive_bytes))
                        with zipfile.ZipFile(limited,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
                            def put(name,chunks):
                                digest=hashlib.sha256();size=0
                                with z.open(name,'w',force_zip64=True) as out:
                                    for block in chunks:
                                        out.write(block);digest.update(block);size+=len(block)
                                members[name]={'bytes':size,'sha256':digest.hexdigest()}
                            put('UNACCEPTED/master.en.txt',[session.english().preview_bytes()])
                            def indexed_bilingual():
                                lines=iter(session.bilingual_lines());marker=next(lines)
                                descriptor['bilingual_marker_bytes']=len(marker)
                                descriptor['bilingual_chunks']=[]
                                offset=len(marker);chunk=None;digest=None
                                yield marker
                                for row,line in zip(session._rows.values(),lines):
                                    target=row['target_segment_id'];unit=target[:9] if target.startswith('SU-') else 'metadata'
                                    if chunk is None or chunk['unit']!=unit:
                                        if chunk is not None:
                                            chunk['sha256']=digest.hexdigest();descriptor['bilingual_chunks'].append(chunk)
                                        chunk=dict(unit=unit,offset=offset,bytes=0,records=0);digest=hashlib.sha256()
                                    digest.update(line);chunk['bytes']+=len(line);chunk['records']+=1;offset+=len(line)
                                    yield line
                                if chunk is not None:
                                    chunk['sha256']=digest.hexdigest();descriptor['bilingual_chunks'].append(chunk)
                            put('UNACCEPTED/master.bilingual.jsonl',indexed_bilingual())
                            for name in session._terms:
                                if Path(name).name!=name or '/' in name or '\\' in name:raise Conflict('invalid dictionary member name')
                                put('UNACCEPTED/dictionary/'+name,[session.glossary(name).preview_bytes()])
                            put('UNACCEPTED/source-corrections.json',[(enc(session.source_overlay())+'\n').encode()])
                            put('UNACCEPTED/READ-ME.txt',[b'UNACCEPTED DRAFT. Full English, complete bilingual rows including all original and reader-note fields, dictionary tables and source correction overlay are captured from one source view. Text/TSV/JSONL begin with visible draft markers; they are not legacy native inputs. No formal acceptance is granted.\n'])
                            z.writestr('EDITION.json',enc(descriptor).encode())
                        f.flush();os.fsync(f.fileno())
                    # Small manifest/central-directory check, not a full content rescan.
                    with zipfile.ZipFile(stage) as check:self._manifest(check)
                    if failpoint=='before':raise RuntimeError('injected before edition replacement')
                    try:os.replace(stage,self.root/'CURRENT.edition.zip')
                    except PermissionError as ex:raise Conflict('destination replacement denied (possibly an open reader); close reader, explicitly recover stage, then retry with current expected edition') from ex
                    if failpoint=='after':raise RuntimeError('injected after edition replacement; inspect current before retry')
                    return descriptor
                except BaseException:
                    # Preserve stage for explicit recovery; never remove active writer files.
                    raise
        except Busy as ex:raise Conflict('another edition writer is active') from ex
    def restore_archive(self, archive, *, expected_edition, max_archive_bytes=40_000_000, failpoint=None):
        """Explicit isolated rollback; validates one supplied complete checkpoint.

        No accepted-path writes and no automatic retention. Caller keeps its
        chosen checkpoint. Existing CURRENT is replaced only under expected-ID
        CAS and the same destination lock used for forward publication.
        """
        archive=Path(archive)
        if archive.resolve() in {(self.root/'CURRENT.edition.zip').resolve(),(self.root/'PREPARING.zip').resolve()}:
            raise Conflict('restore requires a separate explicit checkpoint')
        try:
            with locked(self.root/'WRITE.lock'):
                current=self.descriptor();actual=current['edition_id'] if current else None
                if actual!=expected_edition:raise Conflict('installed edition changed; refresh before rollback')
                stage=self.root/'PREPARING.zip'
                if stage.exists():raise Conflict('unfinished stage exists; explicit recover first')
                with archive.open('rb') as src,stage.open('xb') as dst:
                    written=0
                    while block:=src.read(1024*1024):
                        written+=len(block)
                        if written>max_archive_bytes:raise Pending('restore staging byte budget exhausted; current unchanged')
                        dst.write(block)
                    dst.flush();os.fsync(dst.fileno())
                # Recovery-specific validation, not the publication hot path.
                with zipfile.ZipFile(stage) as z:
                    descriptor=self._manifest(z)
                    if current and descriptor['source_view'].get('baseline_object_identity')!=current['source_view'].get('baseline_object_identity'):
                        raise Conflict('rollback checkpoint belongs to a different source baseline')
                    for name,meta in descriptor['members'].items():
                        digest=hashlib.sha256();size=0
                        with z.open(name) as source:
                            while block:=source.read(1024*1024):
                                digest.update(block);size+=len(block)
                        if size!=meta['bytes'] or digest.hexdigest()!=meta['sha256']:
                            raise Conflict('checkpoint content does not match descriptor')
                if failpoint=='before':raise RuntimeError('injected before rollback replacement')
                try:os.replace(stage,self.root/'CURRENT.edition.zip')
                except PermissionError as ex:raise Conflict('rollback replacement denied; close reader, recover stage, inspect current before retry') from ex
                if failpoint=='after':raise RuntimeError('injected after rollback replacement; inspect current before retry')
                return descriptor
        except Busy as ex:raise Conflict('another edition writer is active') from ex

    def recover(self):
        try:
            with locked(self.root/'WRITE.lock'):
                current=self.descriptor();stage=self.root/'PREPARING.zip';removed=stage.stat().st_size if stage.exists() else 0
                if stage.exists():stage.unlink()
                return {'installed':current,'discarded_uncommitted_stage_bytes':removed}
        except Busy as ex:raise Conflict('active writer; cannot recover') from ex
    def read_many(self,members,*,inspect_draft=False):
        if not inspect_draft:raise Pending('installed edition is unaccepted; explicit inspection required')
        if not isinstance(members,(list,tuple)) or not members or any(not isinstance(n,str) for n in members) or len(members)!=len(set(members)):raise Conflict('request a nonempty distinct list of edition members')
        # One handle and one manifest for the whole requested bundle. Close the
        # handle before returning bytes, so callers cannot accidentally pin it.
        with zipfile.ZipFile(self.root/'CURRENT.edition.zip') as z:
            descriptor=self._manifest(z);result={}
            if any(member not in descriptor['members'] for member in members):raise Conflict('unknown edition member')
            for member in members:
                data=z.read(member);meta=descriptor['members'][member]
                if len(data)!=meta['bytes'] or hashlib.sha256(data).hexdigest()!=meta['sha256']:raise Conflict('requested member does not match descriptor')
                result[member]=data
        return {'descriptor':descriptor,'edition_id':descriptor['edition_id'],'members':result}
    def read(self,member,*,inspect_draft=False):
        bundle=self.read_many([member],inspect_draft=inspect_draft)
        return {'descriptor':bundle['descriptor'],'bytes':bundle['members'][member]}
