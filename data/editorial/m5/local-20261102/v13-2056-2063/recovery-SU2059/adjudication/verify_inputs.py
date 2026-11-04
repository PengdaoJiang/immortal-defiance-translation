from pathlib import Path
import json, hashlib, sys, dataclasses, copy
import argparse
cli = argparse.ArgumentParser(description="Replay the original SU-002059 input check")
cli.add_argument('--inventory', type=Path, required=True, help='Exact original inventory-2045-2061.json')
args = cli.parse_args()
root=Path.cwd(); repo=root/'immortal-defiance-translation'; rec=root/'recovered-wip'; old=rec/'recovery-candidates/workspace/v13-2056-2063-resumed'; p3=root/'m5-inherit-su2059-p3'; cr=root/'review-unit-2059-recovery-C'; out=root/'adjudicate-unit-2059-recovery-A'
h=lambda x:hashlib.sha256(x).hexdigest().upper()
J=lambda p:json.loads(p.read_text())
locks=[]
def lock(p,expected=None):
 b=p.read_bytes(); s=h(b)
 if expected:assert s==expected.upper(),str(p)
 locks.append({'path':str(p.relative_to(root)),'bytes':len(b),'sha256':s});return s
inv=next(x for x in J(args.inventory) if x['unit']==2059)
for group,base in [('git_evidence',repo),('wip_candidates',rec)]:
 for row in inv[group]:
  p=base/row['path'];lock(p,row['sha256']);assert p.stat().st_size==row['bytes']
expected={cr/'2059-recovery-C.md':'e4ba1b360f68c8c7aa07b77fd47ba91b6146c5c49ddf43b555d67fdd22d9966f',cr/'2059-recovery-C2.md':'9af6716db9cab5e390f1c2d2797609f11d5373c47868235eb9fca447805f1fe8',p3/'SU-002059.candidate.json':'4a51cfdb53afdb3ad20a0e90c08194f976413f5d9adf2424332f9538f3bb5168',p3/'delta-corrected.json':'698923ad099ff49d5cbd89a91797b0af71c4e1a236872076b0e0b3c874b78bc0',p3/'delta-correction.md':'3e34dae9330f99cf0d3c1066d072325bd15f5af5c4afb828881a7f571d981d0b'}
for p,s in expected.items():lock(p,s)
for p in [p3/'producer-response.md',p3/'delta.json',p3/'three-new-english-carriers.jsonl',p3/'verification.json',old/'source-reading.json',cr/'input-hashes.json',cr/'verification.json',cr/'verification-C2.json']:lock(p)
sys.dont_write_bytecode=True;sys.path.insert(0,str(repo/'scripts'));import novel_pipeline as n
_,_,_,_,corpus,_=n._current_corpus_for_assembly();u=next(x for x in corpus.units if x.source_unit_id=='SU-002059');ps=[x for x in corpus.paragraphs if x.source_unit_id=='SU-002059'];read=J(old/'source-reading.json');rup=next(x for x in read['units'] if x['source_unit_id']==u.source_unit_id);rp=[x for x in read['paragraphs'] if x['source_unit_id']==u.source_unit_id]
assert dataclasses.asdict(u)==rup;assert [dataclasses.asdict(x) for x in ps]==rp
w=J(old/'working/SU-002059.json');c=J(p3/'SU-002059.candidate.json');assert len(w['segments'])==len(c['segments'])==len(ps)==60
assert c['source_critical_sha256']==u.critical_sha256
assert {k:v for k,v in w.items() if k!='segments'}=={k:v for k,v in c.items() if k!='segments'}
changes=[]
for p,a,b in zip(ps,w['segments'],c['segments']):
 assert a['source_paragraph_ids']==b['source_paragraph_ids']==[p.paragraph_id];assert h(p.zh_critical.encode())==p.critical_sha256;assert p.patch_ids==[]
 assert ('notes' in a)==('notes' in b)
 for k in a.keys()|b.keys():
  if a.get(k)!=b.get(k):changes.append([p.paragraph_id,k])
assert changes==[['SU-002059-P0023','en'],['SU-002059-P0043','en'],['SU-002059-P0054','en'],['SU-002059-P0058','notes']]
car=[json.loads(x) for x in (old/'local-issues-01/producer/2059-village-and-responsibility-carriers.jsonl').read_text().splitlines()]
p2=J(old/'local-issues-01/producer-successor/2059-P58-P2-carrier.jsonl');pnew=[json.loads(x) for x in (p3/'three-new-english-carriers.jsonl').read_text().splitlines()]
for carrier in car+[p2]+pnew:
 pid=carrier['source_paragraph_id'];p=next(x for x in ps if x.paragraph_id==pid);assert carrier['zh_critical']==p.zh_critical;assert carrier['source_critical_sha256']==p.critical_sha256 and carrier['patch_ids']==p.patch_ids
 if 'source_line' in carrier:assert carrier['source_line']==p.source_line
 for k in ['en','notes']:
  if k in carrier:
   if k+'_utf8_bytes' in carrier:assert len(carrier[k].encode())==carrier[k+'_utf8_bytes']
   if k+'_sha256' in carrier:assert h(carrier[k].encode())==carrier[k+'_sha256']
for row in car:
 seg=w['segments'][int(row['source_paragraph_id'][-4:])-1];assert row['en']==seg['en'] and row['notes']==seg['notes']
for row in [*car[:3],car[4],p2,*pnew]:
 seg=c['segments'][int(row['source_paragraph_id'][-4:])-1]
 for k in ['en','notes']:assert (k in row)==(k in seg) and row.get(k)==seg.get(k)
d=J(p3/'delta.json');dc=J(p3/'delta-corrected.json');dd=copy.deepcopy(d);assert dd['changes'][3]['note_state_unchanged'] is False;dd['changes'][3]['note_state_unchanged']=True;assert dd==dc
for delta in dc['changes']:
 k=delta['field'];i=int(delta['source_paragraph_id'][-4:])-1;assert delta['before']==w['segments'][i][k] and delta['after']==c['segments'][i][k]
notes=[{'paragraph_id':x['source_paragraph_ids'][0],'state':('mandatory-whole' if x['notes'] else 'explicit-empty'),'bytes':len(x['notes'].encode()),'sha256':h(x['notes'].encode())} for x in c['segments'] if 'notes' in x]
report={'scope':'SU-002059 recovery A finite mechanical verification only','current_generated_source_equals_recovered_reading':True,'unit':dataclasses.asdict(u),'source_paragraphs_checked':60,'ordered_one_to_one_source_target_mapping':True,'all_60_source_patch_ids_empty':True,'changes_from_working':changes,'unchanged_whole_segment_objects':56,'three_new_en_carriers_match':True,'p58_effective_original_P2_matches_exactly':True,'six_original_carriers_match_old_working':True,'all_note_key_states_preserved':True,'present_notes':notes,'notes_key_absent_count':sum('notes' not in x for x in c['segments']),'delta_correction_only_note_state_boolean':True,'candidate_sha256':h((p3/'SU-002059.candidate.json').read_bytes()),'status':'finite checks passed; no formal QA, no acceptance, no installation'}
(out/'input-hashes.json').write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n');(out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))
