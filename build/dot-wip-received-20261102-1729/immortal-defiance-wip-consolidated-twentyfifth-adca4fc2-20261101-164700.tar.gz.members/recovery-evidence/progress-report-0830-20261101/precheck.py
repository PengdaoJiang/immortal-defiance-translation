import sys, os, json, pathlib, hashlib, subprocess, tarfile, io, collections, datetime, csv
sys.dont_write_bytecode=True
R=pathlib.Path('.'); os.chdir(R);sys.path.insert(0,str(R/'scripts'))
import novel_pipeline as np
OUT=R.parent/'audit-0830-report-20261101'; baseline_path=pathlib.Path('[historical staging path omitted]'); formal_baseline=R/'data/editorial/m5/local-20261101/progress-report-0530.json'
def git(*args): return subprocess.check_output(['git',*args],cwd=R)
def sha(b): return hashlib.sha256(b).hexdigest()
def pinned_tree(head):
 raw=git('archive',head,'translation/en/units'); out={}; bytes_={}
 with tarfile.open(fileobj=io.BytesIO(raw)) as t:
  for m in t:
   if m.isfile() and m.name.endswith('.json'):
    b=t.extractfile(m).read();d=json.loads(b);out[d['source_unit_id']]=d;bytes_[d['source_unit_id']]=b
 return out, bytes_
started=datetime.datetime.now(datetime.timezone.utc).isoformat();head=git('rev-parse','HEAD').decode().strip();status_start=git('status','--porcelain=v1').decode();basebytes=baseline_path.read_bytes();base=json.loads(basebytes)
source_input_bytes={p:(R/p).read_bytes() for p in ['project.json','data/editorial/patches.json']}
config,_,_,_,corpus,critical=np._current_corpus_for_assembly()
expected=collections.defaultdict(list)
for p in corpus.paragraphs:expected[p.source_unit_id].append(p.paragraph_id)
unitmap={u.source_unit_id:u for u in corpus.units};raw={p.name:p.read_bytes() for p in (R/'translation/en/units').glob('*.json')};units={json.loads(b)['source_unit_id']:json.loads(b) for b in raw.values()}
comm,craw=pinned_tree(head);old,oraw=pinned_tree(base['head'])
def inspect(ds):
 issues=[];counts=collections.Counter();para=0;ids=[];vols=collections.Counter();paravols=collections.Counter()
 for uid,d in sorted(ds.items()):
  counts[d.get('status')]+=1
  if d.get('status')!='draft':continue
  ids.append(uid);segs=d.get('segments',[]);seen=[p for s in segs for p in s.get('source_paragraph_ids',[])];para+=len(seen)
  if uid not in unitmap:issues.append([uid,'unknown source unit']);continue
  vols[unitmap[uid].volume_id]+=1;paravols[unitmap[uid].volume_id]+=len(seen)
  if d.get('source_critical_sha256','').upper()!=unitmap[uid].critical_sha256.upper():issues.append([uid,'source-critical mismatch'])
  if seen!=expected[uid]:issues.append([uid,'paragraph coverage/order mismatch',len(seen),len(expected[uid])])
  if len(seen)!=len(set(seen)):issues.append([uid,'duplicate source ids'])
  if not segs or any(not isinstance(s.get('en'),str) or not s['en'].strip() for s in segs):issues.append([uid,'empty English'])
 return {'statuses':dict(counts),'drafts':len(ids),'source_paragraphs':para,'issues':issues,'units':ids,'by_volume':dict(vols),'paragraphs_by_volume':dict(paravols)}
