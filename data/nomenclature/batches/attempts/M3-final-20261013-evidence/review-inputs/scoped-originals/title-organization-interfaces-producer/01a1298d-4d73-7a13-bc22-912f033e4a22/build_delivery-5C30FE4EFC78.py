"""Read-only construction of this job's review payload; stdout only, no installation.
Save its returned artifacts through apply_patch. No literary relationship is inferred here.
"""
import csv, hashlib, json, re, sys
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
TASK = '01a1298d-4d73-7a13-bc22-912f033e4a22'
AH = 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02/'
AY = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/'
BS = 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02/'
BX = 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02/'
CB = 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02/'
A = 'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/'
ORG = 'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/'
IDS = [332,1716,1718,1719,2583,3305,2471,3165,3069,3178,705,2369,2383,649]
def nom(n): return f'NOM-{n:06d}'
def digest(b): return hashlib.sha256(b).hexdigest().upper()
def read(p): return (ROOT/p).read_text(encoding='utf-8-sig')
def js(p): return json.loads(read(p))
def formatted(x): return json.dumps(x,ensure_ascii=False,indent=2)+'\n'
def lock(p):
    b=(ROOT/p).read_bytes()
    return {'path':p,'sha256':digest(b),'bytes':len(b)}

INPUTS = ['AGENTS.md','data/governance/schema.md','build/zh-critical.txt','build/manifests/paragraphs.jsonl',
 'build/manifests/source-units.jsonl','data/nomenclature/rendering-candidates.tsv','data/nomenclature/forms.tsv',
 *[A+s for s in ['adjudication.md','interface-dispositions.md','handoff-locks.json','input-locks.json','item-adjudication.tsv','form-adjudication.tsv']],
 *[AH+s for s in ['producer.md','scope-inputs.json','recall-paragraphs.jsonl','sources.md']],
 *[AY+s for s in ['producer.md','sources.md']],
 *[BS+s for s in ['counter-review.md','item-review.tsv','form-review.tsv','handoff-locks.json']],
 BX+'precise-delta.json',BX+'handoff-locks.json',
 CB+'handoff-locks.json',CB+'review-index.json',
 *[ORG+s for s in ['adjudication.md','producer-inherited.md','producer.md','counter-review.md','item-opinions.tsv','group-opinions.md','use-review-inherited.md','use-review.md','use-decisions-inherited.tsv','use-decisions.tsv','sources-inherited.md']]]

expected = {x['path']:x['sha256'] for x in js(A+'input-locks.json')['locks']}
expected.update({A+'adjudication.md':'7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6',A+'interface-dispositions.md':'BF83F7327DF9A939CCB3E0E2EB64687B64EB45C20507017CA12153160A401250',A+'handoff-locks.json':'BBE74401E47B00EE5E46C18B904AB59557A5C96AC3DEB4A02620AF752023734C','build/zh-critical.txt':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','build/manifests/paragraphs.jsonl':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD'})
locks=[lock(p) for p in INPUTS]
for x in locks:
    if x['path'] in expected and x['path']!='AGENTS.md': assert x['sha256']==expected[x['path']],x['path']
identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
assert identity['type']=='thread.started' and identity['thread_id']==TASK
paras={}
for lineno,line in enumerate(read('build/manifests/paragraphs.jsonl').splitlines(),1):
    x=json.loads(line);x['manifest_line']=lineno;paras[x['paragraph_id']]=x
scope=js(AH+'scope-inputs.json')
items={x['item_id']:x for x in scope['items']}
recall=[json.loads(l) for l in read(AH+'recall-paragraphs.jsonl').splitlines()]

