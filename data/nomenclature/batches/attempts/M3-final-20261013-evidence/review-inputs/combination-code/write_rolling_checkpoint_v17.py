"""Actual immutable safe handoff; no claim for unfinished standard packages."""
from pathlib import Path
import json
from prepare_use_association import sha,js,save,rel
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent

def main():
 path=WORK/'handoff-rolling-v14-v17-20261013.json';assert not path.exists()
 candidates=[]
 for name in ('all-scopes-v11','all-scopes-v12','all-scopes-v13','all-scopes-v14'):
  p=WORK/name;candidates.append({'directory':rel(p),'output_lock_sha256':sha(p/'output-locks.json'),'qa':js(p/'qa.json')})
 standards=[]
 for name in ('standard-package-materials-v15','standard-package-persons-v16','standard-packages-titles-formations-v17'):
  p=WORK/name
  if (p/'output-locks.json').is_file():standards.append({'directory':rel(p),'output_lock_sha256':sha(p/'output-locks.json'),'qa':js(p/'qa.json'),'guard_record':{'path':rel(p/'guard-and-input-binding.json'),'sha256':sha(p/'guard-and-input-binding.json'),'actual_record':js(p/'guard-and-input-binding.json')}})
  else:standards.append({'directory':rel(p),'state':'not run/not frozen; no standard P or M2 guard result claimed'})
 archives=[]
 for v in range(14,18):
  p=WORK/f'evidence-archive-v{v}';ix=p/'installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence'/f'archive-index-v{v-1}.json'
  archives.append({'directory':rel(p),'output_lock_sha256':sha(p/'output-locks.json'),'index':{'path':rel(ix),'sha256':sha(ix)}})
 data={'mechanical_task_id':'/root/m3_final_combination_astra','main_task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','state':'Immutable checkpoint. No own writer or guard active at publication; unsigned candidates are not P signatures or acceptance. Only root formally writes. M3-only; no M4/translation/publication.','candidates':candidates,'standards':standards,'archives':archives,
 'known_protected_scope':'ABILITIES v13 now same actual P signed E8AD1591… and actual C dispatched; do not mutate. Old E397/C/A remains rework-required.0079 actual DC8 P and its actual C/A are protected;15 A rework items await same P exact packet.0080/ORGANIZATIONS actual signed v8 protected.0078 v14 now actual P3E80CF0C…; protect it. No receipt or formal source writes made here.',
 'materialized_boundaries':['v11 only12 MATERIALS owner fields; prior37 complete AX/BG relations,6 prose repairs and46exact missing attachments retained.4 legitimate controls remain.134 other item_records unchanged in v15.','v12 PERSONS30fields/100current destinations plus4typed condition destinations/2text-current duplicates;25 complete original-P wrappers=14BV uses with2BZ overrides+11textual overlays.197 unaffected item_records byte-identical.335prior extra records plus25=360;43723oldaggregate raw/current unchanged.52exact necessary archive paths reachable, not recursive completeness.','v13 37fields=23TITLES+5aliases+9places/formations root;10M3subjects changed,all3355M2same.9current fields in3existingformation records;175Nie effective bindings explicit without changing upstream spans;15BC rules fully attached;10new exact P wrappers=7titlecomponents including1generic exclusion+2titletextoverlays+1new1518 sourcebinding.370extra records total.5newfullconditions.','v14 only70current alias copy fields across14WANGLINhandoffs.Whole old alias arrays retained as explicit historical. Tables, subjects,current-use,raw,and all nonWANGLINhandoffs byte-unchanged fromv13.','archive-v17 adds13specificallynamedC gaps plus2realC locator files:9EF/EI withC-supplementbyteequality,4U4O01. Signed P references unchanged; root must carry explicit final appendix without claiming old P signed futureindex.'],
 'pending_boundaries':['If TITLES/FORMATIONS v17 absent above: script make_titles_formations_standard_v17.py has no completed standard result. First TITLES must run real public guard; secondFORMATIONS pure canonical manifest only in that same synchronous invocation, with actual read-set and before/after locks. No borrowing priorMATERIALS/PERSONSguard.','PLACES/WANGLIN are not newly issued standard P. Original P remaining full scope and any exact deltas must return before final confirmation.5aliasesand3localbullchoices/current1518/Nie175already materialized, not literature accepted.','Root reports new original-P MEASURES1931 and MATERIALS HAU narrow proposals received but not yet forwarded as exact locked input at this checkpoint-script edit. Do not ask P to confirm oldv14MEASURES/v15MATERIALS as final before those true successors are combined. Preserve all their already-materialized current conditions and earlier fields.','SPECIES actual A105adopt/190N2boundedrepair and sharedHAU interface await exact same-P returned packet;do not change sharedsource metadata from C alone.12 actualENPR consumers includeNOM48/94/112/120/141/190/221/296/592/1524/1525/1526.','Culture/species actual A further local dispositions and names/places original-P exact confirmations remain root-coordinated. Do not reopen unchanged literary chain or alter signed packets.','Technical compatibility candidates remain not formally installed; current formalpipelineC1C084…/M2snapshot423640…/registryFCFAC98…lastverified. No full formalacceptanceQA claimed.'],
 'receipt_and_numbering_boundary':'Old6001–6054 preserved; ABILITIESrework6101/6102/6103 uniquely reserved earlier androotacknowledged. No furtherIDs allocated this segment.6977–6985oldsuccessors unchanged. PROJECTreservations not used.',
 'historical_files':'All earlier candidates/scripts/outputlocks remain frozen. v14 MATERIALS standard was only an internal intermediate and is superseded byv15; do not dispatch it. EarliercheckpointJSONs are history, this is later actual state.',
 'script_sha256':sha(Path(__file__))}
 save(path,data);print(json.dumps({'handoff_path':rel(path),'sha256':sha(path)}))

if __name__=='__main__':main()
