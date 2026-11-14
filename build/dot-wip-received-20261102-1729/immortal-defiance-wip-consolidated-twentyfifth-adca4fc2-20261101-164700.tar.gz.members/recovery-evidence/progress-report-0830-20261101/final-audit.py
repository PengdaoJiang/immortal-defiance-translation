import json,pathlib,subprocess,tarfile,io,collections,datetime,math,sys,hashlib,csv
sys.dont_write_bytecode=True
R=pathlib.Path('.');sys.path.insert(0,str(R/'scripts'))
import novel_pipeline as np
snapshot=pathlib.Path(sys.argv[1]);bpath=pathlib.Path('[historical staging path omitted]');s=json.loads(snapshot.read_bytes());b=json.loads(bpath.read_bytes());errors=[];warnings=[]
def git(*args):return subprocess.check_output(['git',*args],cwd=R)
def sha(bs):return hashlib.sha256(bs).hexdigest().upper()
def tree(head):
 out={};bytes_={};raw=git('archive',head,'translation/en/units')
 with tarfile.open(fileobj=io.BytesIO(raw)) as t:
  for m in t:
   if m.isfile() and m.name.endswith('.json'):
    blob=t.extractfile(m).read();d=json.loads(blob);out[d['source_unit_id']]=d;bytes_[d['source_unit_id']]=blob
 return out,bytes_
start=datetime.datetime.now(datetime.timezone.utc).isoformat();now,nraw=tree(s['head']);old,oraw=tree(b['head']);config,_,_,_,corpus,critical=np._current_corpus_for_assembly();expect=collections.defaultdict(list);unitmap={u.source_unit_id:u for u in corpus.units}
for p in corpus.paragraphs:expect[p.source_unit_id].append(p.paragraph_id)
for name in ['project.json','data/editorial/patches.json']:
 if (R/name).read_bytes()!=git('show',s['head']+':'+name):errors.append(name+' current != fixed pinned')
counts=collections.Counter();para=0;draftids=[];byvol=collections.Counter()
for uid,d in sorted(now.items()):
 counts[d['status']]+=1
 if d['status']!='draft':continue
 draftids.append(uid);seen=[p for seg in d['segments'] for p in seg['source_paragraph_ids']];para+=len(seen)
 if uid not in unitmap:errors.append(uid+' unknown source unit');continue
 byvol[unitmap[uid].volume_id]+=1
 if seen!=expect[uid]:errors.append(uid+' source coverage/order mismatch')
 if len(seen)!=len(set(seen)):errors.append(uid+' duplicate source ids')
 if d['source_critical_sha256'].upper()!=unitmap[uid].critical_sha256.upper():errors.append(uid+' critical hash mismatch')
 if not d['segments'] or any(not isinstance(seg.get('en'),str) or not seg['en'].strip() for seg in d['segments']):errors.append(uid+' empty English')
for side in ['worktree','committed']:
 if s[side]['drafts']!=counts['draft'] or s[side]['source_paragraphs']!=para or s[side]['statuses']!=dict(counts):errors.append(side+' metric mismatch against fixed pinned HEAD')
 if set(s[side]['units'])!=set(draftids):errors.append(side+' IDs mismatch against fixed pinned HEAD')
 if s[side]['bad']:errors.append(side+' bad nonempty')
baseids=set(b['worktree']['units']);missing=sorted(baseids-set(now))
if missing:errors.append('previously drafted source units missing')
rev=[];segdiff={}
for uid in sorted(baseids&set(now)):
 n=now[uid];o=old[uid]
 if [n.get('chapter_title_en'),[x['en'] for x in n['segments']]] != [o.get('chapter_title_en'),[x['en'] for x in o['segments']]]:
  rev.append(uid);segdiff[uid]={'title_changed':n.get('chapter_title_en')!=o.get('chapter_title_en'),'segments':[x['target_segment_id'] for x,y in zip(n['segments'],o['segments']) if x['en']!=y['en']],'old_sha256':sha(oraw[uid]),'new_sha256':sha(nraw[uid]),'old_segment_count':len(o['segments']),'new_segment_count':len(n['segments'])}
num=para/120697*100;up=counts['draft']/2079*100;elapsed=(datetime.datetime.fromisoformat(s['collected_at'])-datetime.datetime.fromisoformat(b['collected_at'])).total_seconds();delta=para-b['worktree']['source_paragraphs'];pp=delta/120697*100;rate=delta/3
for field,val in [('percent',num),('unit_percent',up),('new_drafts',counts['draft']-b['worktree']['drafts']),('new_paragraphs',delta),('percentage_points',pp),('standard_3h_rate',rate)]:
 if not isinstance(s['metrics'].get(field),(int,float)) or not math.isclose(s['metrics'][field],val,abs_tol=1e-10):errors.append(field+' math mismatch')
