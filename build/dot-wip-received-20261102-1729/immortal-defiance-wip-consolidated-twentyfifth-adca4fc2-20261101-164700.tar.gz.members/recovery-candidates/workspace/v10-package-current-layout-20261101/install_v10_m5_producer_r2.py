#!/usr/bin/env python3
"""Root-only narrow TR-V10 M5 producer reception. Default is read-only preflight.

Reuses V10 scoped native QA and V05's native receipt assembler/atomic writer.
Only explicit --execute installs registry+control. Requires root-supplied real
P dossier/freeze/unused receipt ID; never invents them. No Git, ID allocation, old-volume
unit QA, M6/PROJECT acceptance, prose writes, or historical build replay.
"""
from __future__ import annotations
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import csv, importlib.util, io, json, re, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True

PREVIEW = Path(__file__).resolve().with_name('preview_v10_m5_inputs_r2.py')
PREVIEW_SHA = '44F6F0B3A119AEDC2166332F43E8CE43F37A830B4DC980F13F3002580971DDA7'
import hashlib
if hashlib.sha256(PREVIEW.read_bytes()).hexdigest().upper() != PREVIEW_SHA:
    raise RuntimeError('Exact V10 scoped preview dependency changed')
spec = importlib.util.spec_from_file_location('v10_content_primitives', PREVIEW)
q = importlib.util.module_from_spec(spec); spec.loader.exec_module(q)
v, require, digest = q.v, q.require, q.digest
SCOPE = 'TR-V10'
PRODUCER = None  # Root supplies the actual later P; not assigned by preparation.
MANIFEST = None  # Root/P bind the actual retained domain path at freeze.
MANIFEST_SHA = None  # Bound only from actual root/P freeze arguments, not during preparation.
SUBJECT = None  # Recovered from the actual SHA-bound final manifest at intake.
DOSSIER = None
MANIFEST_KEYS = q.v5.MANIFEST_KEYS + ('volume_metadata_input','current_required_successors','final_current_successors')
PRIOR = json.loads(r'''[
  {
    "scope_id": "TR-V01",
    "manifest_path": "data/editorial/m5/local-20261028/v01-eight/volume-input-manifest-reference-corrected.json",
    "manifest_sha256": "22A5ED2F0105695D004054173C11B505401EBE631D0B9796E0CE19FDB69E6E49",
    "manifest_bytes": 24492,
    "subject_sha256": "BF266D2220924A61E93CF43C5359F1C3062A9AECC49E4D70D19EA2F10773448C",
    "receipt": {
      "receipt_id": "RCP-20261028-0001",
      "task_id": "/root/complete_su220_draft",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V01",
      "input_sha256": "22A5ED2F0105695D004054173C11B505401EBE631D0B9796E0CE19FDB69E6E49",
      "output_path": "data/editorial/m5/local-20261028/v01-eight/volume-producer-reference-correction.md",
      "output_sha256": "96BBA3A06E0DA5A66F2C70995A3B40930CD4E693EB66292BC21DEE421D9F336E",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-28T00:52:35Z",
      "notes": "Actual TR-V01 M5 producer; 56 draft units/1951 paragraphs; not M6 or PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-V02",
    "manifest_path": "data/editorial/m5/local-20261028/v02-119-125/volume-input-manifest-su112-successor.json",
    "manifest_sha256": "711E72A0B7274E9B3FB87063C57B43E9D5D8A1138AA70243990F7818429667E5",
    "manifest_bytes": 42188,
    "subject_sha256": "EB588CD995ECC2CD8107BD9BCF06C64B51FA7F5C1E76715FADF8A4EAF3EA390B",
    "receipt": {
      "receipt_id": "RCP-20261028-0003",
      "task_id": "/root/complete_su220_draft",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V02",
      "input_sha256": "711E72A0B7274E9B3FB87063C57B43E9D5D8A1138AA70243990F7818429667E5",
      "output_path": "data/editorial/m5/local-20261028/v02-119-125/volume-producer-dossier.md",
      "output_sha256": "FCEEAB375EFF9523274C18F82F00E12445A7EBA97BA470839ADEC71BA351172B",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-28T15:18:37Z",
      "notes": "Actual TR-V02 M5 producer;69 draft units/3541 paragraphs; original production responsibilities inherited; not M6/PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-V03",
    "manifest_path": "data/editorial/m5/local-20261028/v03-180-184/volume-input-manifest-root-successor.json",
    "manifest_sha256": "1BA52D097D366B15BC274BE0A8DA53CD90BC56994D7E5592F6F305991264359D",
    "manifest_bytes": 35478,
    "subject_sha256": "39905F984E791211EF8F8DE19645B2A8FA135E979F67329B23C8016667110472",
    "receipt": {
      "receipt_id": "RCP-20261028-0004",
      "task_id": "/root/complete_su219_221_drafts",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V03",
      "input_sha256": "1BA52D097D366B15BC274BE0A8DA53CD90BC56994D7E5592F6F305991264359D",
      "output_path": "data/editorial/m5/local-20261028/v03-180-184/producer-registration.md",
      "output_sha256": "117481FD6C50678D0FB18946BF1DD775A5622DA91CC3CDB7D940C2D80189EF3E",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-28T20:22:24Z",
      "notes": "Actual TR-V03 M5 producer;60 draft units/4164 paragraphs; original production responsibilities inherited; not M6/PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-V04",
    "manifest_path": "data/editorial/m5/local-20261028/v04-366-373/volume-input-manifest.json",
    "manifest_sha256": "CD5FC85B559E150FF6F1B7048DA67A954E516127392361D2843DF13E7B91EFC0",
    "manifest_bytes": 102495,
    "subject_sha256": "4C99129878AF664B8D0F9797CE4BEBC53FB6C5FD0A017683F93C2F101848E447",
    "receipt": {
      "receipt_id": "RCP-20261028-0005",
      "task_id": "/root/draft_su228_230_scenes",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V04",
      "input_sha256": "CD5FC85B559E150FF6F1B7048DA67A954E516127392361D2843DF13E7B91EFC0",
      "output_path": "data/editorial/m5/local-20261028/v04-366-373/producer-registration.md",
      "output_sha256": "EDED7BD778BD61F95000D84825218777861597AA47898F4F05893B62CC0E34EB",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-28T21:30:21Z",
      "notes": "Actual TR-V04 M5 producer;205 draft units/14276 paragraphs; original production responsibilities inherited; not M6/PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-V05",
    "manifest_path": "data/editorial/m5/local-20261028/v05-455-457/volume-input-manifest.json",
    "manifest_sha256": "6AF6DFBC7653929CB2DA129549E13D0AB11B82EE09F08BB79DFCF6A1DB6348A6",
    "manifest_bytes": 36634,
    "subject_sha256": "E8B276269793E103EEC7D877DA8BFFD2B4A33BAB73484E094ADFD25E2A203E39",
    "receipt": {
      "receipt_id": "RCP-20261029-0001",
      "task_id": "/root/draft_su228_230_scenes",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V05",
      "input_sha256": "6AF6DFBC7653929CB2DA129549E13D0AB11B82EE09F08BB79DFCF6A1DB6348A6",
      "output_path": "data/editorial/m5/local-20261028/v05-455-457/volume-producer-dossier.md",
      "output_sha256": "149EA9C7BD03E4DBB27D1B563DB61D9F476EDC1E1020559FA32D777D3FDC2D6B",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-29T00:48:54Z",
      "notes": "Actual TR-V05 M5 producer;67 draft units/4267 paragraphs; original production responsibilities inherited; not M6/PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-META",
    "manifest_path": "data/editorial/m5/local-20261028/metadata/input-manifest.json",
    "manifest_sha256": "F066D51B08B8F746810217B14F5CFCFA835C372DC7A317DE5137A4CE81E973FA",
    "manifest_bytes": 21808,
    "subject_sha256": "2EAC5F9D38BD7E9C3759AF4F03197CD2651BC795161143BDDD496DE79BFAC8B2",
    "receipt": {
      "receipt_id": "RCP-20261028-0002",
      "task_id": "/root/draft_m5_metadata",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-META",
      "input_sha256": "F066D51B08B8F746810217B14F5CFCFA835C372DC7A317DE5137A4CE81E973FA",
      "output_path": "data/editorial/m5/local-20261028/metadata/production-notes.md",
      "output_sha256": "2FEFF6B64A53DED33D29E84D9B0FEA3DEFE0FBB0D1CFEFCF940CB088859CD788",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-28T01:07:48Z",
      "notes": "Actual TR-META M5 producer; 23 metadata source items, draft only; no M6 or PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-V06",
    "manifest_path": "data/editorial/m5/local-20261029/v06-642-643/volume-input-manifest-r2.json",
    "manifest_sha256": "F3A03B1E3D0FB8A851ECA6725BB2EEAE628CB9EBFBC403B6B6D7D6BA07E383BE",
    "manifest_bytes": 116151,
    "subject_sha256": "5B4BE013D14EB9DA5E1C765F64C28475F08B469CF5F45EB9BE0E301537D2CBD6",
    "receipt": {
      "receipt_id": "RCP-20261029-0002",
      "task_id": "/root/complete_su220_draft",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V06",
      "input_sha256": "F3A03B1E3D0FB8A851ECA6725BB2EEAE628CB9EBFBC403B6B6D7D6BA07E383BE",
      "output_path": "data/editorial/m5/local-20261029/v06-642-643/volume-producer-dossier.md",
      "output_sha256": "8EECB3E1C13872458C748D3B9DEF19EA7EE38B94B73B412AF92C856856466ADF",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-29T13:52:19Z",
      "notes": "Actual TR-V06 M5 producer;186 draft units/11434 paragraphs; direct58/3587 inherited128/7847; original authors retained; not M6/PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-V07",
    "manifest_path": "data/editorial/m5/local-20261029/v07-860-867/volume-input-manifest-r2.json",
    "manifest_sha256": "0660E2FC543D03B0A707979589526081802F1C5A14ACC739D20BD3596FAAF2A6",
    "manifest_bytes": 141288,
    "subject_sha256": "308CDFC4F27FD7B18175883DD61DEDFE39F1CFC619E0E09CD5FAA8937E6F824B",
    "receipt": {
      "receipt_id": "RCP-20261029-0003",
      "task_id": "/root/complete_su220_draft",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V07",
      "input_sha256": "0660E2FC543D03B0A707979589526081802F1C5A14ACC739D20BD3596FAAF2A6",
      "output_path": "data/editorial/m5/local-20261029/v07-860-867/volume-producer-dossier.md",
      "output_sha256": "86DE9E30F5BDB66AA9E7E06E335135335D896CDEB2BF16BB472361BABD1EC90C",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-29T23:36:41Z",
      "notes": "Actual TR-V07 M5 producer;231 draft units/13152 paragraphs; direct56/3280 inherited175/9872; original authors retained; not M6/PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-V08",
    "manifest_path": "data/editorial/m5/local-20261030/v08-1067-1074/volume-input-manifest-r2.json",
    "manifest_sha256": "70B1814BBC29F55144942AE29BDF43E2B110BB198A194E60987AE93A13AA0559",
    "manifest_bytes": 153273,
    "subject_sha256": "1AE64151516F3EFEA683B2A8B6494A73F65CA4BBE7A087287B731CD33D37C998",
    "receipt": {
      "receipt_id": "RCP-20261030-0001",
      "task_id": "/root/complete_su219_221_drafts",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V08",
      "input_sha256": "70B1814BBC29F55144942AE29BDF43E2B110BB198A194E60987AE93A13AA0559",
      "output_path": "data/editorial/m5/local-20261030/v08-1067-1074/volume-producer-dossier.md",
      "output_sha256": "C64A9DF5D8BA7786E7757AD3B00B233BF4239C10EF3627E5A99727F99C9C02E6",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-30T12:30:23Z",
      "notes": "Actual TR-V08 M5 producer;248 draft units/13911 paragraphs; direct72/4115 inherited176/9796; original authors retained; not M6/PROJECT acceptance."
    }
  },
  {
    "scope_id": "TR-V09",
    "manifest_path": "data/editorial/m5/local-20261030/v09-1459-1467/volume-input-manifest-r3.json",
    "manifest_sha256": "155AA26C7A8B5BC35C34E93095181A5C2E2A8059E34CB1A330DBFB65C187BD27",
    "manifest_bytes": 2344337,
    "subject_sha256": "162FF3757F3254F51A2996394F59BA90338A9A5AA47386526B9DF54B38BCAA84",
    "receipt": {
      "receipt_id": "RCP-20261031-0001",
      "task_id": "/root/resume_1307_1314_drafts",
      "role": "producer",
      "stage": "M5",
      "scope_id": "TR-V09",
      "input_sha256": "155AA26C7A8B5BC35C34E93095181A5C2E2A8059E34CB1A330DBFB65C187BD27",
      "output_path": "data/editorial/m5/local-20261030/v09-1459-1467/volume-producer-dossier.md",
      "output_sha256": "CBC6B50B9A5FC84811865B0ED29FA0CCD1D7AF603174A98B06A8CD2C75844818",
      "review_of_receipt_id": "",
      "context_policy": "full-context",
      "status": "completed",
      "created_at": "2026-10-31T08:40:12Z",
      "notes": "Actual TR-V09 M5 producer;345 draft units/19134 paragraphs; direct34/1887 inherited311/17247; original authors retained; not M6/PROJECT acceptance."
    }
  }
]''')
PRESERVED = tuple(x['scope_id'] for x in PRIOR)
# These unchanged substantive dossiers are the real inherited prose behind
# existing thin registration interfaces, not newly signed substitutes.
PRIOR_LITERARY = [
 {'path':'data/editorial/m5/local-20261028/v01-eight/volume-producer-dossier.md','sha256':'121F752180A9109139D3776E9E51161CAE8E7C75B40871E6BC97499C25E7F099','bytes':24248},
 q.v5.V03_LITERARY_DOSSIER, q.v5.V04_LITERARY_DOSSIER,
]
STAGE_KEYS = {'status','producer_receipt_id','review_receipt_id','adjudication_receipt_id','dossier_path','updated_at','notes'}