wt=inspect(units);commit=inspect(comm);oldfacts=inspect(old);oldids=set(base['worktree']['units']);revs=[];fullrevs=[];spans=[]
for uid in sorted(oldids&set(units)):
 n=units[uid];o=old[uid];body=lambda d:[d.get('chapter_title_en'),[s.get('en') for s in d['segments']]]
 if body(n)!=body(o):
  revs.append(uid);spans.append({'uid':uid,'title_changed':n.get('chapter_title_en')!=o.get('chapter_title_en'),'old_sha256':sha(oraw[uid]),'new_sha256':sha(raw[uid+'.json']),'changed_segments':[s.get('target_segment_id') for s,t in zip(n['segments'],o['segments']) if s.get('en')!=t.get('en')],'segment_counts':[len(o['segments']),len(n['segments'])]})
 if n!=o:fullrevs.append(uid)
packages=json.loads((R/'data/editorial/translation-work-packages.json').read_text())['packages'];pkg={p['scope_id']:{s:p[s]['status'] for s in ['m5','m6']} for p in packages}
receipts={r['receipt_id']:r for r in csv.DictReader((R/'data/governance/task-receipts.tsv').open(),delimiter='\t')};produced=[];pkgissues=[]
for p in packages:
 if p['m5']['status']!='produced':continue
 produced.append(p['scope_id']);rid=p['m5']['producer_receipt_id'];receipt=receipts.get(rid)
 if receipt is None:pkgissues.append([p['scope_id'],'missing producer receipt',rid]);continue
 # Scope, role and completion are checked mechanically, without literary re-review.
 for k,v in [('role','producer'),('milestone_id','M5'),('scope_id',p['scope_id']),('status','completed')]:
  if k in receipt and receipt[k]!=v:pkgissues.append([p['scope_id'],'receipt field mismatch',k,receipt[k],v])
statusrows=list(csv.DictReader((R/'data/alignment/status.tsv').open(),delimiter='\t'));alignment=collections.Counter(x['translation_status'] for x in statusrows);alignmentissues=[]
rowmap={x['source_unit_id']:x for x in statusrows}
for uid in wt['units']:
 if uid not in rowmap or rowmap[uid]['translation_status']!='draft':alignmentissues.append([uid,'alignment status not draft'])
 if uid in rowmap and rowmap[uid]['source_critical_sha256'].upper()!=units[uid]['source_critical_sha256'].upper():alignmentissues.append([uid,'alignment source hash mismatch'])
ended=datetime.datetime.now(datetime.timezone.utc).isoformat();status_end=git('status','--porcelain=v1').decode();head_end=git('rev-parse','HEAD').decode().strip();changed=[n for n,b in raw.items() if not (R/'translation/en/units'/n).exists() or (R/'translation/en/units'/n).read_bytes()!=b];new=sorted(p.name for p in (R/'translation/en/units').glob('*.json') if p.name not in raw)
elapsed=(datetime.datetime.fromisoformat(started)-datetime.datetime.fromisoformat(base['collected_at'])).total_seconds()
backups=[]
for name in ['RESTORE-twentysecond-9c092b8f-20261101.md','RESTORE-increment-ba4ad022-20261101-0701.md','RESTORE-increment-beb94307-20261101-0721.md','RESTORE-increment-8a884bd0-20261101-0744.md']:
 p=R.parent/'backups'/name;b=p.read_bytes();backups.append({'path':str(p.relative_to(R.parent)),'bytes':len(b),'sha256':sha(b),'existing_verified_receipt_read_only':True,'not_redownloaded_or_reverified_remote_by_this_audit':True})
