"""Local read-only evidence checks; --prepare/--freeze write this unfrozen job only.

No corpus transformation or formal candidate/gate operation. --verify never writes.
Human C reasoning is supplied in counter-review.md and operation-dispositions.json.
"""
import argparse
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-daomo-counter-residual-title-producer-20261011-ea/job-02'
A14 = ROOT / 'data/nomenclature/batches/attempts/M3-titles-20261011-fourteen-interfaces-final'
CID = '01a129cd-cbbe-7771-b620-3f526a9a7b7f'
PID = '01a129ba-f0ed-7a30-b2aa-9e01c7195d38'
PH = 'B5E9559E68EB58A09936C68C8A5994DAD8D2839F92C3EED41BC2829AA374DAFD'
PM = '84CA940D75B416DB27001F766B2B40C1BFC196BA2ABE02F6003701CACC1BCBA7'
PP = '4EFDAA1B8221074FFC74DDB1E7A5B4251FB6AB90D3209722C659007C6415AF5C'
AH = 'D0E393B981C9055170A2B067CC25B08A75085812FBAEFF9AA97BAF2864C4D51A'
WINDOWS = {'SU-000368': (28,45), 'SU-000686': (77,84), 'SU-000687': (23,28)}
HOST_FILES = {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
OUTPUTS = ['counter-review.md','operation-dispositions.json','reading-scope.md',
           'input-locks.json','source-reading-register.json','limited-qa.json','verify_delivery.py']

def digest(b):
    return hashlib.sha256(b).hexdigest().upper()

def readj(path):
    return json.loads(path.read_text(encoding='utf-8'))

def encoded(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf-8')

def record(path, purpose=None):
    b=path.read_bytes()
    d={'path':path.relative_to(ROOT).as_posix(),'sha256':digest(b),'bytes':len(b)}
    if purpose:
        d['purpose']=purpose
    return d

def local_record(name):
    b=(JOB/name).read_bytes()
    return {'path':name,'sha256':digest(b),'bytes':len(b)}

def write_local(name,obj):
    assert name not in HOST_FILES and Path(name).name==name
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen; use --verify'
    (JOB/name).write_bytes(encoded(obj))

def identity(job):
    with (job/'stdout.jsonl').open(encoding='utf-8') as f:
        event=json.loads(next(f))
    assert event['type']=='thread.started'
    return event

def build_checks():
    ce,pe=identity(JOB),identity(P)
    assert ce['thread_id']==CID and pe['thread_id']==PID and CID!=PID
    locks={}
    checks=[]
    def check_input(path, expected, purpose):
        rr=record(path,purpose)
        assert rr['sha256']==expected, (str(path),expected,rr['sha256'])
        locks[rr['path']]=rr
        checks.append({'path':rr['path'],'sha256':expected,'matched':True})
    for name,expected in [('handoff-locks.json',PH),('producer.md',PM),('precise-payload.json',PP)]:
        check_input(P/name,expected,'Direct reviewed P; depth recorded in reading-scope.md')
    ph=readj(P/'handoff-locks.json')
    for x in ph['outputs']:
        check_input(P/x['path'],x['sha256'],'P locked output; reading depth in reading-scope.md')
        assert (P/x['path']).stat().st_size==x['bytes']
    check_input(P/'input-locks.json',ph['input_manifest']['sha256'],'P canonical input manifest')
    p_inputs=readj(P/'input-locks.json')['locks']
    for x in p_inputs:
        check_input(ROOT/x['path'],x['sha256'],'Inherited P dependency, byte checked; partial literary reading only as declared in reading-scope.md')
        assert (ROOT/x['path']).stat().st_size==x['bytes']
    check_input(A14/'adjudication.md',AH,'Effective fourteen-interface A read for exact scope and excluded carriers')
    a_handoff=readj(A14/'handoff-locks.json')
    for name in ['adoption-index.json','input-locks.json']:
        src=next(x for x in a_handoff['outputs'] if x['path'].endswith('/'+name))
        check_input(A14/name,src['sha256'],'A archive copy; structural/boundary and byte check, not whole literary re-review')
    check_input(A14/'P-handoff-locks.json',a_handoff['reviewed_P_handoff']['sha256'],'Archived DP handoff; byte check')
    dp_handoff=readj(A14/'P-handoff-locks.json')
    for archived,original in [('P-precise-payload.json','precise-payload.json'),
                              ('P-local-use-bindings.json','local-use-bindings.json'),
                              ('P-actual-use-routes.jsonl','actual-use-routes.jsonl')]:
        src=next(x for x in dp_handoff['outputs'] if x['path'].endswith('/'+original) or x['path']==original)
        check_input(A14/archived,src['sha256'],'Effective DP locations and source-token boundary check only')
    locks[record(A14/'handoff-locks.json')['path']]=record(A14/'handoff-locks.json','Current A14 handoff read and captured; declared A digest separately checked')
    payload=readj(P/'precise-payload.json')
    assert payload['producer_task_id']==PID and len(payload['operations'])==4
    assert ph['subject_sha256']==PP and f'subject_sha256: {PP}' in (P/'producer.md').read_text(encoding='utf-8')
    byline=defaultdict(list)
    opchecks=[]
    for op in payload['operations']:
        b=(ROOT/op['input_path']).read_bytes()
        assert digest(b)==op['input_sha256']
        rawlines=b.splitlines(keepends=True)
        line=rawlines[op['line']-1].decode('utf-8').rstrip('\r\n')
        assert digest(line.encode())==op['old_line_sha256_utf8']
        assert line[op['character_start']:op['character_end']]==op['old']
        assert line.count(op['old'])==1
        bs=sum(map(len,rawlines[:op['line']-1]))+len(line[:op['character_start']].encode())
        assert bs==op['byte_start']
        assert bs+len(op['old'].encode())==op['byte_end']
        assert b[op['byte_start']:op['byte_end']]==op['old'].encode()
        byline[(op['input_path'],op['line'])].append(op)
        opchecks.append({'id':op['id'],'path':op['input_path'],'line':op['line'],
                         'byte_range':[op['byte_start'],op['byte_end']],
                         'exact_old_span_and_coordinates':True})
    carrierchecks=[]
    for preview in payload['carrier_previews']:
        key=(preview['input_path'],preview['line'])
        actual=(ROOT/key[0]).read_bytes().splitlines()[key[1]-1].decode()
        assert actual==preview['old_line']
        ops=sorted(byline[key],key=lambda x:x['character_start'])
        pieces=[];cursor=0
        for op in ops:
            assert op['character_start']>=cursor
            pieces.extend([actual[cursor:op['character_start']],op['new']])
            cursor=op['character_end']
        pieces.append(actual[cursor:])
        new=''.join(pieces)
        assert new==preview['new_line']
        assert digest(new.encode())==preview['new_line_sha256_utf8']
        assert digest(actual.encode())==preview['old_line_sha256_utf8']
        carrierchecks.append({'path':key[0],'line':key[1],'operations':[x['id'] for x in ops],
                              'full_old_and_new_preview_match':True,'complement_bytes_unchanged':True})
    assert len(byline)==len(carrierchecks)==3
    paragraphs=[]
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        d=json.loads(line);bounds=WINDOWS.get(d['source_unit_id'])
        if bounds and bounds[0]<=d['ordinal']<=bounds[1]: paragraphs.append(d)
    assert len(paragraphs)==32
    heading=None
    for line in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'):
        d=json.loads(line)
        if d['source_unit_id']=='SU-000368': heading=d
    assert heading and heading['heading_critical']=='第383章 炼魂宗内门'
    assert heading['ordinal']==368 and heading['declared_start']==heading['declared_end']==383
    preg=readj(P/'source-reading-register.json')
    assert paragraphs==preg['paragraphs'] and heading==preg['heading']
    critical=(ROOT/'build/zh-critical.txt').read_text(encoding='utf-8')
    assert digest((ROOT/'build/zh-critical.txt').read_bytes())==payload['source_sha256']
    for para in paragraphs:
        assert digest(para['zh_critical'].encode())==para['critical_sha256']
        assert para['zh_critical'] in critical
    assert heading['heading_critical'] in critical
    pmap={p['paragraph_id']:p for p in paragraphs}
    for use in payload['uses']:
        if use['anchor'].endswith('#heading'):
            assert use['source_quote']==heading['heading_critical']
        else:
            para=pmap[use['anchor']]
            assert use['source_paragraph_sha256']==para['critical_sha256']
            assert para['zh_critical'].index(use['source_quote'])==use['source_quote_start_character']
    dp=readj(A14/'P-precise-payload.json')['operations']
    assert len(dp)==25
    interfacechecks=[]
    for op in payload['operations']:
        collisions=[i+1 for i,d in enumerate(dp) if (op['input_path'],op['line'])==(d['input_path'],d['line'])]
        assert not collisions
        interfacechecks.append({'operation':op['id'],'compared_to_DP_operations':25,'same_file_line_collisions':collisions})
    anchors={x['anchor'] for x in payload['uses']}
    routes=[json.loads(t) for t in (A14/'P-actual-use-routes.jsonl').read_text(encoding='utf-8').splitlines()]
    bindings=readj(A14/'P-local-use-bindings.json')['bindings']
    assert len(routes)==287 and len(bindings)==110
    assert not [x for x in routes if x['anchor'] in anchors]
    assert not [x for x in bindings if x['anchor'] in anchors]
    adjacent=[x for x in routes if x['anchor'] in {'SU-000368-P0030','SU-000686-P0080','SU-000687-P0025'}]
    assert len(adjacent)==3
    for x in adjacent:
        para=pmap[x['anchor']]
        a,b=x['span_zero_based']
        assert para['zh_critical'][a:b]==x['source_surface']
    opinions=readj(JOB/'operation-dispositions.json')
    assert opinions['counter_task_id']==CID and opinions['reviewed_payload_sha256']==PP
    assert [x['operation_id'] for x in opinions['operations']]==[x['id'] for x in payload['operations']]
    assert {x['anchor'] for x in opinions['uses']}==anchors
    assert opinions['operations'][0]['combination']==payload['uses'][0]['combination']
    assert opinions['operations'][1]['combination']==payload['uses'][1]['combination']
    assert opinions['operations'][2]['combination']==payload['uses'][0]['combination']
    assert opinions['operations'][3]['combination']==payload['uses'][2]['combination']
    m2=readj(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert m2['source_critical_sha256']==payload['source_sha256']
    manifest={'counter_task_id':CID,'role':'counter-reviewer','stage':'M3',
              'identity_evidence':{'source':'this job stdout.jsonl first thread.started','event':ce,
                                   'mutable_host_file_not_hashed':True},
              'reviewed_P_identity':{'event':pe,'source':(P/'stdout.jsonl').relative_to(ROOT).as_posix()},
              'locks':sorted(locks.values(),key=lambda x:x['path']),
              'reading_depth':'reading-scope.md; full byte verification does not assert full literary rereading',
              'projection_inherited_not_recomputed':m2['chinese_projection_sha256']}
    source={'reader_task_id':CID,'reading_date':'2026-10-11','windows':WINDOWS,
            'source_sha256':payload['source_sha256'],'paragraphs_sha256':payload['paragraphs_sha256'],
            'paragraphs':paragraphs,'heading':heading,
            'limits':'32 complete paragraphs and one heading record directly read; no whole-book rereview'}
    qa={'counter_task_id':CID,'identity_first_thread_started':ce,'producer_identity':pe,
        'identities_distinct':True,'input_checks':checks,'unique_input_files':len(locks),
        'operations':opchecks,'carrier_checks':carrierchecks,
        'source_anchors':sorted(anchors),'complete_paragraphs_read':32,'heading_records_read':1,
        'source_and_P_register_match':True,'source_number_383_preserved':True,
        'DP_operation_interface':interfacechecks,'DP_route_count_checked':len(routes),
        'DP_binding_count_checked':len(bindings),'same_anchor_routes_or_bindings':[],
        'adjacent_routes_actually_examined':adjacent,
        'literary_reasoning':'counter-review.md; checks neither generate nor accept literary judgments',
        'formal_pipeline_gate_run':False,'formal_installation':False,'formal_receipts_written':False,
        'limits':'Local evidence/linkage and finite interface checks only; no source patch, future A or PROJECT acceptance'}
    return manifest,source,qa

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--prepare',action='store_true')
    ap.add_argument('--freeze',action='store_true')
    ap.add_argument('--verify',action='store_true')
    args=ap.parse_args()
    assert sum([args.prepare,args.freeze,args.verify])==1
    if args.prepare or args.freeze:
        assert not (JOB/'handoff-locks.json').exists(), 'Frozen outputs cannot be regenerated'
    manifest,source,qa=build_checks()
    generated={'input-locks.json':manifest,'source-reading-register.json':source,'limited-qa.json':qa}
    if args.prepare:
        for name,obj in generated.items(): write_local(name,obj)
    else:
        for name,obj in generated.items():
            assert (JOB/name).read_bytes()==encoded(obj), 'Reproducibility: '+name
    if args.freeze:
        for name in OUTPUTS: assert (JOB/name).is_file()
        handoff={'task_id':CID,'role':'counter-reviewer','stage':'M3','status':'completed and frozen C; awaiting independent eligible A',
                 'frozen_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
                 'identity_evidence':manifest['identity_evidence'],'producer_task_id':PID,
                 'reviewed_P_handoff':record(P/'handoff-locks.json'),
                 'reviewed_P_dossier':record(P/'producer.md'),
                 'reviewed_P_payload':record(P/'precise-payload.json'),
                 'input_manifest':local_record('input-locks.json'),
                 'scope':{'operations':['EA02-01','EA02-02','EA02-03','EA02-04'],
                          'source_anchors':qa['source_anchors'],'carrier_lines':3},
                 'C_conclusion':'support exact four P spans and actual-use limits; no required literary rework; not an adjudication',
                 'inherited_A14':record(A14/'adjudication.md'),
                 'outputs':[local_record(n) for n in OUTPUTS],
                 'next_consumer':'Another eligible real A, distinct from this P/C and not producer or counter of these conclusions, reads complete locked P/C. Main alone formally merges.',
                 'freeze_rule':'Listed files immutable after this handoff; full carrier previews never authorize whole-row overwrites.',
                 'formal_installation':False,'formal_receipts_written':False,'future_A_presigned':False,
                 'verification_command':'python verify_delivery.py --verify'}
        write_local('handoff-locks.json',handoff)
    if args.verify:
        hf=readj(JOB/'handoff-locks.json')
        assert hf['task_id']==CID
        for x in hf['outputs']:
            assert local_record(x['path'])==x
        assert hf['input_manifest']==local_record('input-locks.json')
        assert hf['reviewed_P_handoff']==record(P/'handoff-locks.json')
        assert hf['reviewed_P_dossier']==record(P/'producer.md')
        assert hf['reviewed_P_payload']==record(P/'precise-payload.json')
    print(json.dumps({'mode':'prepare' if args.prepare else 'freeze' if args.freeze else 'verify',
                      'pass':True,'unique_input_files':qa['unique_input_files'],
                      'input_lock_comparisons':len(qa['input_checks']),
                      'operations':4,'carrier_lines':3,'source_anchors':3,'paragraphs':32,
                      'heading':1,'DP_operations_disjoint':25,'formal_gate_run':False},ensure_ascii=False))

if __name__=='__main__': main()
