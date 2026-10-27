"""Read-only bounded evidence extraction; writes only this job, no corpus edits."""
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
P = 'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02'
C = 'build/cli-construction/m3-measures-complete-counter-20261007-aj/job-01'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def dump(name, data):
    (JOB/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def anchors(unit, start, end=None):
    return [f'SU-{unit:06}-P{i:04}' for i in range(start, (end or start)+1)]

BATCHES = {
    'relations': anchors(522,41,43)+anchors(550,52,54)+anchors(1953,62)+anchors(1264,24)+anchors(1265,20)+anchors(1265,51)+anchors(1266,5)+anchors(1258,42)+anchors(1260,55)+anchors(1464,7)+anchors(538,52)+anchors(204,4),
    'idiom': anchors(377,30)+anchors(380,57)+anchors(387,33)+anchors(839,22)+anchors(844,10)+anchors(916,44)+anchors(986,26)+anchors(1214,24)+anchors(1240,36)+anchors(1953,5),
    'heart-and-unresolved': anchors(1726,50,55)+anchors(1727,44,45)+anchors(1728,2,11)+anchors(125,30)+anchors(1850,52)+anchors(1567,29)+anchors(1859,7)+anchors(1969,3),
}

if sys.argv[1] == 'prepare':
    expected = {
        P+'/handoff-locks.json': 'E404DEAE7FFA16824537685D9840EB3C440A004E770F7F8E1C9F52DF3F93E463',
        P+'/producer.md': '9764B39B54F78874A0BA6BE83C811536E71B84947718A9DD48C88093B27B2EF4',
        P+'/use-map.json': '49A73733F7906C8CFD1289302E5BFC03CA5A6FF3422A438DA64FC27664CF3567',
        P+'/english-sources.md': 'A08232A8F3E31812653CB8A7E04E95325BC7C6C25E78D5874086F71EEB37E039',
        C+'/handoff-locks.json': 'F86DE4B3310782DDF213F875E209E92F43EBDA0346492EE2CFE76CD0342B4AA8',
        C+'/counter-review.md': 'CFC219A39543A35404FB39294ACFB33225894E76FC74CDDF4A6F001F57141482',
        C+'/source-checks.md': '3CB7876C8187AEE6C379A78C3244B0B3CE8047F470572FA4C973723993A2EC02',
        C+'/review-scope.json': 'A70FB700C478E8F96E641519344327CEEC3EC8B0A7D6554E02078AF115376779',
        'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
        'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
    }
    m = json.loads((ROOT/P/'use-map.json').read_text(encoding='utf-8'))
    expected.update({x['path']:x['sha256'] for x in m['inherited_maps']})
    checks = [{'path':p,'expected':v,'actual':sha(ROOT/p)} for p,v in expected.items()]
    assert all(x['expected']==x['actual'] for x in checks), checks
    crows = {x['paragraph_id']:x for x in map(json.loads,(ROOT/C/'reviewed-context.jsonl').read_text(encoding='utf-8').splitlines())}
    wanted = set(sum(BATCHES.values(), []))
    rows = []
    for n,line in enumerate((ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines(),1):
        p = json.loads(line)
        if p['paragraph_id'] in wanted:
            if p['paragraph_id'] in crows:
                assert p['zh_critical'] == crows[p['paragraph_id']]['zh_critical']
            assert hashlib.sha256(p['zh_critical'].encode('utf-8')).hexdigest().upper()==p['critical_sha256']
            rows.append({'manifest_line_1':n, **p})
    assert {x['paragraph_id'] for x in rows}==wanted
    dump('input-verification.json', {'checks':checks,'adjudication':{'path':'data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md','sha256':sha(ROOT/'data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md')},'counter_context_sha256':sha(ROOT/C/'reviewed-context.jsonl'),'all_C_context_intersections_match':True,'current_bound_paragraphs_outside_C_context':sorted(wanted-set(crows)),'paragraph_count':len(rows)})
    (JOB/'local-context.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in rows),encoding='utf-8')
    print('Verified input locks:',len(checks),'selected current paragraphs:',len(rows),'outside C context:',sorted(wanted-set(crows)))
else:
    rows = {p['paragraph_id']:p for p in map(json.loads,(JOB/'local-context.jsonl').read_text(encoding='utf-8').splitlines())}
    for a in BATCHES[sys.argv[1]]:
        p = rows[a]
        print(a, p['critical_sha256'])
        print(p['zh_critical'])