# Explicit author decisions; the code only binds exact old strings and locators.
decisions=[
 (332,'IF01',AH,246,[('Outer Branch','outer division'),('Inner Branch','inner division')]),
 (1716,'IF02',AH,253,[('the Three Branches of the Soul-Refining Sect','the Three Branches of the Soul-Refining School')]),
 (1718,'IF03',AH,255,[('Soul-Extraction','Soul-Drawing'),('Extraction Peak','Drawing Peak')]),
 (1719,'IF03',AH,256,[('Spirit-Binding','Spirit-Locking')]),
 (2583,'IF04',AY,113,[('Corpse Yin Sect为本P有义可审的组织根接口，非本包接受组织项','Corpse Yin School沿组织既裁主名，职头判断继承本称谓原P/C/A'),('First King of the Corpse Yin Sect','First King of the Corpse Yin School')]),
 (3305,'IF04',AY,116,[('Corpse Yin Sect','Corpse Yin School'),('叙述全称含Sect','叙述全称含School')]),
 (2471,'IF05',AY,196,[('Divine Sect','Divine School')]),
 (3165,'IF05',AY,204,[('Divine Sect','Divine School'),('1498王林授予口气','1498水道子悬赏许位的口气')]),
 (3069,'IF05',AY,203,[('Great Soul Sect','Great Soul Order'),('门在此组织头Sect','门在此采用已裁组织头Order')]),
 (3178,'IF06',AY,208,[('Hall of Heavenly Punishment',"Hall of Heaven's Punishment")]),
 (705,'IF07',AH,412,[('Thunder Immortal Hall','Hall of the Thunder Immortals')]),
 (2369,'IF07',AH,418,[('Thunder Immortal Hall','Hall of the Thunder Immortals'),('三次回指短形可执行','两处完整称名回指可用短形；随后老者回指沿原叙述')]),
 (2383,'IF07',AH,419,[('Thunder Immortal Hall','Hall of the Thunder Immortals')]),
 (649,'IF07',AH,409,[('Thunder Immortal Hall','Hall of the Thunder Immortals')])]
ops=[];preview=[]
for num,iface,folder,line,replacements in decisions:
    path=folder+'producer.md';old=read(path).splitlines()[line-1];new=old
    for before,after in replacements:
        assert before in new,(path,line,before)
        new=new.replace(before,after)
    old_head=old.split('|')[2];new_head=new.split('|')[2]
    spans=[]
    for before,after in replacements:
        spans.append({'old':before,'new':after,'old_occurrences_in_line':old.count(before)})
    ops.append({'item_id':nom(num),'interface':iface,'input_path':path,'input_sha256':lock(path)['sha256'],'line':line,'anchor':items[nom(num)]['context_anchor'],'old_line_sha256_utf8':digest(old.encode()),'old':old,'new':new,'permitted_replacements':spans,'operation':'overlay only these fragments; never rewrite frozen input or replay the whole row over later accepted fields'})
    preview.append({'item_id':nom(num),'zh':items[nom(num)]['zh_form'],'interface':iface,'old_main':old_head,'new_main':new_head,'full_effective_local_row':new,'source_of_unmodified_judgments':'AH/AY → BS → 01a12964-d510-7a60-a127-19d25342cba5','new_combination_producer_task_id':TASK})
for num,line,old,new in [(1719,317,'Junior Brother of Spirit-Binding Peak','Junior Brother of Spirit-Locking Peak'),(649,401,'A True Envoy of the Thunder Immortal Hall','A True Envoy of the Hall of the Thunder Immortals'),(649,403,'Thunder Immortal Hall','Hall of the Thunder Immortals')]:
    path=AH+'producer.md';row=read(path).splitlines()[line-1];assert row.count(old)==1
    ops.append({'item_id':nom(num),'input_path':path,'input_sha256':lock(path)['sha256'],'line':line,'anchor':'SU-000368-P0068' if num==1719 else ('SU-000684' if line==401 else 'SU-000668-P0042'),'old_line_sha256_utf8':digest(row.encode()),'old':old,'new':new,'full_old_context':row,'operation':'exact fragment overlay only'})
form={'form_id':'FORM-000006','item_id':nom(649),'input_path':BS+'form-review.tsv','line':2,'field':'P_expression_or_shared_rule','old':'envoy of the Thunder Immortal Hall','new':'envoy of the Hall of the Thunder Immortals','anchor':'SU-000668-P0042','operation':'effective form overlay; C locator is evidence, not an edit target'}
form['input_sha256']=lock(form['input_path'])['sha256'];ops.append(form)

# Current registered candidates: only named fields of two old shortlisted rows.
# Rejected alternatives, provenance and receipts remain intact. NOM649's head is inherited unchanged.
registered=[]
reader=csv.DictReader(read('data/nomenclature/rendering-candidates.tsv').splitlines(),delimiter='\t')
for line,row in enumerate(reader,2):
    if row['item_id'] not in {nom(n) for n in IDS}:continue
    record={'line':line,'rendering_id':row['rendering_id'],'item_id':row['item_id'],'status':row['status'],'english_form':row['english_form']}
    registered.append(record)
    if row['rendering_id'] not in ['REND-000802','REND-001653']:continue
    old_name=row['english_form'];new_name='outer division' if row['item_id']==nom(332) else 'second-grade envoy of the Hall of the Thunder Immortals'
    for field in ['english_form','register','semantic_review','phonology_review','derivatives']:
        if old_name not in row[field]:continue
        ops.append({'item_id':row['item_id'],'input_path':'data/nomenclature/rendering-candidates.tsv','input_sha256':lock('data/nomenclature/rendering-candidates.tsv')['sha256'],'line':line,'rendering_id':row['rendering_id'],'field':field,'anchor':items[row['item_id']]['context_anchor'],'old':row[field],'new':row[field].replace(old_name,new_name),'operation':'candidate field overlay only; preserve status/receipt and all other fields; superseding literary rationale is producer.md, not the old boilerplate'})

