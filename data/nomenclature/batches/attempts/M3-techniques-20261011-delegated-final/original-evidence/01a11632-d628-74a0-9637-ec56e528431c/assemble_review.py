"""Assemble local C indexes from explicit literary decisions; never mutate inputs.

build: writes only unfrozen job indexes. qa: records bounded read-only input checks.
verify: recomputes tables and checks without writing. freeze: locks existing bytes.
This is not the novel pipeline and does not generate or change any governed subject.
"""
import collections, csv, datetime, hashlib, io, json, pathlib, re, sys
from review_tools import ROOT, JOB, P, OLD, readj, rows, sha, writej

CID='01a11632-d628-74a0-9637-ec56e528431c'
PID='01a11600-c1a8-7021-beb5-2532c12b1479'
OID='01a1158f-57ad-7b42-b957-86a869552d37'

def mid(i): return f'NOM-{i:06}'
def unfrozen():
    if (JOB/'handoff-locks.json').exists(): raise RuntimeError('Already frozen; no mutation is permitted.')

def table_text(records):
    out=io.StringIO(newline='')
    w=csv.DictWriter(out,fieldnames=list(records[0]),delimiter='\t',lineterminator='\n')
    w.writeheader(); w.writerows(records)
    return out.getvalue()

def assembled():
    d=readj(JOB/'review-decisions.json'); sel=rows(P/'selections.tsv'); fs=rows(P/'forms.tsv'); ds=rows(P/'discovered-surfaces.tsv')
    plural={mid(i) for i in d['plural_m_items']}; notes=collections.defaultdict(list)
    for group in d['item_groups']:
        for i in group['items']: notes[mid(i)].append(group['reason'])
    byid={r['item_id']:r for r in sel}; out=[]
    for r in sel:
        i=r['item_id']; refs=d['rework_items'].get(i,[])+(['R5'] if i in plural else [])
        verdict='支持现主选及冻结语境限制'
        if i==mid(3003): verdict='需返修主名/短称接口；旧名不建议直接装配'
        elif refs: verdict='主选可留；所列局部消费规则须返修'
        elif i==mid(3122): verdict='英语独立支持；正式采用承接实际中文修订链'
        out.append(dict(item_id=i,zh_form=r['zh_form'],english_under_review=r['english_main'],p_profile=r['profile'],c_recommendation=verdict,c_shared_reason=d['profiles'][r['profile']],c_specific_reason=' '.join(notes[i]) or '无另列特例；本项P所列限制经C结合原稿逐段论证审理可支持，完整适用组见counter-review.md。',c_rework_refs=';'.join(refs),inherited_p_limit=r['choice_and_use'],n2_basis_under_review=r['n2_basis']))
    f_out=[]
    for r in fs:
        i=r['item_id']; f=r['form_id']
        refs=d['form_rework'].get(f,'')
        n=d['form_notes'].get(f,'')
        if i in plural: n+=' R5：体系标题/复数成员/一次施用三层区分。'
        f_out.append(dict(form_id=f,item_id=i,zh_form=r['zh_form'],english_under_review=r['english_surface'],source_entry_anchor=r['source_entry_anchor'],c_recommendation='英语表层支持；限定返修见C意见' if refs else '支持受控表层及其挂接限制',c_reason=refs or '全134表逐行已读，语义/声源/条件与所指主项共同审理；不由省称另造实体。',c_specific_reason=n or '按本行受限消费及主项C共享组；没有另列反对意见。',inherited_p_limit=r['consumption']))
    s_out=[]
    for j,r in enumerate(ds,1):
        n=d['surface_notes'].get(r['surface_or_pattern'],'')
        ids=r['item_or_interface'].split(';')
        if any(i in plural for i in ids): n+=' R5：序数成员/体系称形按真实上下文，不能按名称数字自动生成齐出。'
        s_out.append(dict(p_row=j,surface_or_pattern=r['surface_or_pattern'],item_or_interface=r['item_or_interface'],english_under_review=r['english'],c_recommendation='支持该实际表层规则；不等新增对象接受',c_reason=n or '已读此行及原稿对应使用论证；短长称/动名/组合只在其明确声源与同指条件内使用。',inherited_p_limit=r['boundary']))
    sources=[]
    for r in sel:
        for code in r['n2_basis'].split(';'):
            assert code in d['source_codes'],code
            decision='支持限定使用；整名不认证专业既成译名'
            if code=='MANDATE' and r['item_id']!=mid(1747): decision='此项无直接外源适用；保L英语取舍，来源只留比较导航或省去'
            if code=='SPEAR': decision='不作为Getty已读权威正证；只保L普通英语判断'
            if code=='L': decision='小说/中文依据；本C实读和继承分署'
            if code in ('POWER','MOVE'): decision='仅已锁项目接口；不是外部来源或跨包全接受'
            sources.append(dict(item_id=r['item_id'],english_under_review=r['english_main'],p_source_code=code,c_disposition=decision,c_scope=d['source_codes'][code],detail='sources-review.md'))
    return {'item-review.tsv':table_text(out),'form-review.tsv':table_text(f_out),'surface-review.tsv':table_text(s_out),'source-coverage.tsv':table_text(sources)}

