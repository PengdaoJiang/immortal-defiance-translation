"""Evidence/candidate locator, never a semantic acceptance or replacement engine.
Reads exact domain tables; no historical workflow replay or English-edition lookup.
"""
import csv,io,json,time,re,collections,copy
from pathlib import Path

def table(path):return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')),delimiter='\t'))
class EvidenceLocator:
 def __init__(self,repo,session):
  self.repo=Path(repo);t=time.perf_counter();self.read_bytes=0
  def load(name):
   p=self.repo/name;self.read_bytes+=p.stat().st_size;return table(p)
  self.owners={}
  for name in ('entities.tsv','terms.tsv'):
   for r in load('data/termbase/'+name):self.owners[next(iter(r.values()))]=dict(r)
  self.aliases=load('data/termbase/aliases.tsv')
  self.items=load('data/nomenclature/items.tsv');self.forms=load('data/nomenclature/forms.tsv')
  self.dossiers=load('data/nomenclature/dossiers.tsv');self.origins=load('data/nomenclature/chinese-origins.tsv');self.precedents=load('data/nomenclature/english-precedents.tsv')
  self.sources={r['source_id']:r for r in load('data/research/sources.tsv')}
  # Borrow captured rows, never reparse or copy the full original master.
  self.rows=list(session._rows.values());self.byid={r['target_segment_id']:n for n,r in enumerate(self.rows)}
  for name in ('entities.tsv','terms.tsv'):
   if name in session._terms:
    for r in csv.DictReader(io.StringIO(session._terms[name].decode('utf-8-sig')),delimiter='\t'):self.owners[next(iter(r.values()))]=dict(r)
  self.load_seconds=time.perf_counter()-t
 def query(self,owner,limit=12):
  t=time.perf_counter();o=self.owners[owner];items=[i for i in self.items if i['canonical_owner_id']==owner];ids={i['item_id'] for i in items}
  zh={o.get('zh',o.get('zh_canonical',''))};en={o['en_preferred']}
  forms=[r for r in self.forms if r['item_id'] in ids];zh.update(r['zh_form'] for r in forms)
  aliases=[r for r in self.aliases if r['entity_id']==owner]
  # Aliases retain valid_from/to separately and are filtered per row below.
  zh.discard('');en.discard('');candidate_count=0;samples={};counts=collections.Counter()
  for r in self.rows:
   i=r['target_segment_id'];unit=i[:9] if i.startswith('SU-') else '';zs=set(zh);es=set(en)
   for a in aliases:
    if unit and (not a['valid_from_unit'] or unit>=a['valid_from_unit']) and (not a['valid_to_unit'] or unit<=a['valid_to_unit']):zs.add(a['zh_alias']);es.add(a['en_alias'])
   ztext='\n'.join(r['zh_critical']);z=[x for x in zs if x and x in ztext];e=[x for x in es if x and x.casefold() in r['en'].casefold()]
   note_fields=[k for k in ('reader_note','reader_notes','chapter_end_reader_notes','reader_note_refs','released_reader_notes') if k in r]
   note='\n'.join(json.dumps(r[k],ensure_ascii=False) for k in note_fields)
   notehits=[x for x in zs|es if x and x.casefold() in note.casefold()]
   if z or e or notehits:
    kind='source_and_target' if z and e else 'source_only' if z else 'target_only' if e else 'annotation_only'
    counts[kind]+=1
    if notehits:counts['annotation_hit_rows']+=1
    candidate_count+=1
    sample=dict(id=i,kind=kind,source_surfaces=z,target_surfaces=e,annotation_surfaces=notehits)
    group=samples.setdefault(kind,[])
    # bounded first/last examples, explicitly not representative semantic sampling
    if len(group)<3:group.append(sample)
    else:group[-1]=sample
  ds=[r for r in self.dossiers if r['item_id'] in ids];origins=[r for r in self.origins if r['item_id'] in ids];precedents=[r for r in self.precedents if r['item_id'] in ids]
  sourceids={r['source_id'] for r in origins+precedents if r['source_id']};sources=[self.sources[k] for k in sorted(sourceids) if k in self.sources]
  selected=[]
  # Diverse deterministic packet, not an assertion that omitted rows are equivalent.
  for kind in ('source_only','target_only','annotation_only','source_and_target'):
   group=samples.get(kind,[])
   for n in sorted(set([0,len(group)//2,len(group)-1])):
    if group and len(selected)<limit:selected.append(group[n])
  paths=[]
  for r in ds:
   p=Path(r['dossier_path']);absolute=(self.repo/p).resolve()
   if self.repo.resolve() not in absolute.parents:raise ValueError('domain path leaves repository')
   paths.append(dict(path=r['dossier_path'],status=r['status'],exists=absolute.is_file(),adjudication_receipt_id=r['adjudication_receipt_id']))
  packet=dict(owner=owner,definition=o,item_ids=sorted(ids),known_zh_surfaces=sorted(zh),known_en_surfaces=sorted(en),aliases=aliases,form_scope_records=forms,counts=dict(counts),candidate_rows=candidate_count,examples=[self.context(x) for x in selected],dossier_status_counts=dict(collections.Counter(r['status'] for r in ds)),dossier_locators=paths,origin_claim_count=len(origins),precedent_count=len(precedents),origin_examples=sorted(origins,key=lambda r:(r['status'] not in ('accepted','approved','verified'),r['status']))[:4],precedent_examples=sorted(precedents,key=lambda r:(r['status'] not in ('accepted','approved','verified'),r['status']))[:4],external_source_locators=sources,missing_source_ids=sorted(sourceids-set(self.sources)),query_seconds=time.perf_counter()-t,unknowns=['Case-insensitive English lexical recall only, not complete semantic use coverage.','Pronouns, omitted names, paraphrases and unnamed allusions are not detected.','Substring hits, especially one-character forms, are ambiguous.','The sample packet does not adjudicate omitted candidates.','External source content was not fetched or verified here; allowed_use and status must be respected.'],sampling='at most first two and last lexical match per category; not representative')
  # Copy only the returned bounded packet/domain subset, never locator rows/tables.
  return copy.deepcopy(packet)
 def context(self,c):
  n=self.byid[c['id']];r=self.rows[n];unit=c['id'][:9];neighbors=[x for x in self.rows[max(0,n-1):n+2] if x['target_segment_id'].startswith(unit)]
  return dict(**copy.deepcopy(c),context=copy.deepcopy(neighbors))
