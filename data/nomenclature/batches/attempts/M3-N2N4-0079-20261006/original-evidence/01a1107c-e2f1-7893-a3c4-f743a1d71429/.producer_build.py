import json, hashlib, pathlib, re, copy, collections
ROOT=pathlib.Path(r'.')
JOB=ROOT/'build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01'
TASK='01a1107c-e2f1-7893-a3c4-f743a1d71429'
OLD=ROOT/'build/cli-construction/m3-0079-literary-producer-20261006-m/job-01'
C=ROOT/'build/cli-construction/m3-0079-literary-counter-20261006-r/job-01'
A=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-0079-20261006/adjudication.md'

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest().upper()
def read_jsonl(p): return [json.loads(line) for line in pathlib.Path(p).read_text(encoding='utf-8-sig').splitlines() if line.strip()]
def write_jsonl(p, rows):
    pathlib.Path(p).write_bytes(('\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in rows)+'\n').encode('utf-8'))
def assert_lock(path, expected):
    actual=sha(path)
    if actual != expected.upper(): raise RuntimeError(f'LOCK MISMATCH {path}: {actual} != {expected}')
    return actual

started=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
assert started.get('type')=='thread.started' and started.get('thread_id')==TASK
oldhand=json.loads((OLD/'handoff-locks.json').read_text(encoding='utf-8-sig'))
chand=json.loads((C/'handoff-locks.json').read_text(encoding='utf-8-sig'))
assert_lock(OLD/'handoff-locks.json','0FA1A45A8A818D10AE48D154AD7C3A1DC8C76984DF3D8BDA8B690346451DD0A7')
assert_lock(C/'handoff-locks.json','36CB632207B11136883AB75DA004FC46103F12867F04AA9BD9866481E6102B0D')
assert_lock(A,'5C27E552531DDA8797A605160365F250E365824C07BC2BA44ACB7EC0306E57A6')
for ent in oldhand['inputs']+oldhand['outputs']: assert_lock(ROOT/ent['path'],ent['sha256'])
for ent in chand['outputs']: assert_lock(ROOT/ent['path'],ent['sha256'])

prior_choices=read_jsonl(OLD/'item-choices.jsonl')
assert len(prior_choices)==94 and len({x['item_id'] for x in prior_choices})==94
cjson=json.loads((C/'counter-review.json').read_text(encoding='utf-8-sig'))
crecs={x['item_id']:x for x in cjson['items']}
assert len(crecs)==94

choices={
'NOM-000029':'Primordial Infant','NOM-000053':'Qi Condensation Stage','NOM-000072':'Primordial Infant Stage',
'NOM-000095':'Primordial-Infant Transformation','NOM-000096':'Primordial-Infant Transformation Stage',
'NOM-000110':'Fourteenth Layer of Qi Condensation','NOM-000150':'Middle Primordial Infant Stage',
'NOM-000152':'Late Primordial Infant Stage','NOM-000167':'Early Primordial Infant Stage',
'NOM-000355':'Tripod-Questioning Stage','NOM-000374':'Early Primordial-Infant Transformation Stage',
'NOM-000419':'Early Tripod-Questioning Stage','NOM-000435':'Middle Primordial-Infant Transformation Stage',
'NOM-000438':'Late Primordial-Infant Transformation Stage','NOM-001009':'Void Spirit Realm',
'NOM-001016':'Heaven-Treading','NOM-001054':'Void Ordeal','NOM-001055':'Void-Nie Realm',
'NOM-001684':'Nine-Turn Karmic-Fire Ordeal','NOM-001962':'Two Yin-and-Yang Insights',
'NOM-001981':'Profound Ordeal','NOM-002039':'False Completion in the Lingdong Stage',
'NOM-002110':'Half-Transformation Realm','NOM-002699':'Second Step of Cultivation',
'NOM-002783':'First Layer of Qi Condensation','NOM-002786':'Second Layer of the Qi Condensation Stage',
'NOM-002795':'Third Layer of the Qi Condensation Stage','NOM-002821':'Phantom Infant Realm',
'NOM-002865':'False-Transformation Realm','NOM-002930':'Yin Insight','NOM-002931':'Yang Insight',
'NOM-002974':'Third Step of Cultivation','NOM-003275':'Divine Beginning Realm'
}
reasons={
'NOM-000029':'The entity uses hands, eyes, grasping and bodily posture; “infant” keeps the embodied head while “primordial” keeps the local cultivated referent. This does not make it a soul.',
'NOM-000053':'Qi Condensation Stage remains the parent English term; exact layer routes now choose one current child item, while estimates and unregistered exact layers keep a shared ordinal construction.',
'NOM-000072':'Shares the embodied Primordial Infant root and keeps Stage as the local realm form; it does not convert every reference into the entity itself.',
'NOM-000095':'Shares the Primordial Infant image while naming transformation. Local sequence and speaker govern what changes; the early total-body claim is not a universal mechanism.',
'NOM-000096':'Shares the Primordial-Infant Transformation root with Stage. The literal 婴便期 span remains tied to the uninstalled one-character M1 request.',
'NOM-000110':'Retains the registered Fourteenth Layer name; exact source routes now point here alone, with Qi Condensation Stage only as the compositional parent.',
'NOM-000150':'Retains the mid-stage relation under the embodied Primordial Infant root; fullness, nearness and comparison remain local modifiers.',
'NOM-000152':'Retains the late-stage relation under the same root; “late” is not proof of completed deification.',
'NOM-000167':'Retains the early-stage relation under the same root.',
'NOM-000355':'“Tripod-Questioning Stage” keeps the concrete inquiry image and political pressure without making the stage a quest to find an artifact. It is a deliberate, readable coined compound.',
'NOM-000374':'Shares the Primordial-Infant Transformation root; this local first transformation step is not the macro cultivation First Step.',
'NOM-000419':'Keeps the early-stage form under Tripod-Questioning; local shortening and object modifiers follow that head.',
'NOM-000435':'Keeps the middle-stage relation under the coordinated transformation root.',
'NOM-000438':'Keeps the late-stage relation under the coordinated root; late or near-peak wording does not itself assert ascent.',
'NOM-001009':'Retains Void Spirit Realm for established uses. For 空灵俱灭的气息, P proposes only “an aura of utter extinction,” treating the Chinese as one integrated local image without splitting entities or asserting a realm.',
'NOM-001016':'Bare nominal root is Heaven-Treading. Heaven-Treading Way is retained only for FORM-000412; bridges, the eye, steps and poetic verbs get local constructions in the overlay.',
'NOM-001054':'Void Ordeal retains 劫 without importing the time-unit sense of kalpa or answering the source’s question by naming an apex.',
'NOM-001055':'Void-Nie Realm remains the actual realm. “Secondary Void-Nie grade” is an artifact-grade modifier only where the object and truth conditions support it; 7 pill spans leave for NOM-000963.',
'NOM-001684':'Retains the item and all three registered forms. A three-ordeal count is local to SU-001399-P0034; no rule assigns three ordeals to every turn.',
'NOM-001962':'“Insight” follows the local experience and conception changes in SU-000425-P0015—P0017, not a plan or intention. The two insights remain distinct.',
'NOM-001981':'Profound Ordeal is the singular base. Counted plurals, approximate spans, ordinals and the explicitly complete Nine Profound Ordeals are realized separately; no use is called a kalpa.',
'NOM-002039':'Removes unsupported “Great”; False Completion in the Lingdong Stage preserves the source’s limited 假圆满 claim.',
'NOM-002110':'Half-Transformation keeps 半 and shares the Transformation root; it does not assert quasi-divinity or identify a half-divine species.',
'NOM-002699':'The Second Step of Cultivation is the macro term. d2 n58 returns here while keeping the old ancestor’s wish and future condition.',
'NOM-002783':'Exact first-layer uses resolve to this active child item; the parent stage supplies only the compositional wording.',
'NOM-002786':'Exact second-layer uses resolve to this active child item; unachieved status and estimates remain in their local clauses.',
'NOM-002795':'Exact third-layer uses resolve to this active child item; approximate 二三 and similar spans stay approximate.',
'NOM-002821':'Phantom Infant keeps the local comparison with Primordial Infant while naming a simulated state with no infant entity.',
'NOM-002865':'False-Transformation shares the Transformation root and retains 假; it does not mean a false spirit or merge with Half-Transformation.',
'NOM-002930':'Yin Insight names the Yin-side experience/conception, not an intention to act.',
'NOM-002931':'Yang Insight names the paired Yang-side experience; the further washing remains a condition before pressing into the next realm.',
'NOM-002974':'Third Step of Cultivation remains the macro name. The 42 full-paragraph short-name cases are added as Third-Step powerhouse/cultivator constructions, without limiting the class to those 42.',
'NOM-003275':'Divine Beginning Realm keeps 始 linked to the adjacent Divine Beginning wording, while preserving the distinct Realm head and the seller’s reported 80% confidence; no identity is inferred.'
}
alternatives={
'NOM-000029':('Embryonic Core','Preserves cultivation function but makes Core the head and weakens the repeatedly embodied infant entity; Nascent Soul adds unsupported soul ontology.'),
'NOM-000072':('Embryonic Core Stage','Same head problem as the entity; Stage itself is retained.'),
'NOM-000095':('Embryo Transformation','Drops the selected embodied-infant relation; the transformation remains speaker- and stage-bound.'),
'NOM-000096':('Embryo Transformation Stage','Same root defect; the source-letter request is not yet installed.'),
'NOM-000355':('Tripod Quest','Rejected because Quest suggests a journey to obtain a tripod; Questioning retains the asking image and its political force.'),
'NOM-001054':('Void Apex','Rejected because it deletes ordeal and prematurely names a terminal position.'),
'NOM-001962':('Two Yin-Yang Intentions','Rejected because it reads as two purposes and blurs the two distinct insights.'),
'NOM-001981':('Nine Profound Ordeals as an invariant headword','Usable only for an explicitly complete set; singular, counted and ordinal uses require inflection.'),
'NOM-002039':('False Great Perfection of the Lingdong Stage','Great is not supported by 假圆满.'),
'NOM-002110':('Quasi-Divine Stage','Shifts a cultivation relation toward quasi-divinity.'),
'NOM-002821':('Phantom-Embryo Realm','Breaks the coordinated infant-image relation with 元婴.'),
'NOM-002865':('False-Spirit Realm','Can mean a counterfeit spirit rather than a pre-Transformation state.'),
'NOM-003275':('Divine-Origin Realm','Changes the shared Beginning root and suggests an unsupported distinction.')
}
for row in prior_choices:
    iid=row['item_id']; cr=crecs[iid]
    row['counter_review_recommendation']=cr['recommendation']
    row['counter_review_issue_refs']=cr.get('issue_refs',[])
    row['producer_rework_task_id']=TASK
    if cr['recommendation']=='accepted':
        row['p_rework_disposition']='inherit the exact bounded P choice and C-stated limits; not formal acceptance'
    elif cr['recommendation']=='rework-required':
        row['p_rework_disposition']='P reworked this item/use policy; awaits distinct bilingual C and adjudication'
    else:
        row['p_rework_disposition']='conditional local candidate supplied; source or ambiguity boundary remains unresolved pending C/A'
    if iid in choices: row['producer_choice']=choices[iid]
    if iid in reasons:
        row['producer_reason']=reasons[iid]; row['p_rework_reason']=reasons[iid]
    if iid in alternatives:
        alt,why=alternatives[iid]
        row['meaningful_alternative']={'english':alt,'disposition':'not selected in this P rework','n3_comparison':why}
    if iid=='NOM-000029':
        row['n3_local_function']='A cultivated, infant-shaped entity with bodily agency; by metonymy it can name corresponding attainment, but it is not a generic soul.'
        row['use_policy']='Use the countable head Primordial Infant for a manifested entity; use cultivation at the Primordial Infant Stage or a cultivator at that Stage for attainment/practitioner. Do not use soul. Keep NOM-000072 distinct.'
        row['n2']['correspondence']='embryo-imagery-only; English head selected from this novel’s embodied entity uses'
    elif iid=='NOM-000072': row['use_policy']='Use Primordial Infant Stage for the realm; use a cultivator at the Primordial Infant Stage for practitioner metonymy. Do not turn an entity mention into the realm.'
    elif iid in {'NOM-000095','NOM-000096','NOM-000374','NOM-000435','NOM-000438'}:
        row['n3_local_function']='A local transformation term whose described bodily/primordial-spirit sequence depends on speaker and passage; no universal mechanism is inferred.'
        row['use_policy']='Share Primordial-Infant Transformation across root and stage forms. At SU-000406-P0011—P0016, body change precedes primordial-spirit consolidation; preserve this local account and adjacent infant/adolescent/adult simile without turning it into a universal rule.'
    elif iid=='NOM-000110': row['use_policy']='Exact fourteenth-layer forms route to this existing child item only; do not also assign the full phrase to NOM-000053. Preserve who says it and whether it is asserted or asked.'
    elif iid=='NOM-000053': row['use_policy']='Generic Qi Condensation Stage is the parent template. Exact 1st/2nd/3rd/14th forms route to existing child items only; other exact numbers use the shared ordinal template; approximate ranges remain approximate. Preserve both speakers at SU-000051-P0037/P0038.'
    elif iid in {'NOM-000150','NOM-000152','NOM-000167'}: row['use_policy']='Share the Primordial Infant Stage root; retain early/middle/late, near/full, comparison, speaker and attainment limits at each span.'
    elif iid=='NOM-000355':
        row['n3_local_function']='The seventh early realm, named through a question about the tripod with political-pressure resonance; ordinary competitive 問鼎 uses are not this realm.'
        row['use_policy']='Realm: Tripod-Questioning Stage; short referential 鼎期老怪: old monsters at the Tripod-Questioning stage. Ordinary 問鼎天地/天下: vie for supremacy in the world; within 长尊会: vie for supremacy within the assembly; 问鼎之晶 remains a Tripod-Questioning crystal object.'
        row['n2']['english_source_ids']=list(dict.fromkeys(row['n2'].get('english_source_ids',[])+['N2E-ZUO-LEGGE']))
    elif iid=='NOM-000419': row['use_policy']='Early Tripod-Questioning Stage; preserve early/near/peak wording and use old monsters at the Tripod-Questioning stage for local short forms.'
    elif iid=='NOM-001009': row['use_policy']='Void Spirit Realm remains the head for established uses. At SU-002007-P0026, use the integrated bounded phrase an aura of utter extinction; do not expand it into two entities, a new realm or an asserted NOM-001009 referent.'
    elif iid=='NOM-001016':
        row['use_policy']='Bare name: Heaven-Treading. FORM-000412 alone: Heaven-Treading Way. Bridge: Heaven-Treading Bridge; eye: Heaven-Treading Eye; the named technique 踏天一步: Heaven-Treading Step; 第四步踏天: the Fourth Step of Heaven-Treading. Verbal/poetic uses: tread Heaven/the heavens. Never append Way across the class. Exclude SU-001916-P0034 as 初踏天尊之列 (newly joined the ranks of the Celestial Venerables).'
    elif iid=='NOM-001054': row['use_policy']='Void Ordeal retains the calamity/ordeal sense. Use Void-Ordeal Realm only when local syntax supplies Realm; keep it distinct from Profound Ordeal and do not call it kalpa or apex.'
    elif iid=='NOM-001055': row['use_policy']='Actual realm: Void-Nie Realm; realm/status short forms follow local syntax. For 次空涅 artifact-grade uses, place secondary Void-Nie grade before or after the actual artifact head as English requires. Preserve explicit false label/aura-only distinctions at SU-001036-P0002 and SU-001175-P0051. Route 7 涅空丹 spans to NOM-000963; route 6 local status/realm interfaces to this item plus NOM-002974. Never reverse the Chinese.'
    elif iid=='NOM-001684': row['use_policy']='Keep Nine-Turn Karmic-Fire Ordeal and all three registered forms. State three ordeals only at local SU-001399-P0034 scope; do not derive three ordeals per turn or fill in nine-turn mechanics.'
    elif iid in {'NOM-001962','NOM-002930','NOM-002931'}:
        row['n3_local_function']='One of the Yin/Yang cultivation insights or local experiential thresholds explicitly described as 体会/感悟 and an 意境 washed through.'
        row['use_policy']='Use Yin Insight, Yang Insight, and Two Yin-and-Yang Insights. Keep them separate; preserve the further-washing condition before the next cultivation threshold; do not equate these with Yin deficiency/Yang excess or imported doctrine.'
        row['n2']['english_source_ids']=list(dict.fromkeys(row['n2'].get('english_source_ids',[])+['SRC-M3-IEP-YINYANG']))
    elif iid=='NOM-001981':
        row['n3_local_function']='The ordeal name repeated through one to nine ordeals before entry into the Void-Ordeal Realm; its local count is not the realm itself.'
        row['use_policy']='Base singular Profound Ordeal; counted plural (three Profound Ordeals); ordinal (the fourth/eighth/ninth Profound Ordeal); only a passage explicitly meaning the complete set may use the Nine Profound Ordeals. Use Profound-Ordeal cultivator/cultivation/power for status compounds without implying all nine passed. Preserve approximate counts, claims and speaker.'
        row['n2']['english_source_ids']=list(dict.fromkeys(row['n2'].get('english_source_ids',[])+['N2E-DILA-KALPA']))
    elif iid=='NOM-002039': row['use_policy']='False Completion in the Lingdong Stage; no Great. Preserve the speaking source and do not infer a new stage or corrected fourteenth-layer claim.'
    elif iid in {'NOM-002110','NOM-002865'}:
        row['n3_local_function']='A pre- or half-Transformation local stage/state; wording aligns with Spirit Transformation but does not equate the two entries or assert quasi-divinity.'
        row['use_policy']='Use Half-Transformation Realm for 半神境界 and False-Transformation Realm for 假神境界; retain distinct Chinese object, local condition and speaker. Neither means a species, false spirit or actual Spirit Transformation.'
    elif iid=='NOM-002699': row['use_policy']='Macro name Second Step of Cultivation. Route d2 n58 at SU-000663-P0018 here; preserve wanted-to-know and future condition after reaching this Step. Other X local sequences retain their routes.'
    elif iid in {'NOM-002783','NOM-002786','NOM-002795'}: row['use_policy']='Exact layer forms route here as the sole layer target, with NOM-000053 only as the lexical parent/root. Keep numerals, estimates and unattained/conditional language.'
    elif iid=='NOM-002821':
        row['n3_local_function']='A phantom/simulated state compared to Primordial Infant, without an actual infant entity.'
        row['use_policy']='Phantom Infant Realm is a state name; it does not imply a spirit, ghost or physical Primordial Infant.'
    elif iid=='NOM-002974': row['use_policy']='Macro name Third Step of Cultivation. Render 三步大能 as Third-Step powerhouse and 三步修士 as Third-Step cultivator according to syntax; preserve negation, hearsay, comparison, hypothetical, short-of-attainment, ability opposition and borrowed power. The 42 audited additions are not a scope limit.'
    elif iid=='NOM-003275': row['use_policy']='Divine Beginning Realm keeps 始 linked to NOM-001977 神之始, but retains the Realm head and separate object. For the animal-bone-seller account keep the explicit 80% confidence; do not turn it into a general guarantee.'
    if iid in {'NOM-000177','NOM-000193'}:
        anchor='SU-000169-P0097' if iid=='NOM-000177' else 'SU-000289-P0026'
        raw='化身后期' if iid=='NOM-000177' else '化身中期'
        row['conditional_source_binding']={'anchor':anchor,'current_source_form':raw,'request':'身→神 only in this exact span; supported by P/C/A but not installed','if_controlled_M1_patch_lands':row['producer_choice'],'until_then':'Use the explicitly source-bound provisional wording; do not claim generated Chinese already says 化神. See exact local overlay.'}
    if iid=='NOM-000096':
        row['conditional_source_binding']={'anchor':'SU-000298-P0025','current_source_form':'婴便期','request':'便→变 only in this exact span; supported but not installed','if_controlled_M1_patch_lands':row['producer_choice'],'until_then':'English is a P candidate grounded by the same-paragraph 婴变 reference; do not claim the source has been corrected or normalized.'}
    row['status']='P proposal only; frozen for distinct bilingual counter-review, explicit adjudication and automated QA; not accepted, assembled, assigned a formal tail ID or receipted'

assert collections.Counter(x['recommendation'] for x in cjson['items'])=={'rework-required':32,'accepted':59,'unresolved':3}

usage_path=ROOT/'build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl'
usage=read_jsonl(usage_path)
use_by_id=collections.defaultdict(list)
for x in usage:
    for iid in x.get('candidate_item_ids',[]): use_by_id[iid].append(x)
paragraphs={x['paragraph_id']:x for x in read_jsonl(ROOT/'build/manifests/paragraphs.jsonl')}
def paragraph_hash(anchor): return paragraphs[anchor]['critical_sha256'] if anchor in paragraphs else None
def excerpt(text,start,end,pre=36,post=48): return text[max(0,start-pre):min(len(text),end+post)].replace('\n',' ')
def verify_span(anchor,start,end,source):
    p=paragraphs.get(anchor)
    return bool(p and p['zh_critical'][start:end]==source)
def verify_overlay_record(x):
    anchor=x['source_anchor']; start,end=x['source_span']; surface=x.get('source_surface')
    if anchor in paragraphs:
        if not verify_span(anchor,start,end,surface): raise RuntimeError(f'overlay source span mismatch {x.get("overlay_id")} {anchor}:{start}')
        unit=x.get('expanded_source_unit')
        if unit and unit not in paragraphs[anchor]['zh_critical']: raise RuntimeError(f'expanded source unit not exact in {anchor}: {unit}')
    else:
        if not anchor.endswith('#heading') or surface not in x.get('source_context_excerpt',''):
            raise RuntimeError(f'heading source linkage missing {x.get("overlay_id")} {anchor}')
        unit=x.get('expanded_source_unit')
        if unit and unit not in x.get('source_context_excerpt',''):
            raise RuntimeError(f'heading expanded unit not in locked context {x.get("overlay_id")}: {unit}')

route_rows=read_jsonl(OLD/'derived-use-routing.jsonl')
route_manifest=route_rows[0]
d1=[x for x in route_rows[1:] if x.get('src')=='d1']
d2=[x for x in route_rows[1:] if x.get('src')=='d2']
assert len(d1)==243 and len(d2)==1034
range_map={'二三':(2,3),'三四':(3,4),'八九':(8,9),'七八':(7,8),'一二':(1,2),'十二三':(12,13)}
digit={'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'两':2}
def parse_cn_num(s):
    if s.isdigit(): return int(s)
    if s in range_map: return range_map[s]
    if s=='十': return 10
    if s.startswith('十'): return 10+digit.get(s[1:],0)
    if '十' in s:
        a,b=s.split('十',1); return digit.get(a,1)*10+digit.get(b,0)
    if len(s)==1: return digit.get(s)
    return None
ordinals={1:'first',2:'second',3:'third',4:'fourth',5:'fifth',6:'sixth',7:'seventh',8:'eighth',9:'ninth',10:'tenth',11:'eleventh',12:'twelfth',13:'thirteenth',14:'fourteenth',15:'fifteenth'}
layer_counts=collections.Counter()
for x in d1:
    if x.get('r')!='CL': continue
    if not verify_span(x['a'],x['x'][0],x['x'][1],x['s']): raise RuntimeError(f'layer source span mismatch {x}')
    m=re.search(r'([一二三四五六七八九十两\d]+)层$',x['s'])
    if not m: raise RuntimeError(f'cannot parse layer {x}')
    tok=m.group(1); nums=parse_cn_num(tok)
    if isinstance(nums,tuple):
        lo,hi=nums; target='NOM-000053'
        english=f'around the {ordinals[lo]} or {ordinals[hi]} layer of the Qi Condensation Stage'
        precision='estimate; never select an exact child'
    else:
        n=nums
        if n in (1,2,3,14):
            target={1:'NOM-002783',2:'NOM-002786',3:'NOM-002795',14:'NOM-000110'}[n]
            english={1:'First Layer of Qi Condensation',2:'Second Layer of the Qi Condensation Stage',3:'Third Layer of the Qi Condensation Stage',14:'Fourteenth Layer of Qi Condensation'}[n]
            precision='exact numeral; one child item is the sole route target'
        else:
            target='NOM-000053'; english=f'the {ordinals[n]} layer of the Qi Condensation Stage'
            precision='exact numeral with no separate active layer item; parent template'
    layer_counts[target]+=1
    x['original_to']=x.get('to'); x['to']=[target]
    x['layer_target']=target; x['lexical_parent_id']='NOM-000053' if target!='NOM-000053' else None
    x['english_unit']=english; x['source_layer_token']=tok; x['precision_rule']=precision; x['p_rework_reader_task_id']=TASK
assert layer_counts=={'NOM-000053':61,'NOM-002783':17,'NOM-002786':4,'NOM-002795':23,'NOM-000110':4}, layer_counts
for x in d2:
    if x.get('n')==58:
        assert x['a']=='SU-000663-P0018' and x['r']=='X' and x.get('e')==58
        x['original_route']='X/local_named_framework'; x['r']='S2'; x['to']='NOM-002699'; x.pop('e',None)
        x['english_unit']='Second Step of Cultivation'
        x['local_reading']='The elder wanted to know what Wanhuan Tianmodao would be like after he reached the macro Second Step of Cultivation.'
        x['preserve']='Keep wanted-to-know as purpose and the future/conditional after-reaching clause; do not say the elder attained the Step.'
        x['p_rework_reader_task_id']=TASK
    elif x.get('r')=='S2': x['english_unit']='Second Step of Cultivation'
    elif x.get('r')=='S3': x['english_unit']='Third Step of Cultivation'
route_manifest=copy.deepcopy(route_manifest)
route_manifest['d1_judgments']['cultivation_level']=109
route_manifest['d1_layer_routes']={'NOM-002783':17,'NOM-002786':4,'NOM-002795':23,'NOM-000110':4,'parent_template_NOM-000053':61}
route_manifest['d2_route_counts']={'NOM_002699':201,'NOM_002974':756,'local_exception':77}
route_manifest['local_exceptions']=[x for x in route_manifest.get('local_exceptions',[]) if x.get('filter_ordinal')!=58]
route_manifest['rework_corrections']=[{'source':'d2','filter_ordinal':58,'anchor':'SU-000663-P0018','from':'X/local_named_framework','to':'S2 / NOM-002699','reason':'macro Second Step, not a step inside Wanhuan Tianmodao'}]
route_manifest['reader_attribution_correction']='109 layers and 134 first-step derivations were read by N4 early-continuation task 01a10fd7-297d-7420-9575-bc4f650e469a; old P prose misstated job-05. Corrected here only; old files are untouched.'
route_manifest['d1_english_templates']={'exact_active_children':{'1':'First Layer of Qi Condensation','2':'Second Layer of the Qi Condensation Stage','3':'Third Layer of the Qi Condensation Stage','14':'Fourteenth Layer of Qi Condensation'},'other_exact':'the [ordinal] layer of the Qi Condensation Stage','estimates':'around the [ordinal] or [ordinal] layer of the Qi Condensation Stage; never round to one child'}
route_manifest['overlay_schema']='Subsequent literary_use_overlay records bind exact source anchor/span, source unit/context, one P-selected English unit, target IDs and limits. They are phrase units, not duplicate sentence translations; surrounding source syntax is rendered once.'

third_specs=[
('a Third-Step cultivator','Keep the concession even if; do not imply attained status.'),
('a Third-Step powerhouse','Preserve the possible future of becoming.'),
('a Third-Step powerhouse','Preserve the hundred-year condition and possibility.'),
('a Third-Step powerhouse','Second same-paragraph span; retain its own predicate and possibility.'),
('a Third-Step powerhouse','Keep as a person-category label.'),
('a Third-Step powerhouse','Keep the source relation enslaved by; do not add possession.'),
('Third-Step powerhouses','Plural category.'),
('Third-Step powerhouses','Plural category in this comparison.'),
('a Third-Step powerhouse','Keep conditional/possible attainment.'),
('the oppressive pressure exerted by Third-Step powerhouses','English unit expands through 威压; translate pressure only once.'),
('a Third-Step powerhouse','Keep explicit negation; do not infer presence.'),
('a Third-Step powerhouse','Keep even as a limiting comparison.'),
('Third-Step powerhouses','Keep hearsay/comparison attributed in the surrounding clause.'),
('a Third-Step powerhouse','Keep rhetorical/questioning force.'),
('a Third-Step powerhouse','Keep as the object of refine; do not convert into a rank name.'),
('a Third-Step powerhouse','Preserve uncertainty about whether one exists.'),
('a Third-Step powerhouse','Keep Wang Lin as the named subject/counterexample.'),
('a Third-Step powerhouse','Preserve even-if-not and one-step-away qualification.'),
('a Third-Step powerhouse','Attainment is future to the source event.'),
('a Third-Step powerhouse','Keep aspiration and the incense obstruction.'),
('the dignity of a Third-Step powerhouse','Use of, not an automatic possessive.'),
('a Third-Step powerhouse','The surrounding verb is counterfactual; do not turn it into fact.'),
('a technique of a Third-Step powerhouse','Use of; map the longer 之术 phrase and do not duplicate the source noun.'),
('a Third-Step powerhouse','Keep simultaneous while-clause and speaker’s social stance.'),
('a Third-Step powerhouse','Preserve not-yet-at-the-Third-Step status in the surrounding clause.'),
('Third-Step powerhouses','Keep between as the local relation.'),
('Third-Step powerhouses','Second matching span in this paragraph; preserve the distinct encountered-person reading.'),
('Third-Step powerhouses','Keep among as the local relation.'),
('a Third-Step powerhouse','Retain the need/condition of incense to become one.'),
('Third-Step cultivators','Keep distinct “three cultivators of the Third Step” in the same utterance; do not duplicate Third-Step.'),
('Third-Step cultivators','Keep enslavement in the surrounding clause.'),
('a Third-Step powerhouse','Keep clan capacity as a possibility, not a guarantee.'),
('a Third-Step powerhouse','Keep as the speaker’s viewpoint.'),
('a Third-Step powerhouse','Keep the local become predicate.'),
('Third-Step powerhouses','Do not infer that all can form an Origin magic treasure.'),
('a Third-Step powerhouse','Preserve kill/while-not-yet contrast.'),
('the Void Realm associated with Third-Step powerhouses','Poetic/local phrasing; do not register a new realm or alter the item head.'),
('a Third-Step powerhouse','Preserve not-yet-attained contrast.'),
('a Third-Step powerhouse','Preserve the impossible-plan framing.'),
('a Third-Step powerhouse','Keep 逆修 as a separate local modifier; do not absorb it into the item name.'),
('the first Third-Step powerhouse','Keep source-relative ordering.'),
('a Third-Step powerhouse','Keep reported attainment through Wind origin as local, not general mechanism.')
]
audit=json.loads((C/'bounded-audit.json').read_text(encoding='utf-8-sig'))
third_audit=audit['bounded_unprefixed_third_step_discovery']
assert len(third_audit)==len(third_specs)==42
third_expansions={
('SU-001428-P0008',4):('三步大能那股威压，极为强烈','the pressure exerted by Third-Step powerhouses was overwhelming'),
('SU-001451-P0018',60):('三步大能的尊严','the dignity of a Third-Step powerhouse'),
('SU-001451-P0033',12):('三步大能之术','a technique of a Third-Step powerhouse'),
('SU-001599-P0038',63):('恒古以来的三步大能之空境','the Void Realm of Third-Step powerhouses since time immemorial'),
('SU-001641-P0017',42):('第一个三步大能','the first Third-Step powerhouse'),
}
third_overlays=[]
for i,(a,spec) in enumerate(zip(third_audit,third_specs),1):
    anchor=a['anchor']; st,en=a['span']; surf=a['surface']
    if not verify_span(anchor,st,en,surf): raise RuntimeError(f'third-step span mismatch {anchor}:{st}')
    phrase,keep=spec
    expanded,phrase=third_expansions.get((anchor,st),(surf,phrase))
    third_overlays.append({'record':'literary_use_overlay','overlay_id':f'U03-THIRD-{i:02d}','subscope':'bounded_unprefixed_third_step','source_anchor':anchor,'source_span':[st,en],'source_surface':surf,'source_paragraph_sha256':paragraph_hash(anchor),'expanded_source_unit':expanded,'english_unit':phrase,'target_item_ids':['NOM-002974'],'p_decision':'map shortened 三步大能/三步修士 to the Third Step of Cultivation term family; preserve powerhouse/cultivator syntax','preserve':keep,'reader_task_id':TASK,'reader_note':'Full paragraph read by this P; C independently full-read the bounded 42 discoveries. Search expression is not a global scope limit.'})
for x in third_overlays: verify_overlay_record(x)

nie_audit=audit['bounded_niekong_discovery']
pill_keys={('SU-001136-P0054',22),('SU-001137-P0056',27),('SU-001139-P0029',6),('SU-001139-P0029',18),('SU-001140-P0006',57),('SU-001147-P0004',12),('SU-001147-P0005',16)}
nie_specs={
('SU-001407-P0008',14):('the Third-Step Void-Nie Realm',['NOM-002974','NOM-001055'],'realm label; keep condition of entering','第三步涅空境'),
('SU-001407-P0008',31):('the Void-Nie Realm',['NOM-001055'],'short realm interface; do not reverse 涅空','涅空境'),
('SU-001407-P0010',5):('the Third-Step Void-Nie Realm',['NOM-002974','NOM-001055'],'realm label; preserve the local condition','三步涅空境'),
('SU-001407-P0010',41):('the Void-Nie Realm',['NOM-001055'],'short realm interface; preserve chance/possibility','涅空'),
('SU-001407-P0022',24):('the Third-Step Void-Nie Realm',['NOM-002974','NOM-001055'],'attainment is asked about, not asserted','三步涅空'),
('SU-001407-P0023',10):('a cultivator of the Third-Step Void-Nie Realm',['NOM-002974','NOM-001055'],'keep stated inability to reach completion and its limit','三步涅空修士')}
nie_overlays=[]
for i,a in enumerate(nie_audit,1):
    anchor=a['anchor']; st,en=a['span']; surf=a['surface']
    if not verify_span(anchor,st,en,surf): raise RuntimeError(f'NieKong span mismatch {anchor}:{st}')
    if (anchor,st) in pill_keys:
        rec={'record':'literary_use_overlay','overlay_id':f'U03-NIE-{i:02d}','subscope':'涅空-nonrealm-pill-exclusion','source_anchor':anchor,'source_span':[st,en],'source_surface':surf,'source_paragraph_sha256':paragraph_hash(anchor),'expanded_source_unit':'涅空丹','english_unit':None,'target_item_ids':['NOM-000963'],'p_decision':'exclude from NOM-001055 Void-Nie Realm; this is the separately registered pill NOM-000963','preserve':'Keep rumor, recipe, pill identity, source and certainty. This 94-item realms P does not choose NOM-000963 English or create a synonym; projection must follow that item’s own reviewed English decision.','reader_task_id':TASK}
    else:
        phrase,targets,note,expanded=nie_specs[(anchor,st)]
        rec={'record':'literary_use_overlay','overlay_id':f'U03-NIE-{i:02d}','subscope':'涅空-third-step-realm-interface','source_anchor':anchor,'source_span':[st,en],'source_surface':surf,'source_paragraph_sha256':paragraph_hash(anchor),'expanded_source_unit':expanded,'english_unit':phrase,'target_item_ids':targets,'p_decision':'keep the Chinese as written; link only existing NOM-001055 and NOM-002974 where both are expressed','preserve':note,'reader_task_id':TASK}
    nie_overlays.append(rec)
assert len(nie_overlays)==13 and sum(x['subscope'].endswith('exclusion') for x in nie_overlays)==7
for x in nie_overlays: verify_overlay_record(x)

secondary=[x for x in use_by_id['NOM-001055'] if '次空涅' in x.get('context','')]
assert len(secondary)==77
def grade_overlay(x,i):
    a=x['source_anchor']; st=x['span_start']; en=x['span_end']; c=x.get('context',''); loc=x.get('location','paragraph')
    localmod=c[max(0,st-24):min(len(c),en+32)]
    truth='local claim; do not promote an aura, rumor, estimate or label into an objective grade without that passage’s evidence'
    if loc=='source-unit-heading':
        unit='次空涅'; phrase='Secondary Void-Nie'; code='heading-shorthand'; truth='chapter heading only; do not add Realm or artifact noun'
    elif a=='SU-001036-P0002' and st==9:
        unit='一些次空涅法宝'; phrase='some magic treasures classed as secondary Void-Nie grade'; code='broad-label-with-explicit-caveat'; truth='narrator immediately says some are not genuinely of this grade'
    elif a=='SU-001036-P0002' and st==22:
        unit='并非真正的次空涅'; phrase='not genuinely of secondary Void-Nie grade'; code='explicit-negative'; truth='explicitly not a true grade'
    elif a=='SU-001036-P0002' and st==53:
        unit='被人称呼为次空涅'; phrase='called secondary Void-Nie'; code='vanity-label'; truth='narrator explicitly calls it a vain designation'
    elif a=='SU-001175-P0051' and st==46:
        unit='同样散出了次空涅法宝的气息'; phrase='also gave off an aura characteristic of a secondary Void-Nie-grade magic treasure'; code='aura-first-then-clarified'; truth='later in this paragraph this jade pendant is identified as genuinely secondary Void-Nie grade'
    elif a=='SU-001175-P0051' and st==75:
        unit='之前那两样法宝并非是次空涅，而是略具备了一些气息'; phrase='the two earlier treasures were not secondary Void-Nie-grade; they had only some of its aura'; code='explicit-negative-aura-only'; truth='explicitly false grade, aura only'
    elif a=='SU-001175-P0051' and st==138:
        unit='一件真真正正的次空涅法宝'; phrase='a genuinely secondary Void-Nie-grade magic treasure'; code='explicit-positive'; truth='explicitly genuine; refers to the jade pendant just produced'
    else:
        term_start=st-1 if st>0 and c[st-1]=='次' else st
        after=c[en:min(len(c),en+32)]
        def clipped(start,end):
            return c[start:end].strip(' ，。！？；：、“”‘’')
        unit=clipped(term_start,en); code='artifact-grade-modifier'
        if '法宝全部潜力' in after:
            end=en+after.index('法宝全部潜力')+len('法宝全部潜力'); unit=clipped(term_start,end); phrase='the full potential of this secondary Void-Nie-grade magic treasure'; code='artifact-potential'
        elif '法宝之威' in after or '法宝的威力' in after:
            match=re.search(r'法宝(?:之威|的威力)',after); end=en+match.end(); unit=clipped(term_start,end); phrase='the power of a secondary Void-Nie-grade magic treasure'; code='artifact-power'
        elif '剑的一击' in after:
            end=en+after.index('剑的一击')+len('剑的一击'); unit=clipped(term_start,end); phrase='a strike of the secondary Void-Nie-grade sword'; code='sword-strike'
        elif '箭一样的气息' in after or '箭相同的气息' in after:
            token='箭一样的气息' if '箭一样的气息' in after else '箭相同的气息'; end=en+after.index(token)+len(token); unit=clipped(term_start,end); phrase='an aura like that of a secondary Void-Nie-grade arrow'; code='aura-comparison'
        elif re.search(r'法宝.{0,8}相似.{0,5}气息',after):
            match=re.search(r'法宝.{0,8}相似.{0,5}气息',after); start=term_start-1 if term_start>0 and c[term_start-1]=='与' else term_start; end=en+match.end(); unit=clipped(start,end); phrase='an aura very similar to that of a secondary Void-Nie-grade magic treasure'; code='aura-comparison'
        elif re.match(r'法宝(?:的)?气息',after):
            match=re.match(r'法宝(?:的)?气息',after); end=en+match.end(); unit=clipped(term_start,end); phrase='the aura of a secondary Void-Nie-grade magic treasure'; code='aura-of-attested-object'
        elif '次八品' in c[max(0,st-8):st] and '次八品空涅法宝' in c[max(0,st-8):min(len(c),en+16)]:
            start=c.rfind('次八品',max(0,st-8),st); end=c.index('法宝',en)+len('法宝'); unit=clipped(start,end); phrase='a magic treasure of secondary eighth-rank Void-Nie grade'; code='ranked-artifact-grade'
        elif '九品' in c[max(0,st-8):st] and '箭' in after[:8]:
            start=c.rfind('九品',max(0,st-8),st); end=en+after.index('箭')+len('箭'); unit=clipped(start,end); phrase='a ninth-rank arrow of secondary Void-Nie grade'; code='ranked-arrow'
        elif '二品' in c[max(0,st-8):st] and '之宝' in after[:10]:
            start=c.rfind('二品',max(0,st-8),st); end=en+after.index('之宝')+len('之宝'); unit=clipped(start,end); phrase='a second-rank treasure of secondary Void-Nie grade'; code='ranked-treasure'
        elif '极之宝' in after[:10]:
            end=en+after.index('极之宝')+len('极之宝'); unit=clipped(term_start,end); phrase='an ultimate treasure of secondary Void-Nie grade'; code='ultimate-treasure'
        elif '十九剑' in after[:10]:
            end=en+after.index('十九剑')+len('十九剑'); unit=clipped(term_start,end); phrase='the nineteen secondary Void-Nie-grade swords'; code='counted-sword-group'
        elif '之宝晶剑' in after[:12]:
            end=en+after.index('之宝晶剑')+len('之宝晶剑'); unit=clipped(term_start,end); phrase='a secondary Void-Nie-grade crystal sword'; code='artifact-grade-modifier'
        elif '上品' in c[max(0,st-12):st]:
            lower=c.rfind('最少也是',max(0,st-12),st); start=lower if lower>=0 else c.rfind('上品',max(0,st-12),st); unit=clipped(start,en); phrase='at least an upper-grade secondary Void-Nie-grade item'; code='upper-grade-estimate'
        elif '圆满' in c[max(0,st-12):st]:
            start=c.rfind('圆满',max(0,st-16),st); estimate=c.rfind('甚至很有可能是',max(0,st-24),start); start=estimate if estimate>=0 else start; unit=clipped(start,en); phrase='could very well be a perfected secondary Void-Nie-grade item'; code='speaker-estimate'
        else:
            heads=[]
            for token,kind,rank in [('铁剑','iron-sword',0),('法宝','magic-treasure',1),('箭','arrow',2),('剑','sword',3),('之宝','treasure',4),('气息','aura',5)]:
                pos=after.find(token)
                if pos>=0: heads.append((pos,rank,token,kind))
            if heads:
                pos,rank,token,kind=min(heads)
                end=en+pos+len(token); unit=clipped(term_start,end)
                if kind=='iron-sword': phrase='secondary Void-Nie-grade iron sword'
                elif kind=='magic-treasure': phrase='secondary Void-Nie-grade magic treasure'
                elif kind=='arrow': phrase='secondary Void-Nie-grade arrow'
                elif kind=='sword': phrase='secondary Void-Nie-grade sword'
                elif kind=='treasure': phrase='secondary Void-Nie-grade treasure'
                else: phrase='an aura associated with secondary Void-Nie grade'; code='aura-not-item-identity'
            else: phrase='secondary Void-Nie grade'
        if code=='upper-grade-estimate': truth+='; preserve speaker’s lower-bound estimate'
        elif code=='speaker-estimate': truth+='; preserve speaker’s likelihood estimate'
        if code not in ('upper-grade-estimate','speaker-estimate'):
            if '八成' in localmod: truth+='; preserve speaker’s explicit 80% estimate'
            if '传闻' in localmod: truth+='; preserve as hearsay'
            if '可能' in localmod or '很有可能' in localmod: truth+='; preserve possibility rather than fact'
            if '残破' in localmod or '碎裂' in localmod: truth+='; retain damaged/broken state'
    return {'record':'literary_use_overlay','overlay_id':f'U04-GRADE-{i:02d}','subscope':'次空涅-grade','source_anchor':a,'location':loc,'source_span':[st,en],'source_surface':x['surface'],'source_paragraph_sha256':paragraph_hash(a),'source_input_lock':'build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl','expanded_source_unit':unit,'english_unit':phrase,'target_item_ids':['NOM-001055'],'construction_code':code,'p_decision':'place grade before/after the attested artifact head or use aura/label syntax; never map these spans to Realm','truth_status':truth,'source_context_excerpt':excerpt(c,st,en,22,34),'reader_task_id':TASK}
grade_overlays=[grade_overlay(x,i) for i,x in enumerate(secondary,1)]
assert sum(x['location']=='paragraph' for x in grade_overlays)==75 and sum(x['location']=='source-unit-heading' for x in grade_overlays)==2
for x in grade_overlays: verify_overlay_record(x)

profound=use_by_id['NOM-001981']
assert len(profound)==145
cn_count={'一':'one','二':'two','三':'three','四':'four','五':'five','六':'six','七':'seven','八':'eight','九':'nine','十':'ten'}
def profound_map(x,i):
    a=x['source_anchor']; st=x['span_start']; en=x['span_end']; c=x.get('context',''); near=c[max(0,st-15):min(len(c),en+19)]
    if a=='SU-001354-P0033':
        return {'record':'literary_use_overlay','overlay_id':f'R06-ORD-{i:03d}','subscope':'玄劫-profounds','source_anchor':a,'source_span':[st,en],'source_surface':'玄劫','source_paragraph_sha256':paragraph_hash(a),'expanded_source_unit':'涅灵玄劫','english_unit':None,'target_item_ids':[],'p_decision':'false longer-compound hit; exclude substring from NOM-001981','preserve':'Do not sever or translate this substring as Profound Ordeal; leave the full Chinese compound for its own phrase/item route. This P does not invent a new item or English rendering.','reader_task_id':TASK}
    after=c[en:en+24]; before=c[max(0,st-24):st]
    status=None
    if after.startswith('修士') or after.startswith('之修士'): status='Profound-Ordeal cultivator'
    elif after.startswith('修为'): status='Profound-Ordeal cultivation'
    elif after.startswith('之力'): status='Profound-Ordeal power'
    elif after.startswith('威压'): status='Profound-Ordeal pressure'
    elif after.startswith('境'): status='Profound-Ordeal stage'
    count_pat=re.search(r'([一二三四五六七八九十两几数七八八九三四一二十二三]+)次$',before)
    ord_before=re.search(r'第([一二三四五六七八九十]+)次$',before)
    ord_after=re.match(r'第([一二三四五六七八九十]+)(?:次|劫)',after)
    range_after=re.match(r'(二三|三四|八九|七八|一二|十二三)次',after)
    code='singular-event-or-class'; expanded='玄劫'; english='the Profound Ordeal'
    if before.endswith('不知几次的'):
        expanded='不知几次的玄劫'; english='an unknown number of Profound Ordeals'; code='unknown-count'
    elif after.startswith('五次以下的元神'):
        expanded='玄劫五次以下的元神'; english='primordial spirits of cultivators who had undergone no more than five Profound Ordeals'; code='upper-bounded-count'
    elif after.startswith('五次以上的修士元神'):
        expanded='玄劫五次以上的修士元神'; english='primordial spirits of cultivators who had undergone at least five Profound Ordeals'; code='lower-bounded-count'
    elif ord_before or ord_after:
        n=(ord_before or ord_after).group(1); v=parse_cn_num(n)
        english=('the '+ordinals.get(v,'')+' Profound Ordeal') if v else 'the numbered Profound Ordeal'
        code='ordinal'
        expanded=('第'+n+'次玄劫') if ord_before else ('玄劫第'+n+('次' if '次' in after[:len('第'+n+'次')] else '劫'))
    elif range_after or re.search(r'(二三|三四|八九|七八|一二|十二三)次玄劫',c):
        m=range_after or re.search(r'(二三|三四|八九|七八|一二|十二三)次玄劫',c)
        t=m.group(1); lo,hi=range_map[t]
        if a=='SU-001833-P0017':
            expanded='处于玄劫七八次之中的修士'; english='cultivators in the midst of either their seventh or eighth Profound Ordeal'
        elif a=='SU-001848-P0022':
            expanded='处于玄劫七八次的样子'; english='around the seventh or eighth Profound Ordeal'
        elif a=='SU-001870-P0043':
            expanded='王林身上的气息，急速跌落，成为了玄劫三四次的样子'; english='Wang Lin’s aura plunged to roughly the third or fourth Profound-Ordeal level'
        elif a=='SU-001897-P0048':
            expanded='他认为在玄劫八九次中的修士'; english='cultivators he had thought to be at their eighth or ninth Profound Ordeal'
        else:
            english=f'roughly the {ordinals[lo]} or {ordinals[hi]} Profound Ordeal'
            expanded=('玄劫'+m.group(0)) if range_after else m.group(0)
        code='approximate-ordinal-range'
    elif status:
        english=status; code='status-or-attribute'; expanded='玄劫'+after[:2]
    elif count_pat:
        n=count_pat.group(1)
        if n in ('几','数'):
            english='a few Profound Ordeals' if n=='几' else 'several Profound Ordeals'; code='unspecified-count'; expanded=n+'次玄劫'
        elif n in range_map:
            lo,hi=range_map[n]; english=f'roughly {ordinals[lo]} or {ordinals[hi]} Profound Ordeals'; code='approximate-count'; expanded=n+'次玄劫'
        else:
            number=parse_cn_num(n)
            if number==1: english='one Profound Ordeal'; code='counted-singular'
            elif number==9 and any(q in near for q in ('九次全部','全部渡过九次','渡过了九次玄劫','九次玄劫后')):
                english='the Nine Profound Ordeals'; code='complete-nine-set'
            else:
                english=f'{cn_count.get(n,str(number))} Profound Ordeals'; code='counted-plural'
            expanded=n+'次玄劫'
    elif status:
        english=status; code='status-or-attribute'
    elif any(q in near for q in ('几次','数次','七八次','八九次','三四次','二三次','五次以下')):
        english='a few Profound Ordeals' if '几次' in near else 'several Profound Ordeals'
        code='approximate-or-unspecified-count'
    else:
        # Singular head or explicit status phrase where Chinese suffix is outside the narrow window.
        if status: english=status; code='status-or-attribute'
    preserve=[]
    local_clause=c[max(0,st-42):min(len(c),en+62)]
    if code=='unknown-count': preserve.append('unknown count')
    if code=='upper-bounded-count': preserve.append('upper bound of five')
    if code=='lower-bounded-count': preserve.append('lower bound of five')
    if a=='SU-001894-P0014' and st==34:
        preserve.extend(['reported calculation explicitly said not exact','10% chance of death at the first ordeal'])
    elif a=='SU-001894-P0014' and st==55:
        preserve.extend(['reported calculation explicitly said not exact','90% possibility of death at the ninth ordeal'])
    else:
        for marker,label in [('可能','possibility'),('若','condition'),('如果','condition'),('或许','uncertainty'),('不敢','reluctance'),('传闻','hearsay'),('据说','reported claim'),('听说','reported claim'),('并非准确','explicit estimate disclaimer'),('一成','10% estimate'),('九层','90% estimate'),('只是','limitation'),('没有','negation/not-yet'),('未','not-yet'),('一旦','condition')]:
            if marker in local_clause and label not in preserve: preserve.append(label)
    if not preserve: preserve=['local source, speaker and scope']
    return {'record':'literary_use_overlay','overlay_id':f'R06-ORD-{i:03d}','subscope':'玄劫-profounds','source_anchor':a,'location':x.get('location','paragraph'),'source_span':[st,en],'source_surface':'玄劫','source_paragraph_sha256':paragraph_hash(a),'source_input_lock':'build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl','expanded_source_unit':expanded,'english_unit':english,'construction_code':code,'target_item_ids':['NOM-001981'],'p_decision':'use Profound Ordeal as the singular base and realize count/ordinal/status here; do not infer completion of all nine','preserve':preserve,'source_context_excerpt':excerpt(c,st,en,26,38),'reader_task_id':TASK}
profound_overlays=[profound_map(x,i) for i,x in enumerate(profound,1)]
assert len(profound_overlays)==145 and sum(not x['target_item_ids'] for x in profound_overlays)==1
for x in profound_overlays: verify_overlay_record(x)

heaven=use_by_id['NOM-001016']
assert len(heaven)==69
def heaven_map(x,i):
    a=x['source_anchor']; st=x['span_start']; en=x['span_end']; c=x.get('context',''); s=x['surface']
    if a=='SU-001916-P0034':
        phrase='newly joined the ranks of the Celestial Venerables'; target=[]; code='cross-boundary-false-positive'; expanded='初踏天尊之列'
        note='Do not route 初踏天尊 or 踏天尊 to NOM-001016; translate the actual verb and ranked title without adding Heaven-Treading.'
    elif s=='踏天之道':
        phrase='Heaven-Treading Way'; target=['NOM-001016']; code='registered-way-form'; expanded=s; note='Only explicit FORM-000412; retain path sense.'
    elif '踏天之桥' in c[max(0,st-12):min(len(c),en+14)] or re.search(r'踏天第[一二三四五六七八九]桥',c[max(0,st-8):min(len(c),en+10)]):
        q=c[max(0,st-12):min(len(c),en+14)]
        m=re.search(r'踏天第([一二三四五六七八九])桥',q)
        prefix=re.search(r'第([一二三四五六七八九])座踏天之桥',q)
        if m or prefix:
            n=parse_cn_num((m or prefix).group(1)); phrase=f'the {ordinals[n]} Heaven-Treading Bridge'; expanded=(m.group(0) if m else prefix.group(0))
        else: phrase='Heaven-Treading Bridge'; expanded='踏天之桥'
        target=['NOM-001016']; code='bridge-object'; note='Bridge is the local trial/path object; nine bridges form one route, not nine cultivation levels. Do not add Way.'
    elif '踏天之目' in c[max(0,st-8):min(len(c),en+12)]:
        phrase='Heaven-Treading Eye'; target=['NOM-001016']; code='eye'; expanded='踏天之目'; note='Eye is the explicit local head; do not add Way.'
    elif '第四步踏天' in c[max(0,st-10):min(len(c),en+8)]:
        phrase='the Fourth Step of Heaven-Treading'; target=['NOM-001016']; code='named-bare-step'; expanded='第四步踏天'; note='Ordinal step attached to the bare root; preserve source doubt, report or question, without adding Way or bridge.'
    elif '踏天一步' in c[max(0,st-8):min(len(c),en+10)] or (a.endswith('#heading') and '踏天一步' in c):
        phrase='Heaven-Treading Step'; target=['NOM-001016']; code='named-step-technique'; expanded='踏天一步'; note='Named move/technique, not an appended Way form or a separate realm.'
    elif '踏天境' in c[max(0,st-5):min(len(c),en+8)]:
        phrase='Heaven-Treading Realm'; target=['NOM-001016']; code='realm-syntax'; expanded='踏天境'; note='Use Realm only where 境 appears; retain the local question/claim/attainment limit.'
    elif any(v in c[max(0,st-12):min(len(c),en+12)] for v in ('为了踏天','低头踏天','一起踏天','已然踏天','踏天而来','是否就是在踏天')):
        phrase='tread Heaven'; target=['NOM-001016']; code='poetic-verb'; expanded='踏天'; note='Keep the phrase as poetic verb with local tense, question, agency and metaphor; do not turn it into Way.'
    else:
        phrase='Heaven-Treading'; target=['NOM-001016']; code='bare-root'; expanded='踏天'; note='Bare name/root; syntax supplies its local noun/modifier role. No automatic Way.'
    return {'record':'literary_use_overlay','overlay_id':f'U05-HEAVEN-{i:02d}','subscope':'踏天-use','source_anchor':a,'location':x.get('location','paragraph'),'source_span':[st,en],'source_surface':s,'source_paragraph_sha256':paragraph_hash(a),'source_input_lock':'build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl','expanded_source_unit':expanded,'english_unit':phrase,'target_item_ids':target,'construction_code':code,'p_decision':note,'source_context_excerpt':excerpt(c,st,en,24,42),'reader_task_id':TASK}
heaven_overlays=[heaven_map(x,i) for i,x in enumerate(heaven,1)]
assert len(heaven_overlays)==69 and sum(x['construction_code']=='cross-boundary-false-positive' for x in heaven_overlays)==1
for x in heaven_overlays: verify_overlay_record(x)

local_overlays=[]
for req in cjson['local_source_requests']:
    anchor=req['anchor']; p=paragraphs[anchor]; text=p['zh_critical']
    if req['id']=='M1-01':
        needle='化身中期'; st=text.index(needle); en=st+len(needle); assert not p['patch_ids']
        local_overlays.append({'record':'conditional_source_binding','overlay_id':'M1-01','source_anchor':anchor,'source_span':[st,en],'source_surface':needle,'source_paragraph_sha256':p['critical_sha256'],'request':'身→神 only here; supported by P/C/A, not installed','current_source_bound_english':'the middle stage of bodily transformation','if_M1_patch_installed_english':'Middle Spirit Transformation Stage','conditional_target_item_id':'NOM-000193','until_patch':'Keep local wording source-bound, not a current NOM-000193 name; preserve the successful 化神 / drop-to-元婴 contrast.','reader_task_id':TASK})
    elif req['id']=='M1-02':
        needle='化身后期'; st=text.index(needle); en=st+len(needle); assert not p['patch_ids']
        local_overlays.append({'record':'conditional_source_binding','overlay_id':'M1-02','source_anchor':anchor,'source_span':[st,en],'source_surface':needle,'source_paragraph_sha256':p['critical_sha256'],'request':'身→神 only here; supported by P/C/A, not installed','current_source_bound_english':'a late stage of bodily transformation, as perceived by the observer','if_M1_patch_installed_english':'Late Spirit Transformation Stage','conditional_target_item_id':'NOM-000177','until_patch':'Keep Six Desires Demon Lord as observer and not-yet-Infant-Transformation limit; do not claim source says 化神.','reader_task_id':TASK})
    elif req['id']=='M1-03':
        needle='婴便期'; st=text.index(needle); en=st+len(needle); assert not p['patch_ids']
        local_overlays.append({'record':'conditional_source_binding','overlay_id':'M1-03','source_anchor':anchor,'source_span':[st,en],'source_surface':needle,'source_paragraph_sha256':p['critical_sha256'],'request':'便→变 only here; supported by P/C/A, not installed','current_source_bound_english':'Primordial-Infant Transformation Stage, a P candidate grounded by same-paragraph 婴变','if_M1_patch_installed_english':'Primordial-Infant Transformation Stage','conditional_target_item_id':'NOM-000096','until_patch':'Do not say the source was amended or this variant normalized.','reader_task_id':TASK})
    elif req['id']=='M1-04':
        needle='突破结期'; st=text.index(needle); en=st+len(needle); assert not p['patch_ids']
        local_overlays.append({'record':'bounded_local_uncertainty','overlay_id':'M1-04','source_anchor':anchor,'source_span':[st,en],'source_surface':needle,'source_paragraph_sha256':p['critical_sha256'],'english_unit':'seek a breakthrough at the source’s unresolved jie stage','target_item_ids':[],'decision':'Keep jie opaque; do not insert 丹, choose a breakthrough direction, or invent an item. This local phrase is outside the 94-item denominator.','reader_task_id':TASK})
    elif req['id']=='LOCAL-SHORT-01':
        needle='鼎期老怪'; st=text.index(needle); en=st+len(needle)
        local_overlays.append({'record':'literary_use_overlay','overlay_id':'LOCAL-SHORT-01','source_anchor':anchor,'source_span':[st,en],'source_surface':needle,'source_paragraph_sha256':p['critical_sha256'],'expanded_source_unit':needle,'english_unit':'old monsters at the Tripod-Questioning stage','target_item_ids':['NOM-000355'],'decision':'Keep local referential short form; do not add 问 to Chinese or invent an abbreviation.','reader_task_id':TASK})
a=paragraphs['SU-002007-P0026']; start=a['zh_critical'].index('空灵俱灭')
local_overlays.append({'record':'literary_use_overlay','overlay_id':'U06-EMPTY-SPIRIT','source_anchor':'SU-002007-P0026','source_span':[start,start+4],'source_surface':'空灵俱灭','source_paragraph_sha256':a['critical_sha256'],'expanded_source_unit':'空灵俱灭的气息','english_unit':'an aura of utter extinction','target_item_ids':['NOM-001009'],'decision':'One integrated, locally uncertain image. Do not split 空/灵 into entities, assert the Void Spirit Realm is extinguished, or define a new compound. The comparison is phenomenological.','reader_task_id':TASK})

overlays=third_overlays+nie_overlays+grade_overlays+profound_overlays+heaven_overlays+local_overlays
all_routes=[route_manifest]+d1+d2+overlays
write_jsonl(JOB/'item-choices.jsonl',prior_choices)
write_jsonl(JOB/'derived-use-routing.jsonl',all_routes)

forms=[]
for row in prior_choices:
    for f in row.get('current_forms',[]): forms.append((f['form_id'],f['zh_form'],f['producer_choice']))
assert len(forms)==14
changed_ids=sorted(i for i in choices if crecs[i]['recommendation']=='rework-required')
assert len(changed_ids)==32
changed_table='\n'.join(f"| {iid} | {next(x['zh_form'] for x in prior_choices if x['item_id']==iid)} | {choices[iid]} | {reasons[iid]} |" for iid in changed_ids)
form_table='\n'.join(f'| {fid} | {zh} | {en} |' for fid,zh,en in forms)
third_table='\n'.join(f"| {i:02d} | {a['anchor']} {a['surface']} | {spec[0]} | {spec[1]} |" for i,(a,spec) in enumerate(zip(third_audit,third_specs),1))

md=f'''# M3-N2N4-0079 文学返修生产稿

- **P task_id:** {TASK}，取本 job 宿主 stdout.jsonl 首条 thread.started.thread_id；模型 Luna/max。
- **范围：**沿用同一 94 项、14 forms；本稿仅在本 job 生成。
- **链：**旧 P 01a1102f-3c20-77b2-8ef1-d626a81d3e48；独立 C 01a11058-3e2f-78f0-9133-bb4b26b7880e；根 A 01a0b8cd-4168-7bb2-a7fd-afa33b150d85。A 锁 5C27E552531DDA8797A605160365F250E365824C07BC2BA44ACB7EC0306E57A6。
- **状态：**冻结的文学提案，等待不同 task_id 的双语 C、显式 A 与 QA；不是正式 accepted package，不含 subject、尾号或 receipt。

## 1. 范围、判断和责任

完整继承旧 P 的有效 N2、N3、N4 输入，不递归读取全书历史 dossier。只处理 R01–R08、U01–U06、有界短称和三处受支持但未安装的 M1 单字绑定；无变化的 9,666 条登记分配不重读，也不把检索或代码校验冒充文学判断。此处英语名、构式、声源与例外由本 P 对受审 C、锁定 M2/TP 解释和实际语境比较后确认，不自动采用 C 的例句。

C 对旧稿给出 59 项可在明确范围内继承、32 项需返修、3 项局部未决；A 采纳 R01–R08、U01–U06 有界返修。下表和 item-choices.jsonl 更新 32 项；其余 59 项保留旧 P 的逐项决定及限制。3 项未决仍绑定 SU-000169-P0097、SU-000289-P0026、SU-002007-P0026。NOM-000177/000193 的 named-stage 绑定须等精确 M1 patch 安装；此前只有源文局部候选，不宣称中文已改。NOM-001009 主词条保留，空灵俱灭只给有界英语候选，仍待 C/A。

## 2. 三十二项返修选择

| Item | 当前中文 | 本 P 英语候选 | 依据与限度 |
|---|---|---|---|
{changed_table}

三处字形绑定与额外局部未决详见 derived-use-routing.jsonl。NOM-000193 当前 化身中期 用 the middle stage of bodily transformation；仅本 span 的身改神并经 M1 链安装后，才绑定 Middle Spirit Transformation Stage。NOM-000177 当前 化身后期 用 a late stage of bodily transformation, as perceived by the observer；安装后才绑定 Late Spirit Transformation Stage。保留六欲魔君观察和未到婴变。NOM-000096 的 婴便期 依同段婴变作为英语候选理解；patch 前不声称源文规范。所有相关 patch_id 仍为空，未生成中文定本。

## 3. 保留的十四个现行 forms

| form_id | 中文 form | 本 P 英语 |
|---|---|---|
{form_table}

不新建 form。FORM-000412 Heaven-Treading Way 只支持明确的 踏天之道；裸词根 踏天 改为 Heaven-Treading。九转业火的三 forms 与肉衰、骨衰等 forms 仍按各自局部对象和试炼结构使用。

## 4. R01–R08 文学论证

### R01：元婴、元婴期、幻婴

Primordial Infant 保留婴形实体的中心词。实际伸手、双眼、握手、卧棺、手臂、手诀支持可见/可作用的实体，不是泛灵魂；转喻为修为或修士时按句法和谓词变化，不能把实体、境阶、修士混成一个英语名词。Primordial Infant Stage 与其共根。Phantom Infant Realm 与实体项保持比拟关系，却指模拟状态，不造真实鬼魂或实体婴儿。Pregadio 样页和 SEP 宗教道教段落仅支持有限构件/意象背景，不证明 Core 必为中心词，也不证明元婴等同灵魂。

### R02：婴变

选择 Primordial-Infant Transformation，统一早/中/后期词根。SU-000406-P0011 说身体先变并去凡根，P0014 说其后元神从无形凝出实体；P0016 的婴儿—少年—成人比拟是该处说法，不是对所有段落的定义。英语按所在说话者与阶段收窄；不写成肉身永不变化的全书规律，不让婴变第一步误接修道第一步。外部孕育背景不规定小说机制。

### R03：问鼎

境名用 Tripod-Questioning Stage，以可读的专名式复合词保留问与鼎的具体意象，不让 Quest 误导为寻鼎旅程。问鼎历史叙述可支持鼎与权位的提问意象，不宣称小说直接借典。动词按对象区分：问鼎天地/天下为 vie for supremacy in the world；长尊会语境为 vie for supremacy within the assembly；问鼎之晶仍为 Tripod-Questioning crystal；鼎期老怪为 old monsters at the Tripod-Questioning stage，不补“问”。

### R04：阴意、阳意、阴阳二意

选择 Yin Insight、Yang Insight、Two Yin-and-Yang Insights。SU-000425-P0015—P0017 的体会、感悟、意境洗涤是决定证据。两意是不同经验/关口，不是行动计划、阴虚阳实或外来必经程序；还须经历阳意洗涤方可冲击窥涅的条件不得写成已经晋入。

### R05：空劫

选择 Void Ordeal；仅在当地语法需要时写 Void-Ordeal Realm。保留劫的本地灾劫义。DILA 劫页只帮助区别时间单位，不能支持删劫或 Void Apex。SU-001190-P0028 中王林在问空灵与空劫是否两个境界；不替他说话。空劫与玄劫不合并。

### R06：玄劫

单数词头为 Profound Ordeal。145 个源分配逐项给英语构式：单数 a/the Profound Ordeal；计数复数 three Profound Ordeals；序数 the fourth/eighth/ninth Profound Ordeal；估量 roughly the seventh or eighth Profound Ordeal；未知次数写 an unknown number of Profound Ordeals；五次以下/以上的元神短语分别写 primordial spirits of cultivators who had undergone no more than/at least five Profound Ordeals；只有明确指完整九次集合时才用 the Nine Profound Ordeals。玄劫修士/修为/之力/威压可写 Profound-Ordeal cultivator/cultivation/power/pressure，不暗示已过九劫。保估量、真假话、传闻、未至、可能、对照与本地声源。SU-001354-P0033 的涅灵玄劫是较长词组中的两字，单列为错误命中并排除。既不用 kalpa，也不把空劫称玄劫。

### R07：假圆满、半神、假神、神之始境

False Completion in the Lingdong Stage 去掉无字据的 Great。Half-Transformation Realm 与 False-Transformation Realm 各保留半/假限制，共享 Transformation 词根以显示与化神相邻的英语关系；不能因此合并中文对象、推断半神种族或伪灵体。Divine Beginning Realm 保留 NOM-001977 神之始的 Beginning 词根，同时因本项有境字而保留 Realm 头；不借换根暗示确定异同。卖方所述八成把握仍是其估计。

### R08：九转业火劫

保留 Nine-Turn Karmic-Fire Ordeal 与三个 forms。SU-001399-P0034 的一出三劫只按当地说法，不推广为每转三劫，也不填补未叙机制。

## 5. U01–U06 与精确用法

### U01：109 个凝气层

逐行保数且只给一个 layer target：17 个精确一层→NOM-002783；4 个精确二层→NOM-002786；23 个精确三层→NOM-002795；4 个精确十四层→NOM-000110；其余 61 个父项模板/估量→NOM-000053。该分配是逐核旧 P 的109个 CL 源行及确切表层后所得。沿用现有名称 First Layer of Qi Condensation、Second Layer of the Qi Condensation Stage、Third Layer of the Qi Condensation Stage、Fourteenth Layer of Qi Condensation。没有现行具体子项的精确数用 the [ordinal] layer of the Qi Condensation Stage。八九、二三、七八、一二、十二三等保作 around the eighth or ninth… 等估量，不吸附到准确 child。子项词组中的 Qi Condensation Stage 只是英语构词支持，不是第二个 route target。SU-000051-P0037/P0038 保留不同说话者和问句/陈述，不校字、不统一。

109 层与 134 第一步的实际 N4 阅读属早期续读 task 01a10fd7-297d-7420-9575-bc4f650e469a；旧 P prose 错记 job-05，此处仅改本稿归属。

### U02：d2 n58

SU-000663-P0018 的 d2 n58 span [65,68) “第二步”改至 NOM-002699，英语为 Second Step of Cultivation。局部构式为老祖想知道万幻天魔道若修到宏观修道第二步会是什么样；保 wanted to know 和将来/条件 after reaching，不说成已到第二步。其余 1,033 项 d2 决定和 X 例外不动。新计数 S2=201、S3=756、X=77；该计数只描述路由，不代替文学判读。

### U03：42 个“三步大能/修士”短称

下表 42 个完整段落跨度由本 P 逐处复读，并各自给 Third-Step powerhouse 或 Third-Step cultivator 英语片段与保护条件。42 只是 C 的定向发现，不是全书范围上限；其它可信已读范围按既有归属保留。powerhouse/cultivator 按中文身份词区分；声源、短缺、否定和条件由原句谓词表达。

| # | 精确锚与中文短称 | 英语片段 | 回代条件 |
|---:|---|---|---|
{third_table}

五处三步称名扩成可核对的实际 phrase unit：三步大能那股威压、尊严、之术、恒古以来的三步大能之空境，以及第一个三步大能；英语覆盖相应较长中文短语一次，周围句不重复译词。

### U03：13 个“涅空”候选

13 个精确跨度拆成 7 个丹名与 6 个境界/身份接口。SU-001136-P0054、001137-P0056、001139-P0029 两处、001140-P0006、001147-P0004/P0005 属 NOM-000963 涅空丹；从 NOM-001055 删除这 7 个假命中，保留传闻、丹方和披露限度。本 94 境界 P 不给丹另造英语名；机械交接必须跟 NOM-000963 自己的审定英语，不能猜译。六个接口各绑定较长中文短语而非整段：SU-001407-P0008「第三步涅空境／涅空境」、P0010「三步涅空境／涅空」、P0022「三步涅空」、P0023「三步涅空修士」分别按当地条件、可能、提问及未圆满限制译为 Third-Step Void-Nie Realm、Void-Nie Realm、或该境修士。只接现有 NOM-001055/NOM-002974。中文仍是涅空，不倒字。

### U04：77 次“次空涅”品阶/标题

77 个逐处 overlay=75 个正文跨度+SU-000917、SU-001031 两个标题。正文用 secondary Void-Nie grade 作品阶，按最邻近、实际出现的 artifact head 构成英语：a secondary Void-Nie-grade arrow / magic treasure / sword；气息、潜力、威力和排名构式分别成句。次八品法宝写 a magic treasure of secondary eighth-rank Void-Nie grade；次空涅之宝晶剑写 a secondary Void-Nie-grade crystal sword。每行 expanded_source_unit 精确标出与 english_unit 对应的较长中文单位；不把窗口摘录当可替换全文，也不重复输出箭、法宝或气息。

真假逐项保留：SU-001036-P0002 三处分别将法宝列为“归作次空涅品阶”的对象、否定其真品资格、说明只是被称作次空涅的虚荣标签；英语用 classed as / not genuinely / called，并让后两处否定清楚落在当地对象。SU-001175-P0051 先说玉佩也发出次空涅法宝气息；同段之前两件只有气息、并非品阶，当前玉佩才是真品。分别对应 aura、not grade/aura only、genuine grade。其它段保话者、传闻、损坏、可能性和估量。两个章节标题仅写 Secondary Void-Nie，不凭标题增加 Realm/treasure。

### U05：69 个“踏天”候选

68 个真实用例分流，1 个跨词界假命中排除。裸根 Heaven-Treading；只有 FORM-000412 踏天之道为 Heaven-Treading Way。踏天之桥/序数桥为 Heaven-Treading Bridge/the second Heaven-Treading Bridge；踏天之目为 Heaven-Treading Eye；本批命名招式“踏天一步”为 Heaven-Treading Step；“第四步踏天”为 the Fourth Step of Heaven-Treading，不推作 Way 或桥。只有源文有境字时用 Heaven-Treading Realm；诗性动词写 tread Heaven/the heavens。九桥是一条具体路程/试炼，不是九个境界。SU-001916-P0034 初踏天尊之列是“初次进入天尊行列”，用 newly joined the ranks of the Celestial Venerables 并从 NOM-001016 排除。

### U06：空灵俱灭

SU-002007-P0026 的空灵俱灭的气息用 an aura of utter extinction。保一体的现象性表达，不拆成空与灵两个对象，不声称 Void Spirit Realm 本体被毁。玄罗觉得气息相同是当地比拟，不导入解释者后见知识。此精确英语仍是候审 proposal。

## 6. 额外本地短语和 M1 绑定

- SU-000277-P0041 鼎期老怪→old monsters at the Tripod-Questioning stage。保同段短称，不补问。
- SU-000383-P0077 突破结期→seek a breakthrough at the source’s unresolved jie stage。保 jie 词界不确定，不补丹、不判定突破方向、不造境名；不计入 94 项。
- 三个单字 M1 请求锚于现行 D758 critical text 且未安装：289P26 身→神、169P97 身→神、298P25 便→变，各只限所列 span。中文视图、patch 和 M1 历史均未改。
- 三处 patch_id 仍为空；英语源绑定只按 conditional_source_binding 两分支，不能冒称现行中文已修。

## 7. N2/N3/N4 继承与来源范围

- N2 01a10fb7-ab0d-74d2-8e08-e5eb738f3c4b：继承 94 项专业英语对应研究及其构件类比/不适用边界。
- N3 01a10fdf-e94e-7403-927e-84db37866721：继承 94 项与 14 forms 比较；依旧是文学候选，不是已接受小说英名。
- 初始 N4 01a10fb7-ab0e-7241-b71d-dde806edcb6b；早期续读 01a10fd7-297d-7420-9575-bc4f650e469a；后期序数续读 01a10fd7-297e-7080-b0b8-6174a60175a4。本文修正109/134阅读归属但不改回上游研究文件。

C 实际来源和失败限度沿锁定 external-source-review.md：
- Pregadio, A Dictionary of Taoist Internal Alchemy 样页只实读135页；PDF零基58/59→书页167/168，63/64→181/182，97/99/104→索引书页404/406/411。样本内未检出五个完整阶名只是有限阴性；胚胎只作背景。
- SEP Religious Daoism 实读 §§7、9.1、10.3；SEP Metaphysics in Chinese Philosophy 读 qi 相关正文；IEP Yinyang 读 §§1–3。
- 佛光山 A Glossary of Buddhist Terms, 2nd ed. (2015) 书页56–58实读；本轮未成功打开原词条页。DILA 只读涅槃及劫词典结果页，支持整词/时间义边界，不给单字涅固定释义。
- Legge《左传》宣公三年正文实读，支持鼎轻重问答和政治意象，不证明小说直接借典。Brill pp.120–121 与 Durrant pp.601–603 未实读；不称全文证据或单一译者归属。Van Goethem 只实读作品记录和摘要，不支持本书完整朱雀机制。

可追索来源（书目层级、具体核读与限制以独立 C 的原文记录为准；访问日均为 2026-10-06）：
- C-S01 / SRC-M3-PREGADIO-DICT：[Pregadio, A Dictionary of Taoist Internal Alchemy（作者样页 PDF）](https://www.fabriziopregadio.com/files/PREGADIO_Dictionary_of_Taoist_Internal_Alchemy_SAMPLE.pdf)。只读135页样本；PDF零基页58–59、63–64对应书页167–168、181–182，零基页97、99、104对应索引书页404、406、411。样本有限阴性不等于全专业文献穷尽。
- C-S02 / SRC-M3-SEP-RELDAO：[Stanford Encyclopedia of Philosophy, “Religious Daoism”](https://plato.stanford.edu/archives/fall2023/entries/daoism-religion/)，§§7、9.1、10.3；C-S03 / SRC-M3-SEP-METAPHYSICS：[“Metaphysics in Chinese Philosophy”](https://plato.stanford.edu/archives/fall2023/entries/chinese-metaphysics/)，仅 qi 相关正文；C-S04 / SRC-M3-IEP-YINYANG：[Robin R. Wang, “Yinyang”](https://iep.utm.edu/yinyang/)，§§1–3。
- C-S05 / SRC-M3-FGS-FIVE-DECAYS：[佛光山《A Glossary of Buddhist Terms》第二版 (2015) 原始 PDF](https://www.fgsitc.org/wp-content/uploads/2024/04/FaXiang-2015.pdf)，书页56–58（PDF零基页73–75）；[原在线词条 0004320](https://www.fgsihb.org/dictionary/search-result/0004320/?__locale=en) 本轮未能直接打开，搜索摘要不作正面依据。
- C-S06 / N2E-DILA-NIRVANA：[DILA 涅槃词典结果页](https://glossaries.dila.edu.tw/search?commit=Search&locale=en&term=%E6%B6%85%E6%A7%83&utf8=%E2%9C%93)；C-S07 / N2E-DILA-KALPA：[DILA 劫词典结果页](https://glossaries.dila.edu.tw/search?commit=Search&locale=en&term=%E5%8A%AB&utf8=%E2%9C%93)。只支持所读完整词条/时间义边界，不把单字涅固定释义化。
- C-S08 / N2E-ZUO-LEGGE：[Legge《左传》宣公三年正文](https://www2.iath.virginia.edu/saxon/servlet/SaxonServlet?chunk.id=d2.13&doc.lang=english&source=xwomen%2Ftexts%2Fchunqiu.xml&style=xwomen%2Fxsl%2Fdynaxml.xsl&toc.id=d2.13)，直接实读；C-S09：[Brill章节 PDF](https://brill.com/display/book/9789004523562/BP000013.pdf) 与 [Zuo Tradition 出版记录](https://uwapress.uw.edu/book/9780295999159/zuo-tradition-zuozhuan/) 沿继承 P 的书目链，独立 C 未能实读所引页，Durrant pp.601–603 亦未实读。
- C-S10 / N2E-ZHUQUE-VANGOETHEM：[Ellen Van Goethem, “The Four Directional Animals in East Asia: A Comparative Analysis” 作者作品记录与摘要](https://kyushu-u.elsevierpure.com/en/publications/the-four-directional-animals-in-east-asia-a-comparative-analysis/)，只读记录/摘要，不称全章实读。

没有为旧缺页增加无助选择的研究。Primordial Infant、Tripod-Questioning、Yin/Yang Insight 与各劫用法是根据小说语境所作英语文学选择，外源不替代本地证据或推出整套境阶。

## 8. 0078 所见风险的本包有界核对

- 汉字姓残留：94 项英语选择、现行 forms 与 overlay 的 English unit 均用英语；中文只作锁定证据，不投影进候选。
- 所有格：不把每个“的”自动写成 apostrophe-s；可用 of 短语或由谓词选择，如 dignity of a Third-Step powerhouse。机械辅助不能自行生成所有格。
- 漏短称：42 个三步省称、13 个涅空命中、鼎期老怪均列确切路由。这是受影响类别处理，不是全库负向证明。
- 声源/语体/披露：逐行保留否定、可能、传闻、对照、问句、虚荣标签、估量、借力、未达、报告者和当地披露。不能把研究者后见知识放进角色话语。

## 9. 阅读边界、锁与交接

所有变更的英语及上述例外由本 P 在本任务中核锚、span、当地上下文并作出英语选择；42 个定向短称段落逐段全文读。旧 N4 对无变化 9,666 分配的真实归属保持原样。derived-use-routing.jsonl 保留243 d1+1,034 d2路线，更新109层英语和单条 d2 n58，并逐处附上返修相关跨度。span 为锁定输入的0-based半开索引；expanded_source_unit 与 english_unit 说明源文较长 phrase 如何只输出一次英语，不能机械替换后重复原句。

输入、旧P、冻结C、A、关键中文基线和本P输出 SHA256 见 handoff-locks.json。旧 P/C、正式 registry、patch、snapshot、gate、pipeline 均未改；无编号、subject、receipt、helper、外发、发布或推送。后继 C 必须读锁定整份英语 overlay，不只读说明。正式接受、表示、三任务 receipt 与 QA 仍沿正式链。
'''
(JOB/'producer.md').write_bytes(md.encode('utf-8'))

input_map={}
def add_lock(path,expected=None,purpose='input'):
    rel=path if isinstance(path,str) else str(pathlib.Path(path).relative_to(ROOT)).replace('\\','/')
    p=ROOT/rel; actual=sha(p)
    if expected and actual!=expected.upper(): raise RuntimeError(f'input lock mismatch {rel}: {actual} != {expected}')
    old=input_map.get(rel)
    if old and old['sha256']!=actual: raise RuntimeError(f'conflicting lock {rel}')
    input_map[rel]={'path':rel,'sha256':actual,'purpose':purpose}
for e in oldhand['inputs']: add_lock(e['path'],e['sha256'],'locked direct input inherited from original P')
for e in oldhand['outputs']: add_lock(e['path'],e['sha256'],'frozen prior-P reviewed output; immutable')
add_lock(OLD/'handoff-locks.json','0FA1A45A8A818D10AE48D154AD7C3A1DC8C76984DF3D8BDA8B690346451DD0A7','frozen prior-P input manifest; immutable')
add_lock(C/'handoff-locks.json','36CB632207B11136883AB75DA004FC46103F12867F04AA9BD9866481E6102B0D','frozen independent-C input manifest; immutable')
for e in chand['outputs']: add_lock(e['path'],e['sha256'],'frozen independent-C output; immutable')
add_lock(A,'5C27E552531DDA8797A605160365F250E365824C07BC2BA44ACB7EC0306E57A6','root adjudication; immutable')
for rel,purpose in [
('build/zh-critical.txt','current generated M1 critical text baseline'),
('build/manifests/paragraphs.jsonl','critical paragraph anchors and exact source hashes'),
('data/nomenclature/items.tsv','current item identity/structure reference'),
('data/nomenclature/forms.tsv','current form reference'),
('build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl','exact registered-use source map'),
('build/cli-construction/m3-first-production-20261006-a/job-05/derivation-candidates.jsonl','d2 source order and spans'),
('build/cli-construction/m3-realms-uses-continue-20261006-d/job-01/derivation-review.jsonl','d1 source spans')]:
    add_lock(rel,None,purpose)
outputs=[]
for fn in ['producer.md','item-choices.jsonl','derived-use-routing.jsonl']:
    p=JOB/fn
    outputs.append({'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p),'bytes':p.stat().st_size,'status':'frozen local P output; awaits distinct C/A; not accepted'})
manifest={
'schema_version':1,'package_id':'M3-N2N4-0079','producer_task_id':TASK,'role':'bounded literary rework producer P (Luna/max)','created_date':'2026-10-06','status':'frozen producer artifacts; not counter-reviewed, adjudicated, formally assembled or accepted',
'identity_basis':'This job own host-maintained stdout.jsonl first event thread.started.thread_id; owner/inherited IDs were not used.',
'scope':{'active_realm_items':94,'current_registered_forms':14,'registered_use_assignments_inherited':9666,'derived_routes_inherited':1277,'literary_use_overlays':len(overlays),'bounded_categories':{'Qi Condensation layers':109,'d2 correction':1,'unprefixed Third-Step short forms':42,'涅空 candidates':13,'次空涅 grade/title':77,'玄劫':145,'踏天':69,'local source/phrase bindings':len(local_overlays)}},
'root_adjudication':{'path':'data/nomenclature/batches/attempts/M3-N2N4-0079-20261006/adjudication.md','sha256':sha(A),'decisions':'R01-R08 and U01-U06 adopted for bounded rework; 59 choices have bounded inheritance but are not formally accepted; no item/form/M1 change is installed.'},
'reviewed_prior_P':{'task_id':'01a1102f-3c20-77b2-8ef1-d626a81d3e48','handoff_sha256':'0FA1A45A8A818D10AE48D154AD7C3A1DC8C76984DF3D8BDA8B690346451DD0A7'},
'reviewed_C':{'task_id':'01a11058-3e2f-78f0-9133-bb4b26b7880e','handoff_sha256':'36CB632207B11136883AB75DA004FC46103F12867F04AA9BD9866481E6102B0D','recommendations':{'bounded_inherit':59,'rework':32,'locally_unresolved':3}},
'inputs':list(input_map.values()),'outputs':outputs,
'reader_attribution':{'N4_early_continuation_task':'01a10fd7-297d-7420-9575-bc4f650e469a','N4_late_ordinal_continuation_task':'01a10fd7-297e-7080-b0b8-6174a60175a4','correction':'109 layers and 134 first-step routes belong to early continuation job-01; this P corrects its own record only.','this_P_task':TASK,'boundary':'Changed source/use spans in overlays were re-read locally; the 42 bounded Third-Step paragraphs were read in full. Unchanged 9,666 assignments were not reread.'},
'handoff_notes':'C must examine producer.md, all 94 item choices, exact-use overlays and exceptions, including actual English. Mechanical projection may preserve spans/IDs/hashes but cannot choose English or infer source correction. Host-maintained prompt.txt, request.json/temp variants, stdout.jsonl, stderr.log and result.md were not edited; mutable logs are not fixed literature-body locks. This file does not self-hash.'}
(JOB/'handoff-locks.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

assert len(read_jsonl(JOB/'item-choices.jsonl'))==94
newr=read_jsonl(JOB/'derived-use-routing.jsonl')
assert len(newr)==1+243+1034+len(overlays)
assert sum(x.get('record')=='literary_use_overlay' for x in newr)==len(overlays)-4
assert len([x for x in newr if x.get('overlay_id','').startswith('U03-THIRD-')])==42
assert len([x for x in newr if x.get('overlay_id','').startswith('U03-NIE-')])==13
assert len([x for x in newr if x.get('overlay_id','').startswith('U04-GRADE-')])==77
assert len([x for x in newr if x.get('overlay_id','').startswith('R06-ORD-')])==145
assert len([x for x in newr if x.get('overlay_id','').startswith('U05-HEAVEN-')])==69
for ent in manifest['inputs']: assert_lock(ROOT/ent['path'],ent['sha256'])
for ent in outputs: assert_lock(ROOT/ent['path'],ent['sha256'])
print(json.dumps({'task_id':TASK,'item_choices':94,'item_rework_rows':len(changed_ids),'forms':len(forms),'route_rows':len(newr),'derived_base_rows':len(d1)+len(d2),'overlay_rows':len(overlays),'overlay_counts':{'layers':109,'third_step':len(third_overlays),'niekong':len(nie_overlays),'secondary_grade':len(grade_overlays),'profound_ordeal':len(profound_overlays),'heaven_treading':len(heaven_overlays),'local':len(local_overlays)},'input_lock_count':len(manifest['inputs']),'outputs':outputs},ensure_ascii=False,indent=2))
