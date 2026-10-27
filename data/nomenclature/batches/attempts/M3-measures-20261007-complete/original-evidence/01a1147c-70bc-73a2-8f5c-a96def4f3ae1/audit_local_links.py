"""Deterministic input/link audit for this literary P only; not formal M3 QA.
Does not classify Chinese, assemble project tables, or confer acceptance.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text('utf-8-sig'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()
locks = read(JOB/'inputs/input-locks.json')
m = read(JOB/'use-map.json')
errors = []
hash_checks = []
for x in locks:
    p = ROOT/x['path']
    actual = sha(p) if p.exists() else None
    hash_checks.append({'path':x['path'],'expected':x['sha256'],'actual':actual})
    if actual != x['sha256']:
        errors.append('input hash changed: '+x['path'])

expected = '''436D654CD26298FA09E3F7A86CF4A46F11F9E872086E2F98D1A53F95E3DB446F
065966DB3D81B9AC1E091ABD1F4EB8F7491E61E6B3720624C3F41DF82C07AF9C
BBDAC14E96150718A749868B6211FB03A7E763ABB8F7A72528731157C797C19D
33C34885322082B3A4AB51B6245F6545D180A89C97EF611F653F40A22E84750A
00654B2C93B88955340A9446F748AF86747C7949F118508D7A22270289656B6E
BEBDB6FC06602E99723FE63641850505BCEA4500BD275EB169DE3EF351489A8A
231CF702C5F7D39D427BA5439748D4FA730EFCCD304213AA01300DAE9811C536
05F3638FDA11706FE319D8862D429B2F4BEF4282DF09DEB4A1FB921FCC6712A7
BBD2D2E9D0A1C80A1BB03DBE1E6D8238F13377F5AA250AC7B77FA7EA52B8FB33
21A4254D5833F0357C390BDD76D59FC9884E2B585C2D583D06EBE0E67C3BBB98
ECF2D180B1F977476C0021A07A281C43AC6B80EF06285591A25785874C10BC27
6D1F236DB329001C79B1AF10EC8DCED41318C45AD0FEB291376CAE697A829A90
4FA9FFFE419D9EA837A74BE8F547B50E443CFF55E775BF60C11DE51F238E72E4
DAD3A83641727E38FB1E32A844AEC7DEC1DA4A56B800281DC0B8FDEB10AB3952
5602476F7B0DC6D966FECF4A74DA69EB76553B095141EE27A4C184F12E5E946A
5FCEE5CB57F3D20908609D8512E7F0674D4D62E1615449483128DC598ABC8EB8
BA3A0DDD6AA9A58963262E37BC6CAF62F89F40386981991EEF3C376A4DABC301
870B1B28717A23085C5B2F07AE907D0F6639AD101E11C3ECD3B7F1B623D11C1A
3143E7F97EF80EA34A08E36ADD0959397ADF33AAFDBD730FFCC9EB39D4A78C5A
B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0
4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD'''.split()
missing_expected = sorted(set(expected)-{x['sha256'] for x in locks})
if missing_expected:
    errors.append('dispatch hashes absent from locks: '+str(missing_expected))

paragraphs = {r['paragraph_id']:r for r in map(json.loads,(ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8-sig').splitlines())}
units = {r['source_unit_id'] for r in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').read_text('utf-8-sig').splitlines())}
all_anchors = set()
maps = {}
length_sets = {}
stats = []
for entry in m['inherited_maps']:
    rows = [json.loads(s) for s in (ROOT/entry['path']).read_text('utf-8-sig').splitlines()]
    maps[entry['label']] = rows
    aa = {r.get('paragraph_id',r.get('anchor')) for r in rows}
    normalized = set()
    for a in aa:
        if a == 'SU-000109-BOOK-TITLE-INTERFACE': a = 'SU-001231#heading'
        elif a in units: a += '#heading'
        normalized.add(a)
    all_anchors |= normalized
    body = {a for a in normalized if '-P' in a}
    if entry['label']!='c1': length_sets[entry['label']] = body
    stats.append({'label':entry['label'],'rows':len(rows),'targets':sum(len(r.get('targets',[r])) for r in rows),'body_paragraphs':len(body),'other_anchors':len(normalized-body)})
    if sha(ROOT/entry['path']) != entry['sha256']:errors.append('map reference hash: '+entry['label'])

for ent in m['inherited_h_small_families']['entries'].values():
    for k in ('adopt','exclude','exclude_or_other_item','building_only','mixed_value_and_building','headings'):
        all_anchors.update(ent.get(k,[]))
old_length = set()
for ent in m['h_length_predecessors']:
    all_anchors.update(ent['anchors']); old_length.update(ent['anchors'])
for ent in m['overrides']:
    all_anchors.update(ent['anchors'])
    for n in ent.get('lines',[]):
        r = maps[ent['inherited_map']][n-1]
        if r.get('paragraph_id',r.get('anchor')) not in ent['anchors']:
            errors.append('override line mismatch: '+str(ent))
for ent in m['heading_routes']+m['ke_followup']['uses']:all_anchors.add(ent['anchor'])
for k,v in m['heading_exclusions'].items():
    if isinstance(v,list):all_anchors.update(v)
for a in all_anchors:
    if a not in paragraphs and not (a.endswith('#heading') and a[:-8] in units):errors.append('missing anchor: '+a)

local = read(JOB/'inputs/local-context.json')
ke = read(JOB/'inputs/ke-followup.json')
local_ids = {r['paragraph_id'] for r in local['paragraphs']}
ke_ids = {r['paragraph_id'] for r in ke['paragraphs']}
for r in local['paragraphs']+ke['paragraphs']:
    if paragraphs[r['paragraph_id']]['zh_critical'] != r['zh_critical']:
        errors.append('selected context differs from current: '+r['paragraph_id'])
if ke_ids != {r['anchor'] for r in m['ke_followup']['uses']}:errors.append('ke disposition coverage mismatch')
if len(m['items'])!=18 or len({e['item_id'] for e in m['items']})!=18:errors.append('scope count/uniqueness')
ids = read(JOB/'inputs/identity.json')
if m['producer_task_id']!=ids['self']['first_event']['thread_id']:errors.append('producer identity')
four = set.union(*(length_sets[k] for k in ('k1','k2','k3','k4')))
full_length = four | length_sets['c2'] | old_length
report = {'status':'deterministic-local-audit-only','not_performed':['formal M3 pipeline QA','literary counter-review','adjudication','formal acceptance'], 'errors':errors,'input_hash_checks':hash_checks,'dispatch_hashes_matched':len(expected)-len(missing_expected),'map_stats':stats,'source_anchors_checked':len(all_anchors),'length_sets':{'h':len(old_length),'c2':len(length_sets['c2']),'k_union':len(four),'k_total':sum(len(length_sets[k]) for k in ('k1','k2','k3','k4')),'full_union':len(full_length),'old_vs_c2_overlap':len(old_length&length_sets['c2']),'k_vs_predecessors_overlap':len(four&(old_length|length_sets['c2']))},'current_P_reading':{'local_context':len(local_ids),'ke_followup':len(ke_ids),'overlap':len(local_ids&ke_ids),'union':len(local_ids|ke_ids),'three_version_comparisons':'additional explicit D758/B571 comparison; not new units'},'ke_dispositions':{'unit_or_timepoint':sum(e['disposition'] in ('duration','duration-bound','duration-remainder','time-point','duration-recurrence') for e in m['ke_followup']['uses']),'idiom_or_moment':sum(e['disposition'] in ('idiom','moment','moment-or-idiom','non-time-graphical-anomaly') for e in m['ke_followup']['uses'])},'local_unresolved_components':[e for e in m['overrides'] if e['status']=='local-source-component-unresolved'],'route_corrections':[e for e in m['overrides'] if e['status']=='P-selected-route-correction']}
(JOB/'mechanical-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ('input_hash_checks','route_corrections','local_unresolved_components')},ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
