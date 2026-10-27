"""Read-only input audit and bounded evidence views; never edits governed inputs."""
import argparse, csv, hashlib, json, pathlib, re, sys
from datetime import datetime, timezone
ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT/'build/cli-construction/m3-final-natural-producers-20261007-bp/job-01'
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p): return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def sha(t): return hashlib.sha256(t.encode()).hexdigest().upper()
def writej(n,o): (JOB/n).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def corpus():
 d={}
 for n in ['paragraphs','paratext']:
  for r in rows(ROOT/f'build/manifests/{n}.jsonl'): d[r['paragraph_id']]=r['zh_critical']
 for n,k in [('source-units','source_unit_id'),('volumes','volume_id')]:
  for r in rows(ROOT/f'build/manifests/{n}.jsonl'): d[r[k]+'#heading']=r['heading_critical']
 return d
def view(ds,reason):
 for a,t in ds.items(): print(a+' '+t)
 with (JOB/'c-reading-journal.jsonl').open('a',encoding='utf-8') as f:
  f.write(json.dumps({'at':datetime.now(timezone.utc).isoformat(),'purpose':reason,'documents':[{'anchor':a,'text_sha256':sha(t)} for a,t in ds.items()]},ensure_ascii=False)+'\n')
def init():
 h=readj(P/'handoff-locks.json'); c=corpus(); out=[]
 for group,base in [('outputs',P),('repository_inputs',ROOT)]:
  for r in h[group]:
   f=base/r['path']; out.append({'path':str(f),'expected':r['sha256'],'actual':digest(f),'match':digest(f)==r['sha256']})
 il=readj(P/'input-locks.json'); inherited={}
 for g in il['screening_groups']:
  for r in g['evidence']: inherited[r['path']]=r
 inh=[{'path':k,'expected':v['sha256'],'actual':digest(ROOT/k),'match':digest(ROOT/k)==v['sha256']} for k,v in inherited.items()]
 sets={}; bad=[]; counts={}; lit=rows(P/'literal-occurrences.jsonl')
 for n in ['literal-occurrences','supplement-candidates','context-readings','additional-readings']:
  rr=rows(P/(n+'.jsonl')); sets[n]={r['anchor'] for r in rr}; counts[n]=len(rr)
  for r in rr:
   if r['anchor'] not in c or c[r['anchor']]!=r['text'] or sha(r['text'])!=r['text_sha256']: bad.append(r['anchor'])
 occ=sum(len(m['offsets']) for r in lit for m in r['matches'])
 items=list(csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
 scope=[x for x in items if x['research_status']!='deprecated' and x['kind'] in ['allusion','poetic-compound','scripture-or-text']]
 ident=readj_first(JOB/'stdout.jsonl'); pid=readj_first(P/'stdout.jsonl')
 report={'counter_identity':ident,'producer_identity':pid,'p_handoff_sha256':digest(P/'handoff-locks.json'),'input_checks':out,'m2_evidence_checks':inh,'row_counts':counts,'document_union':len(set.union(*sets.values())),'document_types':{k:sum(bool(re.search(k,a)) for a in set.union(*sets.values())) for k in ['-P','#heading']},'literal_occurrences':occ,'corpus_mismatches':bad,'scope_matches':set(x['item_id'] for x in scope)==set(h['scope']['item_ids']),'scope_count':len(scope),'m2_group_count':len(il['screening_groups']),'limits':'Hashes/counts verify supplied attachments, not proof of human-like reading or literary sufficiency.'}
 writej('input-audit.json',report)
 print(json.dumps({k:v for k,v in report.items() if k not in ['input_checks','m2_evidence_checks']},ensure_ascii=False,indent=2));print('hash mismatches', [r for r in out+inh if not r['match']])
def readj_first(p):
 with p.open(encoding='utf-8-sig') as f: return json.loads(next(f))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode');ap.add_argument('values',nargs='*');a=ap.parse_args()
 if a.mode=='init':init();return
 if a.mode in ['items','range','anchors']:
  c=corpus();ds={}
  if a.mode=='items':
   ids={f'NOM-{int(v):06}' for v in a.values}
   for n,field in [('literal-occurrences','matches'),('supplement-candidates','candidates')]:
    for r in rows(P/(n+'.jsonl')):
     if any(m['item_id'] in ids for m in r.get(field,[])):ds[r['anchor']]=r['text']
  elif a.mode=='range':
   for spec in a.values:
    unit,start,end=map(int,spec.split(':'))
    for num in range(start,end+1):
     k=f'SU-{unit:06}-P{num:04}'
     if k in c:ds[k]=c[k]
  else:
   for k in a.values:ds[k]=c[k]
  view(ds,' '.join([a.mode]+a.values));return
 if a.mode=='origins':
  lo,hi=map(int,a.values);h=readj(P/'handoff-locks.json');ids=h['scope']['item_ids'][lo:hi]
  rr=list(csv.DictReader((ROOT/'data/nomenclature/chinese-origins.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
  it={r['item_id']:r for r in csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig'),delimiter='\t')}
  il=readj(P/'input-locks.json')
  for i in ids:
   print('\n'+i+' '+it[i]['zh_form']+' '+it[i]['notes'])
   wanted={cid for g in il['screening_groups'] if i in g['members'] for cid in g['required_claim_ids']}
   for r in rr:
    if r['item_id']==i and r['claim_id'] in wanted:print(r['claim_id']+' '+r['source_id']+' '+r['claim_text']+' '+r['evidence_excerpt_or_fact']+' '+r['locator'])
   for g in il['screening_groups']:
    if i in g['members']:
     chain=g['inherited_chain'];print('INHERITED',g['group_id'], ' | '.join(chain[k]['task_id'] for k in ['producer','counter_review','adjudication']) if chain else 'bounded inherited screening, no added chain')
  return
 if a.mode=='pdf':
  import fitz
  f=a.values[0];doc=fitz.open(P/'n2-contact'/f)
  for s in a.values[1:]:
   n=int(s);print(f+' PDF PAGE '+str(n));print(doc[n-1].get_text())
  return
 if a.mode=='html':
  from bs4 import BeautifulSoup
  s=BeautifulSoup((P/'n2-contact'/a.values[0]).read_text(encoding='utf-8-sig'),'html.parser')
  for x in s(['script','style','nav']):x.decompose()
  t=s.get_text(' ',strip=True)
  for pat in a.values[1:]:
   for m in list(re.finditer(pat,t,re.I))[:8]:print(t[max(0,m.start()-300):m.end()+1200])
if __name__=='__main__':main()