def add_inputs():
    unfrozen(); obj=readj(JOB/'input-locks.json'); files=obj['files']; old={x['path'] for x in files}
    names=['M3-persons-20261007-complete','M3-artifacts-20261007-local-final','M3-artifacts-20261007-local-issues','M3-species-20261007-complete','M3-species-20261007-local-final','M3-organizations-20261007-complete']
    for name in names:
        p=ROOT/'data/nomenclature/batches/attempts'/name/'adjudication.md'; rel=p.relative_to(ROOT).as_posix()
        if rel not in old: files.append(dict(path=rel,sha256=sha(p),bytes=p.stat().st_size,purpose='C targeted interface: full dossier' if 'organizations' not in name else 'C targeted interface: matching line only, not full dossier'))
    skill=pathlib.Path('[local-profile]/.codex/skills/pdf/SKILL.md')
    if skill.as_posix() not in old: files.append(dict(path=skill.as_posix(),sha256=sha(skill),bytes=skill.stat().st_size,purpose='PDF skill instructions read in full'))
    obj['path_base']=ROOT.as_posix(); obj['external_web_evidence']='web-access-evidence.json captures accessed results; see sources-review.md for actual read extent'
    obj['identity_evidence_by_role']={}
    for role,p in [('original_producer',OLD),('direct_producer',P),('counter_reviewer',JOB)]:
        raw=(p/'stdout.jsonl').open('rb').readline()
        obj['identity_evidence_by_role'][role]=dict(path=(p/'stdout.jsonl').relative_to(ROOT).as_posix(),selector='first line only',sha256=hashlib.sha256(raw).hexdigest().upper(),event=json.loads(raw))
    writej('input-locks.json',obj)

def ranges(evidence):
    by=collections.defaultdict(set)
    for p in evidence: by[p['source_unit_id']].add(p['ordinal'])
    result={}
    for u,nums in sorted(by.items()):
        spans=[]; start=last=None
        for n in sorted(nums):
            if last is not None and n!=last+1: spans.append([start,last]); start=None
            if start is None: start=n
            last=n
        spans.append([start,last]); result[u]=spans
    return result

