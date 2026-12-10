from common import *
from source_adapter import SourceBookAdapter

class Core:
    _honors_budget = True

    def __init__(self, path, repo=None, adapter=None):
        self.root = Path(path)
        self.repo = Path(repo) if repo else None
        self.adapter = adapter or SourceBookAdapter(repo)
        self.contract = self.adapter_contract()
        self.validate_presentation = self.adapter.validate_presentation
        self.metrics = {}

    def graph(self, records, validate_ids=None):
        graph = self.adapter.graph(records, validate_ids)
        ids = {r['target_segment_id'] for r in records}
        if not isinstance(graph, dict) or any((i not in ids or not isinstance(js, list) or any((j not in ids for j in js)) for i, js in graph.items())):
            raise Conflict('invalid adapter graph endpoints')
        return graph

    def plain(self, *args, **kwargs):
        return self.adapter.plain(*args, **kwargs)

    def dependencies_changed(self, oldrows, rows, changed):
        return any((any(((k in oldrows[i]) != (k in rows[i]) or not same_json_value(oldrows[i].get(k), rows[i].get(k)) for k in self.contract['dependency_fields'])) for i in changed))

    def validate_affected_views(self, *args, **kwargs):
        return self.adapter.validate_affected_views(*args, **kwargs)

    def set_budget(self, max_file_payload_bytes, minimum_free_bytes=0):
        handles = []
        try:
            with locked(self.root / 'MAINTENANCE.lock'):
                for p in self.root.glob('lease-*'):
                    handles.append(Handle(p))
                settings = dict(max_file_payload_bytes=int(max_file_payload_bytes), minimum_free_bytes=int(minimum_free_bytes), reserve=65536)
                if settings['max_file_payload_bytes'] < self.payload() + 65536:
                    raise SpaceBudgetExceeded('budget smaller than current state plus control reserve')
                (self.root / 'BUDGET.json').write_text(json.dumps(settings), encoding='utf-8')
        except Busy as ex:
            raise Conflict('cannot change budget with active preparation') from ex
        finally:
            for h in handles:
                h.close()

    def payload(self):
        return sum((p.stat().st_size for p in self.root.iterdir() if p.is_file()))

    def _write(self, name, data):
        settings = self.root / 'BUDGET.json'

        def write():
            with (self.root / name).open('xb') as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        if not settings.exists():
            return write()
        try:
            with locked(self.root / 'BUDGET.lock'):
                limits = json.loads(settings.read_text(encoding='utf-8'))
                if self.payload() + len(data) + limits['reserve'] > limits['max_file_payload_bytes']:
                    raise SpaceBudgetExceeded('insufficient staging budget; discard and collect')
                if shutil.disk_usage(self.root).free < len(data) + limits['minimum_free_bytes']:
                    raise SpaceBudgetExceeded('insufficient disk space')
                write()
                self.observed_write_checkpoint_max = max(getattr(self, 'observed_write_checkpoint_max', 0), self.payload())
        except Busy as ex:
            raise Conflict('active budget writer') from ex

    def _put(self, kind, data):
        if kind in ('base', 'english', 'state') and (self.root / 'CURRENT').exists():
            started = time.process_time()
            compressed = zlib.compress(data, 1)
            self.compression_cpu_seconds = getattr(self, 'compression_cpu_seconds', 0) + time.process_time() - started
            if len(compressed) < len(data):
                kind += 'z'
                data = compressed
        name = kind + '-' + sha(data)
        if (self.root / name).exists():
            if (self.root / name).read_bytes() != data:
                raise Conflict('existing object differs')
        else:
            temp = 'object-' + uuid.uuid4().hex
            self._write(temp, data)
            os.replace(self.root / temp, self.root / name)
        return name

    @contextmanager
    def lock(self):
        if (self.root / 'LOCK').exists():
            raise Conflict('legacy lock protocol present; isolated reimport required')
        try:
            with locked(self.root / 'LOCK.v2'):
                yield
        except Busy as ex:
            raise Conflict('active process lock') from ex

    def object_bytes(self, name):
        data = (self.root / name).read_bytes()
        if name.startswith(('basez-', 'englishz-', 'statez-')):
            import zlib
            data = zlib.decompress(data)
        return data

    def _read(self):
        h = json.loads((self.root / 'CURRENT').read_text(encoding='utf-8'))
        s = json.loads(self.object_bytes(h['state']))
        base = [json.loads(x) for x in self.object_bytes(h['base']).splitlines()]
        rows = {r['target_segment_id']: r for r in base}
        if 'field_edits' in s:
            if s.get('edits'):
                raise Conflict('mixed full-row and field edits')
            edits = {}
            for i, delta in s.pop('field_edits').items():
                if i not in rows:
                    raise Conflict('field delta references missing baseline row')
                r = copy.deepcopy(rows[i])
                for key in delta.get('remove', []):
                    r.pop(key, None)
                r.update(delta.get('set', {}))
                edits[i] = r
            s['edits'] = edits
        rows.update(s['edits'])
        terms = {k: (self.root / v).read_bytes() for k, v in h['glossaries'].items()}
        metadata = json.loads((self.root / h['volumes']).read_text(encoding='utf-8'))
        if metadata.get('adapter_contract') != self.adapter_contract() or metadata.get('adapter_contract') != self.contract:
            raise Conflict('adapter identity or field contract mismatch')
        volume = metadata['project']
        return (h, s, base, rows, terms, volume)

    def snapshot(self):
        with self.lock():
            return self._read()

    def import_project(self):
        self.root.mkdir(parents=True, exist_ok=True)
        raw, rs, terms, vols, reference_plain = self.adapter.load_project()
        ids = [r['target_segment_id'] for r in rs]
        if len(ids) != len(set(ids)):
            raise Conflict('duplicate normalized ID')
        self.adapter.validate_affected_views({r['target_segment_id']: r for r in rs}, set(ids))
        graph = self.graph(rs)
        plain = self.plain(rs, vols)
        if reference_plain is not None and plain != reference_plain:
            raise Conflict('plain rendering differs from the supplied text')
        with self.lock():
            if (self.root / 'CURRENT').exists():
                raise Conflict('already imported')
            h = dict(revision=0, base=self._put('base', raw), state=self._put('state', enc({'edits': {}, 'corrections': copy.deepcopy(getattr(self.adapter, 'initial_corrections', {})), 'source_basis': copy.deepcopy(getattr(self.adapter, 'source_basis', {}))}).encode()), glossaries={k: self._put('terms', b) for k, b in terms.items()}, plain=self._put('english', plain), volumes=self._put('volumes', enc(self.adapter_metadata(vols)).encode()), dependencies=self._put('deps', enc(graph).encode()))
            h['status'] = {'kind': 'imported-frozen-baseline', 'literarily_accepted': 'inherited-not-newly-adjudicated', 'unknowns': [], 'view_identity': view_identity(h)}
            if not self.contract['inherits_frozen_original']:
                h['status'] = {'kind': 'experiment', 'literarily_accepted': False, 'unknowns': ['Adapted import has no authenticated literary acceptance'], 'view_identity': view_identity(h)}
            self._write('CURRENT', enc(h).encode())
        return dict(records=len(rs), dependencies=len(graph), plain_bytes=len(plain), current_bytes=sum(((self.root / f).stat().st_size for f in set([h['base'], h['state'], h['plain'], h['volumes'], h['dependencies'], *h['glossaries'].values()]))))

    def prepare(self, plan):
        with locked(self.root / 'MAINTENANCE.lock'):
            if (self.root / 'BUDGET.json').exists() and (not getattr(self, '_honors_budget', False)):
                raise Conflict('budgeted store requires budget-aware writer')
            if len(list(self.root.glob('lease-*'))) >= 64:
                raise Conflict('prepare lease slots exhausted; discard and collect explicitly')
            name = 'lease-' + uuid.uuid4().hex
            lease = Handle(self.root / name)
        try:
            result = self._prepare(plan)
            result['_lease'] = (name, lease)
            return result
        except BaseException:
            lease.close()
            raise

    def discard(self, prepared):
        token = prepared.pop('_lease', None)
        if token:
            token[1].close()

    def collect_abandoned(self):
        held = []
        try:
            with locked(self.root / 'MAINTENANCE.lock'):
                for p in self.root.glob('lease-*'):
                    held.append((p, Handle(p)))
                with self.lock():
                    h = json.loads((self.root / 'CURRENT').read_text(encoding='utf-8'))
                    state = json.loads(self.object_bytes(h['state']))
                    checked_status(h, state)
                    refs = {h[k] for k in ('base', 'state', 'plain', 'volumes', 'dependencies')} | set(h['glossaries'].values())
                    removed = 0
                    count = 0
                    for p in self.root.iterdir():
                        if p.name not in refs and p.name.startswith(('base-', 'basez-', 'state-', 'statez-', 'deps-', 'terms-', 'english-', 'englishz-', 'volumes-', 'object-', 'publish-')) and p.is_file():
                            removed += p.stat().st_size
                            p.unlink()
                            count += 1
                for p, handle in held:
                    handle.close()
                    p.unlink()
                return dict(removed_file_payload_bytes=removed, removed_files=count)
        except Busy as ex:
            raise Conflict('active prepare or maintenance; no reclamation') from ex
        finally:
            for p, handle in held:
                handle.close()

    def publish(self, prepared, failpoint=None):
        if (self.root / 'BUDGET.json').exists() and (not getattr(self, '_honors_budget', False)):
            raise Conflict('budgeted store requires budget-aware writer')
        if '_lease' not in prepared:
            raise Conflict('prepared candidate lease missing; reprepare')
        try:
            return self._publish(prepared, failpoint)
        finally:
            self.discard(prepared)

    def _publish(self, prepared, failpoint=None):
        t = time.perf_counter()
        h = prepared['head']
        name = 'publish-' + uuid.uuid4().hex
        self._write(name, enc(h).encode())
        with self.lock():
            old = json.loads((self.root / 'CURRENT').read_text(encoding='utf-8'))
            if not same_json_value(old, prepared['previous']):
                (self.root / name).unlink()
                raise Conflict('concurrent writer won; replan')
            if failpoint == 'before':
                raise RuntimeError('injected before publication')
            os.replace(self.root / name, self.root / 'CURRENT')
            if failpoint == 'after':
                raise RuntimeError('injected after publication; inspect revision before retry')

            def refs(x):
                return {x[k] for k in ('base', 'state', 'plain', 'volumes', 'dependencies')} | set(x['glossaries'].values())
            for name in refs(old) - refs(h):
                p = self.root / name
                if p.exists():
                    p.unlink()
        return dict(revision=h['revision'], publish_seconds=time.perf_counter() - t)

    def _test_current_views(self, inspect_candidate=False):
        with self.lock():
            h, s, b, rows, terms, vols = self._read()
            status = checked_status(h, s)
            if status['kind'] in ('candidate', 'experiment') and (not inspect_candidate):
                raise Pending('candidate/experiment is not an accepted reading view')
            plain = self.object_bytes(h['plain'])
        return (h['revision'], rows, terms, plain, copy.deepcopy(status))

    def state_bytes(self, state, base):
        by = {r['target_segment_id']: r for r in base}
        changes = {}
        for i, r in state['edits'].items():
            old = by[i]
            sets = {k: v for k, v in r.items() if k not in old or not same_json_value(old[k], v)}
            remove = [k for k in old if k not in r]
            if sets or remove:
                changes[i] = {'set': sets, 'remove': remove}
        s = dict(state)
        s.pop('edits', None)
        s['field_edits'] = changes
        return enc(s).encode()

    def compact_payload(self, state, head, rows):
        return None

    def _prepare(self, plan):
        t = time.perf_counter()
        with self.lock():
            h, s, base, rows, terms, volumes = self._read()
            current_status = checked_status(h, s)
            graph0 = json.loads((self.root / h['dependencies']).read_text(encoding='utf-8'))
        read_time = time.perf_counter() - t
        if plan['expected_revision'] != h['revision']:
            raise Conflict('stale plan')
        if not plan.get('decision'):
            raise Pending('no literary decision reference')
        if not isinstance(plan.get('unknowns',[]),list) or any(not isinstance(x,str) for x in plan.get('unknowns',[])):raise Pending('unknowns must be explicit string list')
        if plan.get('unknowns') and (not plan.get('experiment')):
            raise Pending('unresolved active-view coverage')
        oldrows = dict(rows)
        changed = set()
        patches = plan.get('patches', [])
        seen = set()
        corrections = plan.get('source_corrections', {})
        for p in patches:
            i = p['id']
            if i in seen or i not in rows or rowsha(rows[i]) != p['before_sha256']:
                raise Conflict('duplicate, missing or stale row')
            seen.add(i)
            new = copy.deepcopy(p['after'])
            old = rows[i]
            for field in ('target_segment_id', 'source_ids', 'kind'):
                if not same_json_value(new.get(field), old.get(field)):
                    raise Conflict('identity drift')
            if not same_json_value(new.get('zh_critical'), old.get('zh_critical')):
                for source, z0, z1 in zip(old['source_ids'], old['zh_critical'], new['zh_critical']):
                    if z0 != z1 and corrections.get(source) != {'before': z0, 'after': z1}:
                        raise Conflict('source correction lacks exact short-forward record')
            if len(new.get('zh_critical', [])) != len(old['zh_critical']):
                raise Conflict('source segmentation unsupported')
            if not same_json_value(new, old):
                changed.add(i)
            rows[i] = new
            s['edits'][i] = new
        for source, c in corrections.items():
            affected = [i for i, r in oldrows.items() if source in r['source_ids']]
            if not affected:
                raise Conflict('unknown source correction')
            for i in affected:
                j = oldrows[i]['source_ids'].index(source)
                if oldrows[i]['zh_critical'][j] != c['before'] or rows[i]['zh_critical'][j] != c['after']:
                    raise Conflict('source correction coverage incomplete')
            prior = s['corrections'].get(source, {})
            s['corrections'][source] = {**prior, **c, 'baseline': prior.get('baseline', prior.get('before', c['before']))}
        closure = set(changed)
        queue = list(changed)
        while queue:
            i = queue.pop()
            for j in graph0.get(i, []):
                if j not in closure:
                    closure.add(j)
                    queue.append(j)
        dispositions = plan.get('reviewed', {})
        hash_cache = {}

        def reviewed_hash(i):
            if i not in hash_cache:
                hash_cache[i] = rowsha(rows[i])
            return hash_cache[i]
        for i in closure:
            if dispositions.get(i) != reviewed_hash(i):
                raise Pending('changed or dependent current row not explicitly reviewed: ' + i)
        for change in plan.get('glossary_changes', []):
            name = change['file']
            rs = tsv_rows(terms[name])
            key = next(iter(rs[0]))
            found = [r for r in rs if r[key] == change['key']]
            if len(found) != 1 or not same_json_value(found[0], change['before']):
                raise Conflict('glossary basis drift')
            if change['after'][key] != change['key'] or set(change['after']) != set(found[0]):
                raise Conflict('glossary identity/columns changed')
            coverage = change.get('coverage', {})
            if coverage.get('status') == 'complete':
                # No supplied adapter currently proves complete semantic recall.
                raise Pending('complete coverage verifier not implemented; lexical hits/basis strings cannot prove completeness')
            if coverage.get('status') != 'confirmed-subset' or not coverage.get('basis') or not plan.get('experiment') or not plan.get('unknowns'):
                raise Pending('only explicit experimental confirmed-subset glossary change supported')
            if coverage.get('view_identity') != view_identity(h):
                raise Conflict('semantic subset refers to a different current view')
            uses=coverage.get('confirmed_uses',[])
            if not uses or {u.get('id') for u in uses} != set(coverage.get('ids',[])):
                raise Pending('no nonempty explicit confirmed-use subset')
            for use in uses:
                i=use.get('id')
                if i not in oldrows or use.get('before_sha256')!=rowsha(oldrows[i]) or not use.get('sense') or not use.get('decision_basis') or use.get('relation')!='confirmed-use' or use.get('view_identity')!=view_identity(h):
                    raise Pending('confirmed-use anchor or semantic decision missing')
            for i in coverage.get('ids', []):
                if i not in dispositions or dispositions[i] != reviewed_hash(i):
                    raise Pending('actual-use decision missing')
            rs = [change['after'] if r[key] == change['key'] else r for r in rs]
            terms[name] = tsv_bytes(rs)
        graph_changed = self.dependencies_changed(oldrows, rows, changed)
        graph = self.graph(list(rows.values()), closure) if graph_changed else graph0
        queue = list(closure)
        while queue:
            i = queue.pop()
            for j in graph.get(i, []):
                if j not in closure:
                    closure.add(j)
                    queue.append(j)
        for i in closure:
            if dispositions.get(i) != reviewed_hash(i):
                raise Pending('new annotation dependency not reviewed: ' + i)
            if 'presentation' in rows[i]:
                self.validate_presentation(rows[i]['en'], rows[i]['presentation'])
        self.validate_affected_views(rows, closure)
        unresolved=list(current_status['unknowns'])
        for item in plan.get('unknowns',[]):
            if item not in unresolved:unresolved.append(item)
        from local_questions import apply_questions
        unresolved=apply_questions(s,plan,h,oldrows,rows,graph,dispositions,unresolved,changed,graph_changed)
        payload = self.compact_payload(s, h, rows)
        newh = dict(h)
        newh['revision'] = h['revision'] + 1
        # There is no implemented semantic resolution mechanism. A later edit or
        # NOOP cannot erase inherited unknown coverage or downgrade experiments.
        experiment=bool(plan.get('experiment')) or current_status['kind']=='experiment'
        newh['status'] = {'kind': 'experiment' if experiment else 'candidate', 'literarily_accepted': False, 'unknowns': unresolved}
        if payload is not None:
            newh['base'] = self._put('base', payload)
            s['edits'] = {}
        newh['state'] = self._put('state', self.state_bytes(s, base))
        newh['dependencies'] = self._put('deps', enc(graph).encode())
        newh['glossaries'] = {k: self._put('terms', b) for k, b in terms.items()}
        english_changed = self.english_changed(oldrows, rows, changed)
        if english_changed:
            newh['plain'] = self._put('english', self.plain(list(rows.values()), volumes))
        self.metrics = {'review_row_hashes': len(hash_cache), 'english_rendered': english_changed, 'copied_patch_rows': len(patches), 'whole_book_deepcopy': False}
        newh['status']['view_identity'] = view_identity(newh)

        def refs(x):
            return {x[k] for k in ('base', 'state', 'plain', 'volumes', 'dependencies')} | set(x['glossaries'].values())
        referenced_bytes = sum(((self.root / name).stat().st_size for name in refs(newh) - refs(h)))
        return dict(newly_referenced_object_logical_bytes=referenced_bytes, previous=h, head=newh, seconds=time.perf_counter() - t, snapshot_read_seconds=read_time, changed_rows=len(changed), closure=len(closure), mode='compact' if payload else 'delta')

    def adapter_contract(self):
        result = {'identity': self.adapter.identity, 'inherits_frozen_original': getattr(self.adapter, 'inherits_frozen_original', False)}
        if not isinstance(result['identity'], str) or not result['identity']:
            raise Conflict('adapter identity required')
        if type(result['inherits_frozen_original']) is not bool:
            raise Conflict('invalid import status contract')
        for name in ('dependency_fields', 'english_ignored_fields'):
            fields = getattr(self.adapter, name, None)
            if not isinstance(fields, tuple) or any((not isinstance(k, str) for k in fields)) or len(fields) != len(set(fields)):
                raise Conflict('explicit distinct field contract required')
            result[name] = list(fields)
        # Only these two source-only fields are exempt in the demonstrated schema.
        # Contract binding does not prove an initially wrong renderer declaration.
        # Unknown/custom fields conservatively invalidate, rather than allowing
        # en, notes, identity or unit layout to bypass full-English derivation.
        if not set(result['english_ignored_fields']) <= {'zh_critical','source_correction_metadata'}:
            raise Conflict('English ignored fields must be supported source-only fields')
        return result

    def adapter_metadata(self, project):
        return {'adapter_contract': self.contract, 'project': project}

    def english_changed(self, oldrows, rows, changed):
        ignored = set(self.contract['english_ignored_fields'])
        return any((any((k not in ignored and ((k in oldrows[i]) != (k in rows[i]) or not same_json_value(oldrows[i].get(k), rows[i].get(k))) for k in set(oldrows[i]) | set(rows[i]))) for i in changed))
