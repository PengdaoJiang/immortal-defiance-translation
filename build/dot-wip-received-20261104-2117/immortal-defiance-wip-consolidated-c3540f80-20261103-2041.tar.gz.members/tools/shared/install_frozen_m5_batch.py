#!/usr/bin/env python3
# Temporary root-only wrapper around existing pipeline atomic installation.
# Run from the authorized checkout with one exact frozen-input spec JSON path.

import sys,json,csv,io,hashlib,re
from pathlib import Path
from datetime import datetime,timezone

def _storage_pouch_regression_preflight(document, source_paragraphs):
 # Body segments only: source and English must belong to this exact segment.
 source_by_id={para.paragraph_id:para.zh_critical for para in source_paragraphs}
 for number,seg in enumerate(document['segments'],1):
  match=re.search(r'\bbags?\s+of\s+holding\b',seg['en'],re.IGNORECASE)
  if match is None:continue
  anchors=[pid for pid in seg['source_paragraph_ids'] if '储物袋' in source_by_id[pid]]
  if anchors:
   raise ValueError(
    f"Storage-pouch regression: {document['source_unit_id']} segment {number} "
    f"({', '.join(anchors)}): source contains 储物袋 but English uses {match.group()!r}; "
    "return to the original producer for storage pouch(s). No automatic replacement.")

def _thunder_immortal_hall_regression_preflight(document, source_paragraphs):
 # One already-adjudicated root only; never match across different segments.
 source_by_id={para.paragraph_id:para.zh_critical for para in source_paragraphs}
 for number,seg in enumerate(document['segments'],1):
  match=re.search(r'\bThunder\s+Immortal\s+Hall\b',seg['en'],re.IGNORECASE)
  if match is None:continue
  anchors=[pid for pid in seg['source_paragraph_ids'] if '雷仙殿' in source_by_id[pid]]
  if anchors:
   raise ValueError(
    f"Thunder-Immortal-Hall regression: {document['source_unit_id']} segment {number} "
    f"({', '.join(anchors)}): source contains 雷仙殿 but English uses {match.group()!r}; "
    "return to the original producer for Hall of the Thunder Immortals. No automatic replacement.")

def _thunder_immortal_realm_regression_preflight(document, source_paragraphs):
 # Only this confirmed root; no generic immortal-realm or cross-segment rule.
 source_by_id={para.paragraph_id:para.zh_critical for para in source_paragraphs}
 for number,seg in enumerate(document['segments'],1):
  match=re.search(r'\bThunder\s+Immortal\s+Realm\b',seg['en'],re.IGNORECASE)
  if match is None:continue
  anchors=[pid for pid in seg['source_paragraph_ids'] if '雷之仙界' in source_by_id[pid]]
  if anchors:
   raise ValueError(
    f"Thunder-Immortal-Realm regression: {document['source_unit_id']} segment {number} "
    f"({', '.join(anchors)}): source contains the confirmed thunder-realm root but English uses {match.group()!r}; "
    "return to the original producer for Immortal Realm of Thunder / Thunder Realm within the approved scope. No automatic replacement.")

def _tianyun_school_regression_preflight(document, source_paragraphs):
 # Exact accepted school owner + complete rejected English name; body only.
 source_by_id={para.paragraph_id:para.zh_critical for para in source_paragraphs}
 for number,seg in enumerate(document['segments'],1):
  match=re.search(r'\bHeavenly\s+Fortune\s+School\b',seg['en'],re.IGNORECASE)
  if match is None:continue
  anchors=[pid for pid in seg['source_paragraph_ids'] if '天运宗' in source_by_id[pid]]
  if anchors:
   raise ValueError(
    f"Tianyun-School regression: {document['source_unit_id']} segment {number} "
    f"({', '.join(anchors)}): source contains 天运宗 but English uses {match.group()!r}; "
    "return to the original producer for Tianyun School. No automatic replacement.")

def _tianyunzi_regression_preflight(document, source_paragraphs):
 # Only source-local personal uses with no other 天运 owner/sense in the segment.
 # Mixed person/place/school segments deliberately remain outside this guard.
 source_by_id={para.paragraph_id:para.zh_critical for para in source_paragraphs}
 for number,seg in enumerate(document['segments'],1):
  texts=[source_by_id[pid] for pid in seg['source_paragraph_ids']]
  anchors=[pid for pid in seg['source_paragraph_ids'] if '天运子' in source_by_id[pid]]
  joined='\n'.join(texts)
  # Avoid treating school followers / descendants / similar noun extensions as a person.
  if (not anchors or '天运' in joined.replace('天运子','')
      or re.search(r'天运子[弟孙女嗣民侄]',joined)):continue
  match=re.search(r'\bHeavenly\s+Fortune\b(?!\s+(?:Planet|School)\b)',seg['en'],re.IGNORECASE)
  if match is None:continue
  raise ValueError(
   f"Tianyunzi regression: {document['source_unit_id']} segment {number} "
   f"({', '.join(anchors)}): the segment's 天运 source is personal 天运子 only, "
   f"but English uses {match.group()!r} without a Planet/School head; "
   "return to the original producer for Tianyunzi. No automatic replacement.")

