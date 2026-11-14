from pathlib import Path
import json,hashlib,re
b=Path(__file__).parents[1]
out=b/'current-forms-01';out.mkdir(exist_ok=True);(out/'units').mkdir(exist_ok=True)
H=lambda z:hashlib.sha256(z).hexdigest().upper()
src=json.loads((b/'source-reading.json').read_text())
source={p['paragraph_id']:p for p in src['paragraphs']}
expected={1679:[2,3,5,10,11,12,29,40,50],1680:[10,17,29],1681:[22,29,36,37],1682:[2,23],1683:[16,25,26,28]}
rows=[];unitrows=[]
for u,ns in expected.items():
 uid=f'SU-{u:06d}';p=b/('final' if u<1682 else 'candidates')/(uid+'.json');raw=p.read_bytes();d=json.loads(raw)
edits=[];newd=json.loads(raw)
forbidden='Li Guang' # localized matching below, never a global replace
for u,ns in expected.items():
 uid=f'SU-{u:06d}';p=b/('final' if u<1682 else 'candidates')/(uid+'.json');raw=p.read_bytes();d=json.loads(raw);newd=json.loads(raw);edits=[]
 for n in ns:
  s=d['segments'][n-1];pid=f'{uid}-P{n:04d}';assert s['source_paragraph_ids']==[pid];e=s['en'];ee=e;spans=[]
  for term,old,new in [("Li Guang's Bow",'B','b'),("Li Guang's Arrow",'A','a')]:
   for m in re.finditer(re.escape(term),e):spans.append((m.start()+len("Li Guang's "),old,new))
  for m in re.finditer(re.escape("Li Guang's Bow and Arrow"),e):spans.append((m.start()+len("Li Guang's Bow and "),'A','a'))
  assert spans
  encoded=json.dumps(e,ensure_ascii=False).encode();assert raw.count(encoded)==1
  tokenstart=raw.index(encoded)
  for pos,old,new in sorted(spans,reverse=True):
   assert ee[pos]==old;ee=ee[:pos]+new+ee[pos+1:]
   # JSON encoding prefix matters for escaped quote; start at opening quote + serialized prefix
   local=len(json.dumps(e[:pos],ensure_ascii=False)[:-1].encode())
   off=tokenstart+local;assert raw[off:off+1]==old.encode()
   edits.append((off,old,new,pid,pos))
  newd['segments'][n-1]['en']=ee
  state='joint-P50-await-C2-A2' if (u,n)==(1679,50) else ('joint-C01-await-C2-A2' if (u,n)==(1682,23) else 'producer-current-root-restoration')
  rows.append({'source_paragraph_id':pid,'source_critical_sha256':source[pid]['critical_sha256'],'zh_critical':source[pid]['zh_critical'].replace(r'\u3000','　'),'old_en':e,'new_en':ee,'old_en_sha256':H(e.encode()),'new_en_sha256':H(ee.encode()),'status':state,'span_changes':[{'en_character_offset':pos,'old':a,'new':z} for pos,a,z in sorted(spans)],'notes_unchanged':True,'other_segment_fields_unchanged':True})
 arr=bytearray(raw)
 for off,a,z,pid,pos in edits:arr[off]=ord(z)
 newraw=bytes(arr);assert json.loads(newraw)==newd
 inv=bytearray(newraw)
 for off,a,z,pid,pos in edits:assert inv[off]==ord(z);inv[off]=ord(a)
 assert bytes(inv)==raw
 assert len(raw)==len(newraw)
 assert sum(a!=z for a,z in zip(raw,newraw))==len(edits)
 f=out/'units'/(uid+'.json');assert not f.exists();f.write_bytes(newraw)
 unitrows.append({'source_unit_id':uid,'old_status':'formal-installed' if u<1682 else 'candidate-held','old_bytes':len(raw),'old_sha256':H(raw),'new_bytes':len(newraw),'new_sha256':H(newraw),'changed_segment_ids':[f'{uid}-P{n:04d}' for n in ns],'raw_byte_changes':[{'offset':off,'old':a,'new':z,'paragraph_id':pid,'en_character_offset':pos} for off,a,z,pid,pos in sorted(edits)],'raw_inverse_equals_old_entire_file':True,'all_metadata_and_segment_notes_unchanged':True,'all_nonselected_segments_unchanged':True,'new_file_relative':str(f.relative_to(b)),'installation_status':'root replacement-only ready; coverage delta0' if u in (1680,1681) else 'held; awaiting genuine dependent joint chain and/or whole new-draft reception'})
(out/'corrections.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows))
proof={'producer':'/root/resume_1315_1322_drafts','scope':'only SU1676–1683; changed1679–1683','root_instruction':'current approved roots only; preserve old frozen outputs; root sole formal writer','changed_segments':len(rows),'changed_ascii_bytes':sum(len(r['span_changes']) for r in rows),'only_complete_name_heads_changed':True,'all_source_and_title_and_notes_fields_unchanged':True,'touched_locked_joint_ids':['SU-001679-P0050','SU-001682-P0023'],'not_touched_locked_joint_ids':'Every other previously locked carrier paragraph remains byte-identical to its pre-restoration selected whole-file segment; raw proof shows no other offset. In particular SU1683P23/P31 and acceptedP42 unchanged.','units':unitrows}
assert proof['changed_segments']==22 and proof['changed_ascii_bytes']==24
(out/'proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
for f in [out/'corrections.jsonl',out/'proof.json']+sorted((out/'units').glob('*.json')):print(f.relative_to(b),len(f.read_bytes()),H(f.read_bytes()))
