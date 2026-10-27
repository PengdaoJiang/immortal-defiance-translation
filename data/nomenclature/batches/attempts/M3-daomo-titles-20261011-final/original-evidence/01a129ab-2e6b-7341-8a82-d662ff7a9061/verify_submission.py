"""Finite, read-only by default dossier verification. Never installs literary output."""
import collections
import hashlib
import json
import pathlib
import re
import sys

JOB=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path('.')
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def get(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def pointer(value,p):
    for k in p.lstrip('/').split('/'):
        value=value[int(k)] if isinstance(value,list) else value[k]
    return value

def main():
    findings=[]
    def check(condition,name):
        findings.append({'check':name,'pass':bool(condition)})
        assert condition,name
    locks=get(JOB/'input-locks.json')
    for b in locks['locks']:
        check(sha((ROOT/b['path']).read_bytes())==b['sha256'],'unchanged input '+b['path'])
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    check(identity.get('type')=='thread.started' and identity['thread_id']==locks['producer_task_id'],'actual identity')
    delta=get(JOB/'precise-delta.json');uses=[json.loads(s) for s in (JOB/'use-dispositions.jsonl').open(encoding='utf-8')]
    combos=get(JOB/'combinations.json')['combinations']
    check(delta['producer_task_id']==identity['thread_id'],'payload producer identity')
    check(delta['scope']==['NOM-001370','NOM-001386'],'only two assigned objects')
    check(len(delta['operations'])==3,'three precise field successors')
    for op in delta['operations']:
        p=ROOT/op['source']['path'];check(sha(p.read_bytes())==op['source']['sha256'],'operation source hash '+p.name)
        if 'line_1_based' in op['selector']:
            old=p.read_text(encoding='utf-8-sig').splitlines()[op['selector']['line_1_based']-1]
        else:old=pointer(get(p),op['selector']['json_pointer'])
        check(old==op['old'],'exact old selector '+str(op['selector']))
        check(sha(old.encode())==op['old_value_sha256'] and sha(op['new'].encode())==op['new_value_sha256'],'field byte hashes')
    for b in delta['governed_companions']:
        check(sha((ROOT/b['path']).read_bytes())==b['sha256'],'bound companion '+b['path'])
    subject=sha((JOB/'precise-delta.json').read_bytes())
    values=re.findall(r'^subject_sha256: ([A-F0-9]{64})$',(JOB/'producer.md').read_text(encoding='utf-8'),re.M)
    check(values==[subject],'single producer governed payload digest')
    ps={p['paragraph_id']:p for p in (json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'))}
    windows=[json.loads(s) for s in (JOB/'source-windows.jsonl').open(encoding='utf-8')]
    check(len(windows)==437 and len({x['paragraph_id'] for x in windows})==437,'437 distinct extracted/read paragraphs')
    for p in windows:
        q=ps[p['paragraph_id']]
        assert p['zh_critical']==q['zh_critical'] and p['critical_sha256']==q['critical_sha256']
        assert sha(p['zh_critical'].encode())==p['critical_sha256']
    check(True,'all full source windows equal pipeline manifest and paragraph SHA-256')
    units={p['source_unit_id']:p for p in (json.loads(s) for s in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'))}
    seen=set()
    for use in uses:
        pid=use['paragraph_id']; a,b=use['span_codepoints_zero_based']; key=(pid,a,b)
        assert key not in seen;seen.add(key)
        if '#heading' in pid:
            text=units[pid.split('#')[0]]['heading_critical']
        else:text=ps[pid]['zh_critical']
        assert use['old_zh']==text[a:b] and use['paragraph_sha256']==sha(text.encode()),key
        assert use['source_sha256']==delta['formal_input_source_sha256']
        e=use.get('english_naming_fragment')
        if e: assert not any(z in e for z in ['Dao-Demon','Celestial Venerable','Demonic Way']),key
        if use['disposition']=='inherit-bounded-unresolved':assert e is None,key
        if 'source_successor_dependency' in use:
            dep=use['source_successor_dependency']
            assert dep['expected_current_line']==text
            assert sha(dep['candidate_line'].encode())==dep['candidate_paragraph_sha256']
            assert dep['installed'] is False and dep['new_whole_source_sha256'] is None
    check(True,'260 unique original source spans; source dependencies separate current and candidate bytes')
    for p in windows:
        intervals=sorted((a,b) for pid,a,b in seen if pid==p['paragraph_id'])
        assert all(intervals[i][1]<=intervals[i+1][0] for i in range(len(intervals)-1)),p['paragraph_id']
    check(True,'longest title spans do not duplicate internal title heads')
    # Mechanical recall only. No claim to have reread the whole novel.
    full=re.compile(r'道魔宗(?:的|那位)?(?:天尊老祖|天族老祖|天尊老者|宗主|宗族|老祖)|道魔宗主|绿魔宗的天尊老祖')
    expected={(p['paragraph_id'],m.start(),m.end()) for p in ps.values() for m in full.finditer(p['zh_critical'])}
    check(expected<=seen,'all exact full/variant title-pattern recall spans have a disposition')
    check(len(combos)==18 and sum(x['old']==x['new'] for x in combos)==9,'18 combination previews; nine unchanged forms explicitly inherited')
    check(len(uses)==260,'260 scoped use/exclusion dispositions')
    check(sum(x['disposition']=='exclude-from-two-title-successor' for x in uses)==39,'39 false/local out-of-scope hits retained as exclusions')
    check(sum(x['disposition']=='inherit-bounded-unresolved' for x in uses)==4,'four inherited unresolved source-form uses')
    check(sum(x['english_naming_fragment'] is not None for x in uses)==217,'217 scoped uses with concrete naming fragments, including heading')
    check(len([x for x in uses if 'source_successor_dependency' in x])==2,'only the two inherited source patch dependencies')
    patch_use=next(x for x in uses if x['paragraph_id']=='SU-001911-P0053')
    check(patch_use['item_id']=='NOM-001386' and patch_use['english_naming_fragment']=='the Ancestor of the Daomo School','1911 successor neither revives head nor adds rank')
    addresses=[x for x in uses if x['paragraph_id'] in ['SU-001880-P0059','SU-001880-P0060']]
    check(len(addresses)==2 and all(x['english_naming_fragment']=='Sect Leader' for x in addresses),'two generic addresses unchanged')
    check(delta['formal_acceptance'] is False and delta['source_dependencies_installed'] is False,'no acceptance or installation claimed')
    if (JOB/'handoff-locks.json').exists():
        handoff=get(JOB/'handoff-locks.json')
        for b in handoff['outputs']:
            check(sha((ROOT/b['path']).read_bytes())==b['sha256'],'frozen output '+b['path'])
    report={'producer_task_id':identity['thread_id'],'result':'pass','subject_sha256':subject,'checks':findings,
        'counts':{'source_paragraphs':437,'heading_contexts':2,'uses_and_exclusions':len(uses),'exact_full_body_pattern_spans':len(expected),
                  'dispositions':dict(collections.Counter(x['disposition'] for x in uses)),
                  'object_spans':dict(collections.Counter(x['item_id'] or 'excluded' for x in uses))},
        'limits':'Finite mechanical QA only. No literary acceptance, source installation, formal merge, external-source research, receipt creation or proof of all-book negative recall.'}
    if '--write-report' in sys.argv:
        assert not (JOB/'handoff-locks.json').exists(),'Cannot overwrite a frozen report.'
        (JOB/'qa-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'result':report['result'],'checks':len(findings),'subject_sha256':subject,'counts':report['counts']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