def _qingshui_regression_preflight(document, source_paragraphs):
 # Only this confirmed spaced-name regression; no generic water-word rule.
 source_by_id={para.paragraph_id:para.zh_critical for para in source_paragraphs}
 for number,seg in enumerate(document['segments'],1):
  match=re.search(r'\bQing\s+Shui\b',seg['en'],re.IGNORECASE)
  if match is None:continue
  anchors=[pid for pid in seg['source_paragraph_ids'] if '清水' in source_by_id[pid]]
  if anchors:
   raise ValueError(
    f"Qingshui regression: {document['source_unit_id']} segment {number} "
    f"({', '.join(anchors)}): source contains 清水 but English uses {match.group()!r}; "
    "return to the original producer for the accepted Qingshui root. No automatic replacement.")

def _original_spirit_regression_preflight(document, source_paragraphs):
 # Confirmed 元神 root only: same-segment source anchors and English body.
 source_by_id={para.paragraph_id:para.zh_critical for para in source_paragraphs}
 for number,seg in enumerate(document['segments'],1):
  match=re.search(r'\b(?:(?:primal|primordial)[\s\-‐‑]+spirits?|origin[\s\-‐‑]+souls?)\b',seg['en'],re.IGNORECASE)
  if match is None:continue
  anchors=[pid for pid in seg['source_paragraph_ids'] if '元神' in source_by_id[pid]]
  if anchors:
   raise ValueError(
    f"Original-spirit regression: {document['source_unit_id']} segment {number} "
    f"({', '.join(anchors)}): same-segment 元神 source anchor with a confirmed rejected English root; "
    "return to the original producer for the approved original spirit(s) root or a documented local exception. No automatic replacement.")

root=Path.cwd();sys.path.insert(0,str(root))
from scripts import novel_pipeline as p
import jsonschema
spec=json.loads(Path(sys.argv[1]).read_text())
_,_,_,_,corpus,_=p._current_corpus_for_assembly()
units={u.source_unit_id:u for u in corpus.units}
status=root/'data/alignment/status.tsv'; old=status.read_bytes()
reader=csv.DictReader(io.StringIO(old.decode()),delimiter='\t');head=reader.fieldnames;rows=list(reader)
payloads={};added=[]
for f in spec['files']:
 b=Path(f['source']).read_bytes()
 assert hashlib.sha256(b).hexdigest().upper()==f['sha256'].upper()
 t=root/f['target']
 if t.exists():
  before=t.read_bytes()
  if f['target'] in spec.get('replacements',{}):
   assert hashlib.sha256(before).hexdigest().upper()==spec['replacements'][f['target']],str(t)
  else:assert b.startswith(before),str(t)
 payloads[t]=b
schema=json.loads((root/'schemas/translation-unit.schema.json').read_text())
for target in spec.get('replacements',{}):
 d=json.loads(payloads[root/target]);jsonschema.Draft202012Validator(schema).validate(d);u=units[d['source_unit_id']]
 assert d['source_critical_sha256']==u.critical_sha256 and d['status']=='draft'
 source=[x for x in corpus.paragraphs if x.source_unit_id==u.source_unit_id]
 expected=[x.paragraph_id for x in source]
 assert expected==[z for seg in d['segments']for z in seg['source_paragraph_ids']]
 assert all(seg['en'].strip() for seg in d['segments'])
 _storage_pouch_regression_preflight(d,source)
 _thunder_immortal_hall_regression_preflight(d,source)
 _thunder_immortal_realm_regression_preflight(d,source)
 _tianyun_school_regression_preflight(d,source)
 _tianyunzi_regression_preflight(d,source)
 _qingshui_regression_preflight(d,source)
 _original_spirit_regression_preflight(d,source)
for rec in spec['units']:
 sid=rec['id']; t=root/'translation/en/units'/(sid+'.json')
 assert not t.exists() and not any(r['source_unit_id']==sid for r in rows)
 d=json.loads(payloads[t]);jsonschema.Draft202012Validator(schema).validate(d)
 u=units[sid];assert d['source_critical_sha256']==u.critical_sha256 and d['status']=='draft'
 source=[x for x in corpus.paragraphs if x.source_unit_id==sid]
 expected=[x.paragraph_id for x in source]
 actual=[z for seg in d['segments'] for z in seg['source_paragraph_ids']]
 assert expected==actual and len(d['segments'])==u.paragraph_count
 assert all(seg['en'].strip() for seg in d['segments'])
 _storage_pouch_regression_preflight(d,source)
 _thunder_immortal_hall_regression_preflight(d,source)
 _thunder_immortal_realm_regression_preflight(d,source)
 _tianyun_school_regression_preflight(d,source)
 _tianyunzi_regression_preflight(d,source)
 _qingshui_regression_preflight(d,source)
 _original_spirit_regression_preflight(d,source)
 label=str(u.declared_start) if u.declared_start==u.declared_end else f'{u.declared_start}-{u.declared_end}'
 if u.declared_occurrence>1:label+='#'+str(u.declared_occurrence)
 added.append(dict(zip(head,[sid,u.volume_id,label,'draft',u.critical_sha256,datetime.now(timezone.utc).isoformat(),rec['notes']])))
s=io.StringIO();w=csv.DictWriter(s,fieldnames=head,delimiter='\t',lineterminator='\n');w.writerows(added)
payloads[status]=old+s.getvalue().encode()
def verify():
 for t,b in payloads.items():assert t.read_bytes()==b
p._atomic_replace_file_set(payloads,verify=verify)
files=list((root/'translation/en/units').glob('SU-*.json'))
print('Installed', [r['source_unit_id']for r in added], 'formal',len(files),sum(len(json.loads(f.read_text())['segments'])for f in files))

