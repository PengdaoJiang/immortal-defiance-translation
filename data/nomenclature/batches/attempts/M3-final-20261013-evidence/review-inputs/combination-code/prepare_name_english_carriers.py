"""Propose exact missing English NAME carrier values from already locked same-item choices."""
from pathlib import Path
from collections import Counter
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
BASE=WORK/'all-scopes-v4';OUT=WORK/'name-english-carrier-proposals-v1';SOL=ROOT/'build/cli-construction/m3-scope-assembly-sol-20261013'
def main():
 assert not OUT.exists();verify(BASE/'output-locks.json','A9B782508496AB0419136C4CE56C0CD56E8387369DBFD7146B8D59FABA64838C')
 root=BASE/'candidate-root';members={r['item_id']:r['package'] for r in tsv(root/'materialization/m3-package-membership-after-reservations.tsv')};sel={r['item_id']:r for r in tsv(root/'nomenclature/english-main-selections.tsv')};rend={r['rendering_id']:r for r in tsv(root/'nomenclature/rendering-candidates.tsv')};handoffs={}
 for job in ('job-01','job-02'):
  path=SOL/job/'item-handoffs.jsonl';h=sha(path)
  for n,r in enumerate(jl(path),1):handoffs[r['item_id']]={'path':rel(path),'sha256':h,'line_1_based':n,'record':r}
 deltas=[]
 for name in tsv(root/'nomenclature/name-analysis.tsv'):
  if name['status']!='approved':continue
  item=name['item_id'];r=rend[sel[item]['rendering_id']]
  values=[]
  if not name['recommended_strategy']:values.append(('recommended_strategy',r['strategy']))
  if r['strategy']=='pinyin' and not name['pinyin_form']:values.append(('pinyin_form',r['english_form']))
  for field,after in values:
   assert item in handoffs
   deltas.append({'item_id':item,'package':members[item],'table':'nomenclature/name-analysis.tsv','row_key':{'name_analysis_id':name['name_analysis_id']},'field':field,'before':name[field],'after':after,'source_selected_rendering':r,'source_selection':sel[item],'locked_original_P_source_handoff':handoffs[item],'reason':'Exact existing same-item P-selected strategy; pinyin spelling is copied only when its already-selected strategy is pinyin. No new transliteration is inferred.','mechanical_task_id':'/root/m3_final_combination_astra','status':'precise carrier proposal for original P confirmation; not applied or accepted','preserved_fields':'all Chinese structure and NAME.notes, current status and old receipt untouched'})
 savejl(OUT/'exact-NAME-English-proposals.jsonl',deltas)
 save(OUT/'qa.json',{'counts_by_field':dict(Counter(d['field'] for d in deltas)),'counts_by_package':dict(Counter(d['package'] for d in deltas)),'subjects_not_changed':True,'script_sha256':sha(Path(__file__))})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.iterdir()) if p.is_file()]})
 print({'output_lock_sha256':sha(OUT/'output-locks.json'),'count':len(deltas),'packages':dict(Counter(d['package'] for d in deltas))})
if __name__=='__main__':main()
