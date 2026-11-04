from pathlib import Path
import json,hashlib,sys,dataclasses
import argparse
cli = argparse.ArgumentParser(description="Replay the original SU-002059 input check")
cli.add_argument('--inventory', type=Path, required=True, help='Exact original inventory-2045-2061.json')
args = cli.parse_args()
root=Path.cwd(); repo=root/'immortal-defiance-translation'; rec=root/'recovered-wip'; base=rec/'recovery-candidates/workspace/v13-2056-2063-resumed'; out=root/'review-unit-2059-recovery-C'
h=lambda b:hashlib.sha256(b).hexdigest().upper()
inv=next(x for x in json.load(args.inventory.open()) if x['unit']==2059)
locks=[]
for group,basepath in [('git_evidence',repo),('wip_candidates',rec)]:
 for row in inv[group]:
  p=basepath/row['path']; b=p.read_bytes(); assert h(b).lower()==row['sha256'].lower();assert len(b)==row['bytes'];locks.append({'path':str(p.relative_to(root)),'sha256':h(b),'bytes':len(b),'matches_inventory':True})
for p in [base/'source-reading.json']:
 b=p.read_bytes();locks.append({'path':str(p.relative_to(root)),'sha256':h(b),'bytes':len(b)})
sys.path.insert(0,str(repo/'scripts'));import novel_pipeline as n
_,_,lines,records,corpus,_=n._current_corpus_for_assembly()
u=next(x for x in corpus.units if x.source_unit_id=='SU-002059');ps=[x for x in corpus.paragraphs if x.source_unit_id==u.source_unit_id]
a=json.load(open(base/'source-reading.json'));ru=next(x for x in a['units'] if x['source_unit_id']==u.source_unit_id);rp=[x for x in a['paragraphs'] if x['source_unit_id']==u.source_unit_id]
assert dataclasses.asdict(u)==ru
for x,y in zip(ps,rp):assert dataclasses.asdict(x)==y
w=json.load(open(base/'working/SU-002059.json'));i=json.load(open(base/'candidates/SU-002059.initial.json'));assert w['source_critical_sha256']==u.critical_sha256; assert len(w['segments'])==len(ps)==60
for x,s in zip(ps,w['segments']):
 assert s['source_paragraph_ids']==[x.paragraph_id];assert h(x.zh_critical.encode())==x.critical_sha256;assert x.patch_ids==[]
cs=[json.loads(x) for x in open(base/'local-issues-01/producer/2059-village-and-responsibility-carriers.jsonl') if x.strip()]
for c in cs:
 p=next(x for x in ps if x.paragraph_id==c['source_paragraph_id']);s=next(x for x in w['segments'] if p.paragraph_id in x['source_paragraph_ids'])
 assert c['source_line']==p.source_line and c['source_critical_sha256']==p.critical_sha256 and c['patch_ids']==p.patch_ids and c['zh_critical']==p.zh_critical
 for k in ['en','notes']:
  assert c[k]==s[k];assert len(c[k].encode())==c[k+'_utf8_bytes'];assert h(c[k].encode())==c[k+'_sha256']
p2=json.loads((base/'local-issues-01/producer-successor/2059-P58-P2-carrier.jsonl').read_text());old=cs[-1]
assert p2['en']==old['en'];assert p2['notes']!=old['notes'];assert all(p2[k]==old[k] for k in ['joint_id','source_unit_id','source_paragraph_id','source_line','source_critical_sha256','patch_ids','zh_critical','en','notes_state','en_utf8_bytes','en_sha256'])
for k in ['en','notes']:assert len(p2[k].encode())==p2[k+'_utf8_bytes'] and h(p2[k].encode())==p2[k+'_sha256']
diff=[{'source_paragraph_id':x['source_paragraph_ids'][0],'initial':x,'working':y} for x,y in zip(i['segments'],w['segments']) if x!=y]
txt=(base/'working/2059-en.txt').read_text().strip();ien='\n\n'.join(x['en'] for x in i['segments']).strip()
report={'scope':'SU-002059','current_generated_source_equals_recovered_source_reading':True,'current_unit':ru,'paragraphs_checked':60,'all_60_patch_lists_empty':True,'coverage_one_to_one_ordered':True,'six_original_carriers_equal_working':True,'p58_p2_body_unchanged_note_only':True,'p58_p2_not_installed_in_working':True,'initial_to_working_changed_paragraphs':[x['source_paragraph_id'] for x in diff],'english_txt_equals_initial_prose':txt==ien,'formal_unit_exists':(repo/'translation/en/units/SU-002059.json').exists(),'scope_limit':'Finite input and alignment checks only; not formal M5 QA or literary acceptance.'}
(out/'input-hashes.json').write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n');(out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');(out/'initial-working-diff.json').write_text(json.dumps(diff,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
