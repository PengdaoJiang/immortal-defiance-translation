"""Read-only input checks and local review evidence; no producer generators."""
import csv, hashlib, json, pathlib, sys
ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03'
OLD = ROOT/'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def writej(name, obj): (JOB/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
def rows(p): return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter='\t'))
def checks():
    records={}
    def add(p, expected=None, purpose='locked input'):
        p=p.resolve(); rel=p.relative_to(ROOT).as_posix()
        actual=sha(p)
        r=records.setdefault(rel,dict(path=rel,sha256=actual,bytes=p.stat().st_size,purpose=purpose))
        if expected:
            r['expected_sha256']=expected
            r['matches']=actual==expected
    add(P/'handoff-locks.json','A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3')
    h=readj(P/'handoff-locks.json')
    for x in h['outputs']+h['additional_inputs']: add(ROOT/x['path'],x['sha256'])
    m=readj(P/'resume-input-locks.json')
    for x in m['inherited_outputs']+m['inherited_input_check']: add(ROOT/x['path'],x['sha256'])
    for x in readj(P/'interface-locks.json'): add(ROOT/x['path'],x['sha256'])
    for p in [ROOT/'AGENTS.md',ROOT/'data/governance/schema.md',JOB/'prompt.txt',JOB/'request.json']:
        add(p,purpose='instructions or provenance')
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert identity['type']=='thread.started'
    writej('input-locks.json',dict(counter_task_id=identity['thread_id'],identity_evidence=identity,identity_location='stdout.jsonl:first line',files=list(records.values()),limit='Hash verification does not assert literary reading; see reading-log.md. Host runtime files remain host-owned.'))
    writej('input-qa.json',dict(locks_checked=len(records),mismatches=[x for x in records.values() if x.get('matches') is False],counts={n:len(rows(P/n)) for n in ['selections.tsv','forms.tsv','discovered-surfaces.tsv']}))
    print((JOB/'input-qa.json').read_text(encoding='utf-8'))
if __name__=='__main__':
    if (JOB/'handoff-locks.json').exists(): raise RuntimeError('Frozen C handoff exists; local mutation commands are disabled.')
    if sys.argv[1]=='check': checks()
    elif sys.argv[1]=='old':
        lines=(OLD/'producer.md').read_text(encoding='utf-8-sig').splitlines()
        a,b=map(int,sys.argv[2:4]); print(f'Original producer lines {a}-{min(b,len(lines))} / {len(lines)}')
        for i in range(a-1,min(b,len(lines))): print(f'{i+1}: {lines[i]}')
    elif sys.argv[1]=='source':
        paras=[json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
        out=[]
        for spec in sys.argv[2:]:
            unit,a,b=map(int,spec.split(':'))
            selected=[p for p in paras if p['source_unit_id']==f'SU-{unit:06}' and a<=p['ordinal']<=b]
            assert len(selected)==b-a+1,(spec,len(selected))
            out.extend(selected)
        evidence=JOB/'source-evidence.json'
        saved=readj(evidence) if evidence.exists() else []
        allp={p['paragraph_id']:p for p in saved}
        for p in out:
            assert hashlib.sha256(p['zh_critical'].encode()).hexdigest().upper()==p['critical_sha256']
            allp[p['paragraph_id']]=p
            print(p['paragraph_id']+' '+p['zh_critical'])
        writej('source-evidence.json',list(allp.values()))
    elif sys.argv[1]=='m2':
        obj=readj(OLD/'scope-inputs.json')
        wanted={f'NOM-{int(x):06}' for x in sys.argv[2:]}
        for x in obj['items']:
            if x['item_id'] in wanted: print(json.dumps(x,ensure_ascii=False))