d={'audit_started_at':started,'audit_finished_at':ended,'kind':'bounded-precheck','not_a_fixed_snapshot':True,'head':head,'head_stable':head==head_end,'status_stable':status_start==status_end,'unit_bytes_changed_during':changed,'new_unit_files_during':new,'source_inputs_stable':all((R/p).read_bytes()==b for p,b in source_input_bytes.items()),'corpus':{'source_units':len(corpus.units),'source_paragraphs':len(corpus.paragraphs),'paratext_paragraphs':len(corpus.paratext_paragraphs),'critical_sha256':critical},'worktree':wt,'committed':commit,'only_adjacent_trusted_fixed_baseline':{'path':str(baseline_path),'formal_path':str(formal_baseline.relative_to(R)),'sha256':sha(basebytes),'formal_bytes_equal':basebytes==formal_baseline.read_bytes(),'collected_at':base['collected_at'],'head':base['head'],'drafts':base['worktree']['drafts'],'source_paragraphs':base['worktree']['source_paragraphs'],'standard_3h_rate':base['metrics']['standard_3h_rate'],'rate_change_percent':base['metrics']['rate_change_percent'],'message_id':base['message_id'],'baseline_pinned_facts_verified':oldfacts['drafts']==base['worktree']['drafts'] and oldfacts['source_paragraphs']==base['worktree']['source_paragraphs'] and not oldfacts['issues'],'all_baseline_drafts_remain_present':oldids<=set(wt['units'])},'precheck_delta_not_fixed_three_hour_metrics':{'elapsed_seconds':elapsed,'new_drafts':wt['drafts']-base['worktree']['drafts'],'new_source_paragraphs':wt['source_paragraphs']-base['worktree']['source_paragraphs'],'percentage_points':(wt['source_paragraphs']-base['worktree']['source_paragraphs'])/len(corpus.paragraphs)*100},'current_coverage_percent':wt['source_paragraphs']/len(corpus.paragraphs)*100,'current_unit_percent':wt['drafts']/len(corpus.units)*100,'existing_body_revisions_since_0530':revs,'existing_whole_file_revisions_since_0530':fullrevs,'changed_body_spans':spans,'new_draft_ids_since_0530':sorted(set(wt['units'])-oldids),'alignment_statuses':dict(alignment),'alignment_issues':alignmentissues,'package_statuses':pkg,'m5_produced_packages':produced,'m5_produced_count':len(produced),'package_receipt_issues':pkgissues,'m5_full_draft_snapshot_status':json.loads((R/'data/editorial/m5-full-draft-snapshot.json').read_text())['status'],'m5_full_draft_acceptance_status':json.loads((R/'data/editorial/full-draft-approval.json').read_text())['status'],'m6_full_book_acceptance_status':json.loads((R/'data/editorial/bilingual-edit-approval.json').read_text())['status'],'rate_policy_for_final_0830':{'new_drafts_source_paragraphs_percentage_points_and_rate_calculable_against_0530_after_final_fixed_collection':True,'rate_change_percent':None,'reason':'The 05:30 fixed report has null standard_3h_rate because adjacent 02:30 was missed. Do not skip back to 638/hour or use this precheck as a fixed baseline.'},'backup_evidence_read':backups,'unit1630_sha256':sha(raw['SU-001630.json']),'known_pending_root_usage_correction_not_claimed_installed':{'scope':['SU-001638','SU-001641'],'issue':'P1315 Starfield/Star Domain approved-root omission; exact producer successors awaited per parent task; no semantic adjudication or claim of correction by this read-only audit.'},'git_status':status_end,'actions':{'formal_repo_edits':False,'commits':False,'remote_download_upload':False,'user_notifications':False,'subdispatch':False},'blockers':[{'action':'final 08:30 fixed report audit','target':'parent final snapshot','reason':'not yet collected; precheck is not a reporting baseline','status':'pending'},{'action':'three-hour speed percentage comparison','target':'05:30 prior fixed standard_3h_rate','reason':'prior rate is null due missing adjacent 02:30 snapshot; no skipback allowed','status':'not-applicable'}]}
(OUT/'precheck.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in d.items() if k not in ['git_status','worktree','committed','new_draft_ids_since_0530','package_statuses']},ensure_ascii=False,indent=2));print('WORKTREE',json.dumps({k:v for k,v in wt.items() if k!='units'},ensure_ascii=False));print('COMMITTED',json.dumps({k:v for k,v in commit.items() if k!='units'},ensure_ascii=False))