def qa():
    manifest=readj(JOB/'input-locks.json'); drift=[]
    for x in manifest['files']:
        p=pathlib.Path(x['path']); p=p if p.is_absolute() else ROOT/p
        actual=sha(p)
        if actual!=x['sha256']: drift.append(dict(path=x['path'],locked=x['sha256'],actual=actual))
    identities={}
    for role,p,expected in [('P',P,PID),('inherited_P',OLD,OID),('C',JOB,CID)]:
        e=json.loads((p/'stdout.jsonl').open(encoding='utf-8').readline()); assert e=={'type':'thread.started','thread_id':expected}; identities[role]=e
    sel=rows(P/'selections.tsv'); fs=rows(P/'forms.tsv'); ds=rows(P/'discovered-surfaces.tsv'); scope=readj(OLD/'scope-inputs.json')
    assert len(sel)==445 and len(fs)==134 and len(ds)==100
    assert {r['item_id'] for r in sel}=={r['item_id'] for r in scope['items']}
    assert {r['form_id'] for r in fs}=={r['form_id'] for r in scope['forms']}
    assert len({r['item_id'] for r in sel})==445 and len({r['form_id'] for r in fs})==134
    assert len({r['surface_or_pattern'] for r in ds})==100
    known={r['item_id'] for r in sel}; assert all(set(r['item_or_interface'].split(';'))<=known for r in ds)
    pm={p['paragraph_id']:p for s in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines() if (p:=json.loads(s))}
    paratext={p['paragraph_id']:p for s in (ROOT/'build/manifests/paratext.jsonl').read_text(encoding='utf-8-sig').splitlines() if (p:=json.loads(s))}
    units={json.loads(s)['source_unit_id'] for s in (ROOT/'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines()}
    anchors=[r['source_entry_anchor'] for r in sel+fs]
    badanchors=[a for a in anchors if a not in pm and a not in paratext and not (a.endswith('#heading') and a.split('#')[0] in units)]
    evidence=readj(JOB/'source-evidence.json'); assert len({p['paragraph_id'] for p in evidence})==len(evidence)
    critical=set((ROOT/'build/zh-critical.txt').read_text(encoding='utf-8-sig').splitlines())
    for p in evidence:
        assert pm[p['paragraph_id']]==p
        assert p['zh_critical'] in critical
        assert hashlib.sha256(p['zh_critical'].encode()).hexdigest().upper()==p['critical_sha256']
    audit=readj(P/'inherited-reading-audit.json'); events={}
    for s in (OLD/'stdout.jsonl').read_text(encoding='utf-8').splitlines():
        e=json.loads(s)
        if e.get('type')=='item.completed': events[e['item']['id']]=e['item']
    checks=[]
    for c in audit['supplement_commands']:
        e=events[c['event_id']]; output=e['aggregated_output']; nums=[int(n) for n in re.findall(r'^\[S(\d+)\]',output,re.M)]
        assert nums==list(range(c['first'],c['last']+1))
        assert e['command']==c['command'] and e['exit_code']==0
        checks.append(dict(event=c['event_id'],first=nums[0],last=nums[-1],count=len(nums),actual_completed=True))
    assert len(checks)==29 and sum(x['count'] for x in checks)==4408
    tables=assembled(); different=[n for n,t in tables.items() if (JOB/n).read_bytes()!=t.encode('utf-8')]
    d=readj(JOB/'review-decisions.json')
    source_counts=collections.Counter(c for r in sel for c in r['n2_basis'].split(';'))
    result=dict(counter_task_id=CID,checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),identities=identities,distinct_actual_task_ids=len({PID,OID,CID})==3,input_files_checked=len(manifest['files']),input_hash_mismatches=drift,scope_counts=dict(items=445,forms=134,discovered_rules=100),scope_sets_match_inherited_input=True,table_index_counts={n:len(rows(JOB/n)) for n in tables},table_reproduction_mismatches=different,source_entry_anchors_checked=len(anchors),invalid_entry_anchors=badanchors,source_paragraphs_read_by_C=len(evidence),source_ranges_read_by_C=ranges(evidence),source_evidence_matches_locked_manifest=True,source_texts_present_in_locked_critical=True,source_line_limit='Manifest source_line is baseline provenance, not assumed to be the same generated critical-text line number.',profiles=dict(collections.Counter(r['profile'] for r in sel)),plural_m_rule_exception_items=[mid(i) for i in d['plural_m_items']],source_code_counts=dict(source_counts),inherited_event_check=checks,literary_rework_refs=['R1','R2','R3','R4','R5','R6'],limits='Read-only integrity and reproduction checks. No full-book C reread, no producer regeneration, no root writes, no proof of literary quality, no A disposition or acceptance, no future subject signed.')
    assert not drift and not different and not badanchors,dict(input_drift=drift,table_mismatches=different,invalid_anchors=badanchors)
    return result

def freeze():
    unfrozen(); result=qa()
    # qa.json is already materialized and reviewed. Do not rewrite its timestamp here.
    old=readj(JOB/'qa.json')
    for k in ['input_hash_mismatches','scope_counts','table_reproduction_mismatches','invalid_entry_anchors','source_paragraphs_read_by_C']:
        assert result[k]==old[k]
    filenames=['counter-review.md','sources-review.md','item-review.tsv','form-review.tsv','surface-review.tsv','source-coverage.tsv','review-decisions.json','reading-log.md','source-evidence.json','web-access-evidence.json','input-locks.json','input-qa.json','qa.json','review_tools.py','assemble_review.py']
    outputs=[dict(path=(JOB/n).relative_to(ROOT).as_posix(),sha256=sha(JOB/n),bytes=(JOB/n).stat().st_size) for n in filenames]
    h=dict(artifact_type='independent-bilingual-counter-review-handoff-only',counter_task_id=CID,role='counter-reviewer',stage='M3',status='completed',recommendation='targeted rework R1-R6; retain supported choices and bounded conditions',frozen=True,frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),path_base=ROOT.as_posix(),reviewed_producer_task_id=PID,inherited_producer_task_id=OID,reviewed_producer_sha256='E48DB7434C5AF790B5633EC12181F5E586BDFA4D5EECBD8E66AC49C627EF6276',reviewed_handoff_sha256='A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3',canonical_input_manifest=dict(path=(JOB/'input-locks.json').relative_to(ROOT).as_posix(),sha256=sha(JOB/'input-locks.json')),identity_evidence=readj(JOB/'input-locks.json')['identity_evidence_by_role'],scope=result['scope_counts'],source_binding=readj(P/'handoff-locks.json')['source_binding'],outputs=outputs,not_signed=['adjudicator disposition','accepted','formal subject','formal receipts','root merge','future repair bytes','M3 project acceptance','translation'],next='Root reads locked P/C, adjudicates explicitly; if rework is ordered, obtain actual revised P/C/A bytes. Preserve old locks and original attribution. This helper stops at freeze.')
    writej('handoff-locks.json',h)
    print(json.dumps({'frozen':True,'outputs':len(outputs),'handoff_sha256':sha(JOB/'handoff-locks.json'),'counter_review_sha256':sha(JOB/'counter-review.md')},ensure_ascii=False))

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='build':
        unfrozen(); add_inputs()
        for n,t in assembled().items(): (JOB/n).write_bytes(t.encode('utf-8'))
        print('Local C indexes built from explicit review decisions.')
    elif cmd=='qa':
        unfrozen(); q=qa(); writej('qa.json',q); print(json.dumps({k:q[k] for k in ['input_files_checked','input_hash_mismatches','scope_counts','table_index_counts','table_reproduction_mismatches','invalid_entry_anchors','source_paragraphs_read_by_C','profiles']},ensure_ascii=False))
    elif cmd=='verify':
        q=qa(); print(json.dumps({'verified':True,'counts':q['scope_counts'],'input_files_checked':q['input_files_checked']},ensure_ascii=False))
    elif cmd=='freeze': freeze()
    else: raise SystemExit('Choose build, qa, verify, freeze.')
