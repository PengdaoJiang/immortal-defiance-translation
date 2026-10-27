"""Read-only current-source proposal expansion, not a global source mutation."""
import copy,json,re
from pathlib import Path
from prepare_use_association import sha,tsv,save,savejl,rel,verify
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;OUT=W/'eight-source-current-interfaces-v1';CAND=W/'all-scopes-v21'
P=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/literary-rework-20261013/allusions-fields.md';PH='693E928292A710336FE7DF3BD0C71E4653F11C475851FA0F2BC4B93C0B1B9FEE'

def main():
 assert not OUT.exists() and sha(P)==PH;lock=verify(CAND/'output-locks.json','AC2F48EAA8A8C2D00493763DE69F00F6E894050785746293048E8C2BB1F3A688');text=P.read_text(encoding='utf-8-sig');tokens={n:re.findall(r'`([^`]*)`',text.split('\n'+str(n)+'. **',1)[1].split('\n'+str(n+1)+'. **',1)[0]) for n in range(1,8)}
 sources={r['source_id']:r for r in tsv(CAND/'candidate-root/research/sources.tsv')};en=tsv(CAND/'candidate-root/nomenclature/english-precedents.tsv');members={r['item_id']:r['package'] for r in tsv(CAND/'candidate-root/materialization/m3-package-membership-after-reservations.tsv')};proposals=[]
 def propose(sid,section,values,expected=None):
  old=sources[sid];new=copy.deepcopy(old)
  for k,v in (expected or {}).items():assert old[k]==v,(sid,k)
  new.update(values);cons=[{'item_id':r['item_id'],'precedent_id':r['precedent_id'],'package':members[r['item_id']],'current_ENPR_status':r['status'],'current_ENPR_evidence_type':r['evidence_type'],'current_ENPR_english_form':r['english_form'],'ENPR_fields_not_implicitly_modified':True} for r in en if r['source_id']==sid]
  proposals.append({'source_id':sid,'before_row':old,'proposed_after_row':new,'exact_field_operations':[{'field':k,'before':old[k],'after':v} for k,v in values.items()],'actual_ENPR_consumers':cons,'original_P_authority':{'producer_task_id':'/root/m3_p_culture_techniques','path':rel(P),'sha256':PH,'section':'相关共享source当前表示 '+str(section)},'boundary':'This is a literal original-P proposal and current dependency view, not an installed source or adopted cross-package conclusion. No ENPR is excluded or upgraded by source metadata alone. Existing signed P/C/A bytes remain unchanged; exact successor subjects require their actual responsible confirmation/review.'})
 t=tokens[1];propose('SRC-M3-LEGGE-ANALECTS',1,{'notes':t[2],'allowed_use':t[3]})
 t=tokens[2];propose('SRC-M3-HKBU-XINQIJI',2,{'title':t[1],'publisher_or_owner':t[3],'tier':t[5],'source_kind':t[7],'locator':t[8],'allowed_use':t[9],'notes':t[10]},{'title':t[0],'publisher_or_owner':t[2],'tier':t[4],'source_kind':t[6]})
 t=tokens[3];propose('SRC-M3-DMU-IDIOM-DICT',3,{'tier':t[1],'source_kind':t[3],'authority_level':t[5],'notes':t[6]},{'tier':t[0],'source_kind':t[2],'authority_level':t[4]})
 t=tokens[4];propose('SRC-M3-LEGGE-MENCIUS',4,{'title':t[1],'allowed_use':t[2],'notes':t[3]},{'title':t[0]})
 t=tokens[5]
 for sid in ('SRC-M3-SEP-DAO','SRC-M3-SEP-METAPHYSICS'):propose(sid,5,{'tier':t[1],'source_kind':t[3],'notes':sources[sid]['notes']+t[6]},{'tier':t[0],'source_kind':t[2],'authority_level':t[4]})
 t=tokens[6];sid='SRC-M3-OWEN-ANTHOLOGY';propose(sid,6,{'allowed_use':t[0],'notes':sources[sid]['notes']+t[1]})
 t=tokens[7];sid='SRC-M3-CHINACULTURE-QINGMING';propose(sid,7,{'allowed_use':t[1],'notes':sources[sid]['notes']+t[2]},{'allowed_use':t[0]})
 consumers=[c for p in proposals for c in p['actual_ENPR_consumers']];foreign=[{**c,'source_id':p['source_id']} for p in proposals for c in p['actual_ENPR_consumers'] if c['package'] not in ('allusions','culture')]
 savejl(OUT/'eight-source-exact-proposals-and-consumers.jsonl',proposals);save(OUT/'outside-current-CULTURE-ALLUSIONS-consumers.json',foreign);save(OUT/'qa.json',{'source_count':len(proposals),'field_operation_count':sum(len(p['exact_field_operations']) for p in proposals),'ENPR_consumer_rows':len(consumers),'unique_consumer_items':len({x['item_id'] for x in consumers}),'outside_CULTURE_ALLUSIONS_unique_items':sorted({c['item_id'] for c in foreign}),'outside_CULTURE_ALLUSIONS_ENPR_rows':len(foreign),'no_table_standard_signed_bytes_or_subject_written':True,'all_accessed_at_unchanged':all(p['before_row']['accessed_at']==p['proposed_after_row']['accessed_at'] for p in proposals),'LOC_unchanged':True,'candidate_dependency':{'path':lock['path'],'sha256':lock['sha256']},'original_P_sha256':PH,'script_sha256':sha(Path(__file__))});files_lock(OUT);print(json.dumps({'output_lock_sha256':sha(OUT/'output-locks.json'),'qa':str(OUT/'qa.json')}),flush=True)

if __name__=='__main__':main()