byid={p['item_id']:p for p in preview}
routes=[]
for line,p in enumerate(recall,1):
    selected={i for v in p['matches'].values() for i in v}&set(byid)
    for i in sorted(selected):
        a=p['anchor'];source=paras[a];assert p['text']==source['zh_critical']
        for surface,owners in p['matches'].items():
            if i not in owners:continue
            for m in re.finditer(re.escape(surface),p['text']):
                excluded=i==nom(332) and a in ['SU-001129-P0054','SU-001160-P0083','SU-001238-P0025']
                new='envoy of the Hall of the Thunder Immortals' if surface=='雷仙殿使者' else byid[i]['new_main']
                routes.append({'item_id':i,'form_id':'FORM-000006' if surface=='雷仙殿使者' else None,'anchor':a,'paragraph_sha256':source['critical_sha256'],'manifest_line':source['manifest_line'],'recall_line':line,'source_surface':surface,'span_zero_based':[m.start(),m.end()],'disposition':'exclude_other_institution' if excluded else ('retain_canonical_head' if surface=='雷仙使者' else 'consume_inherited_use_with_local_combination'),'nominal_base':None if excluded else new,'grammar':'inherit the locked actual voice, number, determiner, modality and relation; nominal_base is not a replacement sentence','judgment':'IF01 outsider sense; P AH325 and this P source check' if excluded else byid[i]['interface']+'; AH/AY + BS + A actual-use rules; use-notes.md and local-use-decisions.json govern expanded and short consumption','nested_org':'consume once inside the complete designation; do not append a second org token'})

# Actual readings displayed by this task. Inherited source coverage is separate.
read_anchors=set()
read_ids={nom(n) for n in [332,1716,1718,1719,705,2369,2383,2583,2471,3069,3165]}
for p in recall:
    if any(read_ids.intersection(v) for v in p['matches'].values()):read_anchors.add(p['anchor'])
for a,p in paras.items():
    c=int(a[3:9]);t=p['zh_critical']
    if (195<=c<=210 and '内宗' in t) or (368<=c<=374 and re.search('三宗|三峰|抽魄|锁神',t) and not re.search('抽魄峰|锁神峰',t)) or (1116<=c<=1122 and re.search('八王|二王|三王',t)):
        read_anchors.add(a)
ranges={198:[(49,53),(119,123)],208:[(22,25),(40,42),(45,47)],368:[(28,32),(66,70)],369:[(48,51)],371:[(6,11)],374:[(2,6),(28,36)],711:[(19,21),(39,41)],851:[(20,24),(33,35),(45,60)],856:[(45,49)],1498:[(26,31)],1818:[(22,25)],1820:[(37,57)],1821:[(9,16)],1268:[(15,18)],1252:[(3,5)],1203:[(5,8)],1238:[(24,26)]}
for a,p in paras.items():
    c=int(a[3:9]);n=int(a[-4:])
    if any(lo<=n<=hi for lo,hi in ranges.get(c,[])):read_anchors.add(a)
source_reads=[{'anchor':a,'manifest_line':paras[a]['manifest_line'],'paragraph_sha256':paras[a]['critical_sha256'],'mode':'full paragraph displayed and read by this P'} for a in sorted(read_anchors)]
for a in read_anchors|{r['anchor'] for r in routes}:
    assert digest(paras[a]['zh_critical'].encode())==paras[a]['critical_sha256'],a