if s['metrics'].get('rate_change_percent') is not None:errors.append('rate_change_percent must be null because adjacent previous rate is null')
if b['metrics']['standard_3h_rate'] is not None:errors.append('unexpected prior fixed rate; 05:30 known null')
if not s.get('stable'):errors.append('fixed capture unstable')
if s.get('adjacent_fixed_baseline_available') is False:errors.append('05:30 adjacent baseline is available')
expectedrevs={f'SU-{x:06}' for x in [1548,1572,1579,1598]}
if set(rev)!=expectedrevs:warnings.append('existing body revisions differ from four known units; see actual list')
installed_hashes={}
for uid,expected in {'SU-001630':'38694C2DF22B1E9FE3CDDD5574BA04591CCE3FBE98D7A0BA8A36F21B002DFE31','SU-001638':'AAFF073B36F1777EA116741A6F782FA26B5ECD2ABF29C1CAEA9958A3CBFA3FC3','SU-001641':'70DB74C1D9FEBF8B52E458531F4F09F97945EBC633E24A056CB93E72B698C122'}.items():
 actual=sha(nraw[uid]) if uid in nraw else None;installed_hashes[uid]={'expected':expected,'actual':actual,'match':actual==expected}
 if actual!=expected:errors.append(uid+' expected installed successor hash mismatch')
packages=json.loads(git('show',s['head']+':data/editorial/translation-work-packages.json'))['packages'];produced=[x['scope_id'] for x in packages if x['m5']['status']=='produced'];m6={x['scope_id']:x['m6']['status'] for x in packages};rcpts={x['receipt_id']:x for x in csv.DictReader(io.StringIO(git('show',s['head']+':data/governance/task-receipts.tsv').decode()),delimiter='\t')};receiptchecks=[]
for p in packages:
 if p['m5']['status']!='produced':continue
 rid=p['m5']['producer_receipt_id'];r=rcpts.get(rid)
 if r is None:errors.append(p['scope_id']+' missing producer receipt');continue
 actual=sha(git('show',s['head']+':'+r['output_path']));ok=r['role']=='producer' and r['stage']=='M5' and r['scope_id']==p['scope_id'] and r['status']=='completed' and actual==r['output_sha256'].upper();receiptchecks.append({'scope':p['scope_id'],'receipt':rid,'actual_sha256':actual,'passed':ok})
 if not ok:errors.append(p['scope_id']+' producer receipt/output mismatch')
if len(produced)!=11:errors.append('M5 produced count changed from expected11; inspect actual packages')
if any(x!='not-started' for x in m6.values()):errors.append('M6 package unexpectedly not not-started')
statusfields={p:json.loads(git('show',s['head']+':'+p))['status'] for p in ['data/editorial/m5-full-draft-snapshot.json','data/editorial/full-draft-approval.json','data/editorial/bilingual-edit-approval.json']}
if any(x!='not-started' for x in statusfields.values()):errors.append('full-book status unexpectedly changed')
formal_baseline=R/'data/editorial/m5/local-20261101/progress-report-0530.json'
if formal_baseline.read_bytes()!=bpath.read_bytes():errors.append('05:30 formal and scratch baseline bytes differ')
d={'audit_started_at':start,'audit_finished_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'snapshot':str(snapshot),'snapshot_sha256':sha(snapshot.read_bytes()),'head':s['head'],'collected_at':s['collected_at'],'errors':errors,'warnings':warnings,'pinned_drafts':counts['draft'],'pinned_source_paragraphs':para,'main_percent':num,'unit_percent':up,'corpus_source_units':len(corpus.units),'corpus_source_paragraphs':len(corpus.paragraphs),'corpus_critical_sha256':critical,'by_volume':dict(byvol),'existing_body_revisions_since_0530':rev,'body_revision_spans':segdiff,'new_draft_ids_since_0530':sorted(set(draftids)-baseids),'baseline_drafts_missing':missing,'adjacent_fixed_baseline':{'path':str(bpath),'collected_at':b['collected_at'],'head':b['head'],'drafts':b['worktree']['drafts'],'source_paragraphs':b['worktree']['source_paragraphs'],'standard_3h_rate':b['metrics']['standard_3h_rate'],'message_id':b['message_id'],'formal_bytes_equal':formal_baseline.read_bytes()==bpath.read_bytes()},'three_hour_window_metrics':{'new_drafts':counts['draft']-b['worktree']['drafts'],'new_paragraphs':delta,'percentage_points':pp,'standard_3h_rate':rate,'rate_change_percent':None,'actual_elapsed_seconds_between_fixed_collections':elapsed,'actual_elapsed_rate_context_only':delta*3600/elapsed,'speed_change_not_applicable_reason':'05:30 standard_3h_rate is null because 02:30 collection was missed; no skipback to historical638/hour.'},'installed_new_unit_successor_hashes':installed_hashes,'m5_produced_packages':produced,'m5_produced_count':len(produced),'m6_package_statuses':m6,'producer_receipt_checks':receiptchecks,'whole_book_statuses':statusfields,'fixed_slot_field':s.get('scheduled_report_slot'),'no_formal_repo_changes_by_auditor':True}
(R.parent/'audit-0830-report-20261101/final-audit.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print(json.dumps(d,ensure_ascii=False,indent=2))