def frozen_arguments(args):
    require(args.producer_task_id==q.ACTUAL_PRODUCER,'True V10 volume P differs from root designation')
    require(args.input_manifest_path==q.DOMAIN,'Root must bind exact retained V10 manifest domain')
    require(args.dossier_path==str(Path(args.input_manifest_path).parent/'volume-producer-dossier.md'),'Real V10 literary dossier must use same formal volume/local domain')
    for name in ('input_sha256','dossier_sha256'):
        require(re.fullmatch(r'[A-F0-9]{64}', getattr(args,name) or ''), 'Malformed frozen --'+name.replace('_','-'))
    require(re.fullmatch(r'RCP-[0-9]{8}-[0-9]{4}',args.receipt_id or ''), 'Malformed real root-allocated receipt ID')
    require(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',args.confirmed_at or ''), 'Actual freeze must be UTC seconds')
    freeze = datetime.strptime(args.confirmed_at,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    require(freeze <= datetime.now(timezone.utc), 'Future producer freeze is not actual')

def frozen_dossier(p, inputs, args, subject):
    raw = inputs.read(args.dossier_path)
    require(digest(raw) == args.dossier_sha256, 'Frozen real dossier SHA differs')
    text = raw.decode('utf-8')
    for key,expected in {'task_id':args.producer_task_id,'role':'producer','stage':'M5','scope_id':SCOPE,
            'input_sha256':args.input_sha256,'formal_target':args.dossier_path,'confirmed_at_utc':args.confirmed_at,
            'subject_sha256':subject}.items():
        require(p._pipeline_governance._parse_dossier_scalar_field(text,key) == expected, 'Frozen dossier field differs: '+key)
    require(p.read_dossier_subject_sha256(p.Path(inputs.path(args.dossier_path))) == subject, 'Native dossier subject differs')

def control_shape(control, expected_scopes, produced):
    require(set(control) == {'schema_version','packages','notes'} and control['schema_version']==1
            and isinstance(control['notes'],str), 'Malformed existing package control')
    require([x['scope_id'] for x in control['packages']] == [x['scope_id'] for x in expected_scopes], 'Expected14 derived package scopes/order')
    for row, scope in zip(control['packages'],expected_scopes):
        require(set(row)=={'scope_id','kind','m5','m6','notes'} and row['kind']==scope['kind'] and isinstance(row['notes'],str), 'Package shape/kind differs')
        for key in ('m5','m6'):
            stage=row[key]
            require(set(stage)==STAGE_KEYS and isinstance(stage['notes'],str), 'Stage keys/notes differ')
        require(row['m6']['status']=='not-started' and all(row['m6'][k] is None for k in STAGE_KEYS-{'status','notes'}), 'M6 changed or active')
        stage=row['m5']; active=row['scope_id'] in produced
        require(stage['status']==('produced' if active else 'not-started'), 'Unexpected active/stale M5 scope '+row['scope_id'])
        require(stage['review_receipt_id'] is None and stage['adjudication_receipt_id'] is None, 'M5 must not invent C/A')
        if not active:
            require(all(stage[k] is None for k in STAGE_KEYS-{'status','notes'}), 'Not-started M5 has evidence')
        else:
            require(all(isinstance(stage[k],str) and stage[k] for k in ('producer_receipt_id','dossier_path','updated_at')), 'Produced M5 missing evidence')

def candidate_control(before, args, responsibility):
    candidate=deepcopy(before); row=next(x for x in candidate['packages'] if x['scope_id']==SCOPE)
    row['m5'].update(status='produced',producer_receipt_id=args.receipt_id,dossier_path=args.dossier_path,updated_at=args.confirmed_at,
        notes=f"Actual volume producer completed; exact136-unit draft/8010 paragraphs only; direct{responsibility['direct_units']}/{responsibility['direct_paragraphs']} inherited{responsibility['inherited_units']}/{responsibility['inherited_paragraphs']}; original authors retained; no M6 or whole-book M5 acceptance.")
    require([x for x in candidate['packages'] if x['scope_id']!=SCOPE]==[x for x in before['packages'] if x['scope_id']!=SCOPE], 'Other package control changed')
    require(row['m6']==next(x for x in before['packages'] if x['scope_id']==SCOPE)['m6'], 'V10 M6 changed')
    return candidate

def no_duplicate(registry_raw, control, receipt_id):
    rows=list(csv.DictReader(io.StringIO(registry_raw.decode('utf-8')),delimiter='\t'))
    require(receipt_id not in {x['receipt_id'] for x in rows}, 'Root receipt ID is already registered')
    require(not any(x['stage']=='M5' and x['scope_id']==SCOPE and x['role']=='producer' for x in rows), 'V10 producer already registered')
    require(next(x for x in control['packages'] if x['scope_id']==SCOPE)['m5']['status']=='not-started', 'V10 already active; no replacement/force mode')
    return rows

def preserved_inputs(p, inputs, control, registry_rows, plan):
    by_id={x['receipt_id']:x for x in registry_rows}; manifests={}
    for binding in PRIOR:
        expected=binding['receipt']; require(by_id.get(expected['receipt_id'])==expected, 'Existing receipt bytes/fields differ: '+binding['scope_id'])
        stage=next(x for x in control['packages'] if x['scope_id']==binding['scope_id'])['m5']
        require(stage['producer_receipt_id']==expected['receipt_id'] and stage['dossier_path']==expected['output_path']
                and stage['updated_at']==expected['created_at'], 'Existing produced control binding differs')
        raw=inputs.read(binding['manifest_path'])
        require((digest(raw),len(raw))==(binding['manifest_sha256'],binding['manifest_bytes']), 'Existing retained manifest differs')
        manifest=json.loads(raw); require(manifest['m5_subject_sha256']==binding['subject_sha256'], 'Existing manifest subject differs')
        output=inputs.read(expected['output_path']);require(digest(output)==expected['output_sha256'],'Existing dossier differs')
        manifests[binding['scope_id']]=manifest
    for binding in PRIOR_LITERARY: inputs.check(binding)
    metadata=manifests['TR-META']; inputs.check(metadata['output'])
    expected_scopes=p.translation_work_package_scopes(plan,metadata['source_metadata'])
    require(len(expected_scopes)==14,'Expected14 derived packages')
    # Check unchanged scope membership against the accepted manifest, without
    # repeating old unit QA or treating old build strings as live dependencies.
    for binding in PRIOR:
        scope=next(x for x in expected_scopes if x['scope_id']==binding['scope_id'])
        require(manifests[binding['scope_id']]['scope']==scope, 'Retained prior package membership differs')
    return expected_scopes

def validate_scoped_receipts(p,inputs,control,registry_raw,args):
    selected=[x['receipt']['receipt_id'] for x in PRIOR]+[args.receipt_id]
    def read_bound(name):
        return registry_raw if name==v.REGISTRY else inputs.read(name)
    receipts=p._pipeline_governance.validate_selected_task_receipts(selected,workspace_root=p.Path(inputs.root),byte_reader=read_bound)
    require(receipts['valid'] and set(receipts['validated_output_receipt_ids'])==set(selected), 'Native selected receipt validation: '+repr(receipts['errors']))
    for scope_id,subject in [(x['scope_id'],x['subject_sha256']) for x in PRIOR]+[(SCOPE,SUBJECT)]:
        stage=next(x for x in control['packages'] if x['scope_id']==scope_id)['m5']
        report=p.validate_codex_artifact_receipts(stage,receipts,stage='M5',scope_id=scope_id,producer_required=True,subject_sha256=subject)
        require(report['valid'], 'Native scoped M5 receipt: '+scope_id+' '+repr(report['errors']))
    return receipts

def compare_frozen_manifest(inputs,args,generated):
    raw=inputs.read(args.input_manifest_path)
    require(digest(raw)==args.input_sha256,'Frozen final manifest SHA differs')
    manifest=json.loads(raw)
    q.validate_r2_manifest(inputs,manifest)
    require(manifest['proposed_domain_path']==args.input_manifest_path,'Retained final manifest domain differs')
    for key in MANIFEST_KEYS:
        require(manifest[key]==generated[key],'Frozen final manifest differs from actual V10 state: '+key)
    return manifest

def main():
    global MANIFEST_SHA, SUBJECT, PRODUCER, MANIFEST, DOSSIER
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',required=True)
    parser.add_argument('--producer-task-id',required=True)
    parser.add_argument('--input-manifest-path',required=True)
    parser.add_argument('--input-sha256',required=True)
    parser.add_argument('--dossier-path',required=True)
    parser.add_argument('--dossier-sha256',required=True)
    parser.add_argument('--confirmed-at',required=True,help='Actual P UTC freeze, not tool time')
    parser.add_argument('--receipt-id',required=True,help='Unused real ID separately allocated by root')
    parser.add_argument('--executor-task-id',help='Explicit actual executor declaration; execute is reserved to /root')
    parser.add_argument('--execute',action='store_true',help='Root-only explicit atomic registry/control transaction')
    args=parser.parse_args();require(not args.execute or args.executor_task_id=='/root','Only declared actual /root executor may execute; no helper formal writes');frozen_arguments(args);root=Path(args.repo).resolve()
    PRODUCER,MANIFEST,DOSSIER=args.producer_task_id,args.input_manifest_path,args.dossier_path
    MANIFEST_SHA = args.input_sha256
    actual_manifest = (root / MANIFEST).read_bytes()
    require(digest(actual_manifest) == MANIFEST_SHA, 'Actual final manifest differs from real root/P freeze')
    SUBJECT = json.loads(actual_manifest)['m5_subject_sha256']
    require(re.fullmatch(r'[A-F0-9]{64}', SUBJECT or ''), 'Malformed actual manifest subject')
    with tempfile.TemporaryDirectory(prefix='v10-root-candidate-') as directory:
        temp=Path(directory)
        p,inputs,corpus,plan,qa,selected,status_raw,generated=q.content_candidate(root,temp,PRODUCER,args.input_manifest_path)
        require(generated['m5_subject_sha256']==SUBJECT,'Actual current V10 subject drift')
        responsibility=generated['production_responsibility']
        require(responsibility['direct_units']+responsibility['inherited_units']==136 and responsibility['direct_paragraphs']+responsibility['inherited_paragraphs']==8010,'Real P direct/inherited partition differs')
        manifest=compare_frozen_manifest(inputs,args,generated)
        frozen_dossier(p,inputs,args,SUBJECT)
        before_registry=(root/v.REGISTRY).read_bytes();before_control=(root/v.CONTROL).read_bytes();control=json.loads(before_control)
        old_rows=no_duplicate(before_registry,control,args.receipt_id)
        scopes=preserved_inputs(p,inputs,control,old_rows,plan);control_shape(control,scopes,set(PRESERVED))
        receipt={'receipt_id':args.receipt_id,'task_id':args.producer_task_id,'role':'producer','stage':'M5','scope_id':SCOPE,
            'input_sha256':args.input_sha256,'output_path':args.dossier_path,'output_sha256':args.dossier_sha256,
            'review_of_receipt_id':'','context_policy':'full-context','status':'completed','created_at':args.confirmed_at,
            'notes':f"Actual TR-V10 M5 producer;136 draft units/8010 paragraphs; direct{responsibility['direct_units']}/{responsibility['direct_paragraphs']} inherited{responsibility['inherited_units']}/{responsibility['inherited_paragraphs']}; original authors retained; not M6/PROJECT acceptance."}
        incoming=temp/'incoming.tsv';incoming.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER,[receipt]),encoding='utf-8',newline='')
        candidate_registry=temp/'registry.tsv';candidate_registry.write_bytes(before_registry)
        appended=p.assemble_task_receipts(p.Path(incoming),registry_path=p.Path(candidate_registry))
        require(appended['valid'] and set(appended['validated_output_receipt_ids'])=={args.receipt_id},'Native temporary receipt assembler rejected candidate')
        new_registry=candidate_registry.read_bytes();require(new_registry.startswith(before_registry),'Existing registry prefix changed')
        candidate=candidate_control(control,args,responsibility);control_shape(candidate,scopes,set(PRESERVED)|{SCOPE})
        candidate_raw=(json.dumps(candidate,ensure_ascii=False,indent=2)+'\n').encode()
        validate_scoped_receipts(p,inputs,candidate,new_registry,args)
        payloads={p.Path(root/v.REGISTRY):new_registry,p.Path(root/v.CONTROL):candidate_raw}
        require(p._prepare_install_evidence_handoff(payloads,None) is None,'Unexpected retired alias handoff')
        def verify_inputs():
            q.verify_code_dependencies();q.import_locked_pipeline(root);inputs.verify();require(q.selected_status(inputs)==status_raw,'V10 selected ledger drift')
        verify_inputs();require((root/v.REGISTRY).read_bytes()==before_registry and (root/v.CONTROL).read_bytes()==before_control,'Formal registry/control drift')
        summary={'executed':bool(args.execute),'actual_executor_task_id_declared':args.executor_task_id,'tooling_author_task_id':q.TECHNICAL_TOOL_AUTHOR_TASK_ID,'actual_volume_producer_task_id':args.producer_task_id,'scope_id':SCOPE,'units':136,'paragraphs':8010,'required_titles':136,
            'm5_subject_sha256':SUBJECT,'manifest_sha256':args.input_sha256,'receipt_id':args.receipt_id,
            'direct_units':responsibility['direct_units'],'direct_paragraphs':responsibility['direct_paragraphs'],'inherited_units':responsibility['inherited_units'],'inherited_paragraphs':responsibility['inherited_paragraphs'],
            'preserved_produced_scopes':list(PRESERVED),'m5_produced_packages':11,'m5_complete':False,'m6_complete':False,
            'm6_reviewed_packages':0,'m6_approved_packages':0,
            'validation_scope':'Native V10 unit QA + native eleven selected producer receipts; exact ten prior receipt/manifest/dossier preservation. No old unit QA or all-volume package QA asserted.',
            'registry_sha256':digest(new_registry),'control_sha256':digest(candidate_raw)}
        if args.execute:
            def verify():
                for path,body in payloads.items():require(path.read_bytes()==body,'Installed bytes differ: '+str(path))
                verify_inputs();control_shape(json.loads((root/v.CONTROL).read_bytes()),scopes,set(PRESERVED)|{SCOPE})
                validate_scoped_receipts(p,inputs,candidate,(root/v.REGISTRY).read_bytes(),args)
            p._atomic_replace_file_set(payloads,verify=verify)
        print(json.dumps(summary,ensure_ascii=False,sort_keys=True))

if __name__=='__main__': main()