# Bind author-specified short and nested spans without deciding identity in code.
headings={json.loads(l)['source_unit_id']:(n,json.loads(l)) for n,l in enumerate(read('build/manifests/source-units.jsonl').splitlines(),1)}
local= json.loads((JOB/'local-use-decisions.json').read_text(encoding='utf-8-sig'))
local_bindings=[]
for index,d in enumerate(local['decisions']):
    for anchor in d['anchors']:
        if '-P' in anchor:
            p=paras[anchor];t=p['zh_critical'];file='build/manifests/paragraphs.jsonl';line=p['manifest_line'];h=p['critical_sha256']
        else:
            line,p=headings[anchor];t=p['heading_critical'];file='build/manifests/source-units.jsonl';h=digest(t.encode())
        surface=d['surface'];spans=[]
        if surface:
            spans=[[m.start(),m.end()] for m in re.finditer(re.escape(surface),t)]
            assert spans,(index,anchor,surface)
        local_bindings.append({'decision_zero_based':index,'item_id':d['item_id'],'anchor':anchor,'source_file':file,'line':line,'source_text_sha256':h,'source_surface':surface,'spans_zero_based':spans,'new_fragment':d['new'],'boundary':'longer explicit span takes priority over raw recall substring; NULL is context only; keep all other source wording'})

payload={'producer_task_id':TASK,'status':'proposed; requires independent C and eligible A','scope':[nom(n) for n in IDS],'forms':['FORM-000006'],'operations':ops,'previews':preview,'registered_candidates_audited':registered,'application_rule':'Assert exact input file digest and old field/fragment. Apply only the named edits to the effective layered candidate. Never write/replay an old full row, change receipt IDs, or install from this job. New subject is these operations plus the exact local-use decisions and use-notes; existing accepted semantic judgments keep their parent chain.'}
artifacts={
 'precise-payload.json':formatted(payload),
 'input-locks.json':formatted({'producer_task_id':TASK,'identity_event':identity,'locks':locks,'binding_note':'Actual input bytes; inherited projection F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C is not newly recomputed. Only relevant passages of package files read.'}),
 'actual-use-routes.jsonl':''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in routes),
 'local-use-bindings.json':formatted({'producer_task_id':TASK,'decisions_sha256':digest((JOB/'local-use-decisions.json').read_bytes()),'bindings':local_bindings}),
 'source-reading-register.json':formatted({'producer_task_id':TASK,'paragraphs_hash':expected['build/manifests/paragraphs.jsonl'],'new_reading_count':len(source_reads),'records':source_reads,'inherited_reading':'AH/AY complete actual-use reading and BS/A dispositions remain under original IDs; route entries outside this register are inherited, not claimed reread.'}),
 'combination-preview.md':'# 指定组合预览\n\n只列待独立 C 审查的本地组合；保原 A 语义与声源。详细短称/嵌套见 local-use-decisions.json 与 use-notes.md。\n\n|对象|旧主选定位|本次主选|\n|---|---|---|\n'+''.join(f"|{x['item_id']} {x['zh']}|{x['old_main']}|{x['new_main']}|\n" for x in preview)+'\nFORM-000006：`envoy of the Hall of the Thunder Immortals`；复数 `envoys of the Hall of the Thunder Immortals`。649 的 `Thunder Immortal envoy` 保留。3178 继承组织 P 已有完整职衔，仅按称谓表体例保 Master 首字大写。\n',
 'qa-report.json':formatted({'producer_task_id':TASK,'role':'producer','formal_install':False,'scope_items':len(IDS),'form_count':1,'exact_operations':len(ops),'raw_recall_occurrence_routes':len(routes),'raw_recall_unique_paragraphs':len({x['anchor'] for x in routes}),'form6_occurrences':sum(x['form_id']=='FORM-000006' for x in routes),'form6_paragraphs':len({x['anchor'] for x in routes if x['form_id']=='FORM-000006'}),'excluded_other_institution_occurrences':sum(x['disposition']=='exclude_other_institution' for x in routes),'local_decisions':len(local['decisions']),'bound_local_anchor_records':len(local_bindings),'new_read_paragraphs':len(source_reads),'read_heading_units':['SU-000684','SU-001116'],'input_assertions':'passed for dispatch hashes and relevant inherited A-lock entries; current AGENTS bound as actual policy','identity':'first thread.started matched','old_fragments':'all located in locked exact lines/fields','source_assertions':'all recall text and paragraph hash bindings matched; all manually declared local spans present','limits':'No literary acceptance. Generic short references inherit P/C/A; this index alone does not infer relationships, number or voice. No full-book new recall or all-institutions scan.'})
}
if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='list':print(formatted({k:len(v.encode()) for k,v in artifacts.items()}))
    elif len(sys.argv)==2: print(artifacts[sys.argv[1]],end='')
    else:print(formatted(artifacts))
