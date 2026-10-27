"""Read-only audit of frozen 0078 inputs; emits stdout, never writes files."""
import collections, csv, hashlib, json, pathlib, re, sys
ROOT = pathlib.Path(r'.')
P = ROOT / 'build/cli-construction/m3-0078-complete-producer-20261006-e/job-01'
def js(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p): return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def tsv(p): return list(csv.DictReader(p.open(encoding='utf-8-sig', newline=''), delimiter='\t'))
producer = js(P/'M3-N2N4-0078.producer.json')
rows = [x for f in sorted(P.glob('*usage-adaptation-part-*.jsonl')) for x in jl(f)]
exclusions = jl(P/'M3-N2N4-0078-screened-exclusions.jsonl')
headings = jl(P/'M3-N2N4-0078-chapter-title-adaptation.jsonl')
paras = {x['paragraph_id']: x['zh_critical'] for x in jl(ROOT/'build/manifests/paragraphs.jsonl')}
mode = sys.argv[1] if len(sys.argv)>1 else 'summary'
if mode == 'summary':
    errs=[]
    for x in rows+exclusions:
        t=paras[x['paragraph_id']]; s=x['source_span']
        if t[s['start']:s['end']]!=s['surface'] or hashlib.sha256(t.encode()).hexdigest().upper()!=x['source_critical_sha256']: errs.append(x.get('source_use_id',x['paragraph_id']))
    source=jl(ROOT/'build/cli-construction/m3-first-production-20261006-a/job-04/use-mapping.jsonl')
    locks=[]
    def walk(x):
        if isinstance(x,dict):
            if 'path' in x and 'sha256' in x:
                f=ROOT/x['path']; locks.append({'path':x['path'],'expected_sha256':x['sha256'],'actual_sha256':sha(f),'match':sha(f)==x['sha256']})
            for v in x.values(): walk(v)
        elif isinstance(x,list):
            for v in x: walk(v)
    walk(js(P/'handoff-locks.json'))
    han=[x for x in rows if re.search('[\u3400-\u9fff]',x['english_surface_proposal'])]
    prop=js(P/'M3-N2N4-0078-row-proposals.json')
    hanpr=[x for x in prop['appends']['english-precedents.tsv'] if re.search('[\u3400-\u9fff]',x['english_form'])]
    print(json.dumps({'locks':locks,'handoff_sha256':sha(P/'handoff-locks.json'),'body_count':len(rows),'unique_body_ids':len({x['source_use_id'] for x in rows}),'excluded_count':len(exclusions),'heading_count':len(headings),'span_or_context_errors':errs,'body_by_item':dict(collections.Counter(x['item_id'] for x in rows)),'han_surface_rows':[{'source_use_id':x['source_use_id'],'item_id':x['item_id'],'english_surface_proposal':x['english_surface_proposal']} for x in han],'han_precedents':hanpr,'possessive_count':sum(x['syntactic_or_disclosure_frame']=='possessive-before-的' for x in rows)},ensure_ascii=False,indent=2))
elif mode in ('short','possessive','titles','rare'):
    if mode=='short': selected=[x for x in rows if x['use_type'] not in ('canonical-full-name','registered-title-surface','item-noted-title-surface')]
    elif mode=='possessive': selected=[x for x in rows if x['syntactic_or_disclosure_frame']=='possessive-before-的']
    elif mode=='titles': selected=[x for x in rows if x['use_type'] in ('registered-title-surface','item-noted-title-surface')]
    else:
        count=collections.Counter(x['item_id'] for x in rows)
        selected=[x for x in rows if count[x['item_id']]<=8]
    start=int(sys.argv[2]) if len(sys.argv)>2 else 0
    count=int(sys.argv[3]) if len(sys.argv)>3 else len(selected)
    print('TOTAL',len(selected))
    for x in selected[start:start+count]:
        t=paras[x['paragraph_id']];s=x['source_span']
        text=t if mode!='possessive' else t[max(0,s['start']-45):s['end']+100]
        print(x['source_use_id'],x['item_id'],x['english_surface_proposal'],text)
elif mode=='paragraphs':
    for pid in sys.argv[2:]: print(pid,paras[pid])
elif mode=='exclusions':
    for x in exclusions: print(json.dumps(x,ensure_ascii=False))
elif mode=='rows':
    d=js(P/'M3-N2N4-0078-row-proposals.json')
    print(json.dumps(d,ensure_ascii=False,indent=2))
elif mode=='leftovers':
    covered=collections.defaultdict(list)
    for x in rows+exclusions: covered[x['paragraph_id']].append((x['source_span']['start'],x['source_span']['end']))
    surnames=['欧阳','南宫','上官','司马','慕容','东临','端木','司徒','申公']
    found=[]
    for pid,t in paras.items():
        for m in re.finditer('|'.join(surnames),t):
            if not any(a<=m.start()<b for a,b in covered[pid]): found.append((pid,m.start(),m.group(),t[max(0,m.start()-40):m.end()+70]))
    if len(sys.argv)>2:
        for row in found:
            if row[2]==sys.argv[2]: print(*row)
    else: print(collections.Counter(x[2] for x in found))
elif mode=='linkage':
    source=jl(ROOT/'build/cli-construction/m3-first-production-20261006-a/job-04/use-mapping.jsonl')
    print('SOURCE SAMPLE',json.dumps(source[0],ensure_ascii=False))
    print('UNITS SAMPLE',json.dumps(jl(ROOT/'build/manifests/source-units.jsonl')[342],ensure_ascii=False))
elif mode=='reading-scope':
    def group(xs,how): return {'occurrences':len(xs),'paragraph_ids':sorted({x['paragraph_id'] for x in xs}),'method':how}
    short=[x for x in rows if x['use_type'] not in ('canonical-full-name','registered-title-surface','item-noted-title-surface')]
    title=[x for x in rows if x['use_type'] in ('registered-title-surface','item-noted-title-surface')]
    poss=[x for x in rows if x['syntactic_or_disclosure_frame']=='possessive-before-的']
    counts=collections.Counter(x['item_id'] for x in rows)
    rare=[x for x in rows if counts[x['item_id']]<=8]
    print(json.dumps({'short':group(short,'C displayed and read full generated Chinese paragraphs in two sequential batches; 147 mapped short/address uses'),'titles':group(title,'C displayed and read the full paragraphs for all 31 title uses'),'rare':group(rare,'C displayed and read all mapped contexts for the seven items whose locked body count is at most eight; workload grouping only, not an acceptance quota'),'possessive':group(poss,'C read all 206 local Chinese windows, then independently read full paragraphs of seven definite syntactic counterexamples and two additional role-sensitive cases'),'other_plain_full_names':'Inherited locked job-04 Chinese reading and attribution, checked final English rules and all mechanical mappings; C does not claim to have reread every one of 1990 source occurrences.','exclusions':'All 115 disposition rows examined by their 12 rationale groups; independent source checks targeted different-person, prefix, family, token, delayed-identity and unnamed-Murong boundaries.','leftover_scan':'C mechanically checked all nine surname strings against mapped spans; read 97 Ouyang, 44 Shengong, 26 Duanmu, 3 Shangguan and 1 Murong context windows. 500 Donglin residual string hits were counted only, not all read or all classified as people.','additional_focus':'Explicit full paragraphs cited in counter-review.md and review-evidence.json were independently read; names and title contexts around SU-000807, SU-001146, SU-001410, SU-001476 were examined for voice and disclosure.','nonclaim':'These records describe C actual access, not a fresh full-book N4 producer inventory or a claim that the P inventory is complete.'},ensure_ascii=False,indent=2))
elif mode=='evidence':
    bad=['SU-000190-P0092','SU-000344-P0009','SU-000379-P0037','SU-000509-P0021','SU-000763-P0004','SU-000976-P0025','SU-001414-P0074']
    sensitive=['SU-001159-P0035','SU-001353-P0008']
    syntax=[]
    for pid in bad+sensitive:
        for x in rows:
            if x['paragraph_id']==pid and x['syntactic_or_disclosure_frame']=='possessive-before-的':
                syntax.append({'classification':'definite-counterexample' if pid in bad else 'role-sensitive-not-additional-definite-error','paragraph_id':pid,'source_use_id':x['source_use_id'],'item_id':x['item_id'],'source_span':x['source_span'],'english_surface_proposal':x['english_surface_proposal'],'source_critical_sha256':x['source_critical_sha256'],'paragraph':paras[pid]})
    missing=[('NOM-000706','申公兄',x) for x in ['SU-000714-P0045','SU-000715-P0031','SU-000715-P0033','SU-000722-P0027','SU-000766-P0052','SU-000771-P0026','SU-000771-P0028','SU-000771-P0034']]
    missing += [('NOM-001840','端木','SU-000153-P0048'),('NOM-001840','端木','SU-000153-P0054'),('NOM-001836','上官老魔','SU-000138-P0004'),('NOM-000508','慕容小辈','SU-000431-P0034'),('NOM-002307','欧阳兄','SU-000807-P0012')]
    omission=[]
    for iid,s,pid in missing:
        t=paras[pid]; a=t.index(s); b=a+len(s)
        covered=[x['source_span'] for x in rows+exclusions if x['paragraph_id']==pid and x['source_span']['start']<=a<x['source_span']['end']]
        omission.append({'item_id':iid,'paragraph_id':pid,'source_span':{'start':a,'end':b,'surface':s},'paragraph':t,'source_critical_sha256':hashlib.sha256(t.encode()).hexdigest().upper(),'covered_by_current_positive_or_exclusion_span':bool(covered),'english_disposition':'requires actual P adaptation and independent review; C supplies no final new rendering'})
    pids=['SU-000098-P0031','SU-000098-P0032','SU-000098-P0033','SU-000098-P0034','SU-000098-P0035','SU-000136-P0032','SU-000136-P0034','SU-000136-P0037','SU-000145-P0047','SU-000151-P0006','SU-000807-P0013','SU-000807-P0014','SU-000807-P0015','SU-000807-P0016','SU-000807-P0017','SU-000807-P0018','SU-000807-P0019','SU-000807-P0020','SU-000807-P0021','SU-001410-P0028','SU-001410-P0030','SU-001412-P0063','SU-001476-P0002','SU-001476-P0018','SU-001476-P0019']
    focus=[{'paragraph_id':pid,'paragraph':paras[pid],'source_critical_sha256':hashlib.sha256(paras[pid].encode()).hexdigest().upper()} for pid in pids]
    notes=[x for x in tsv(ROOT/'data/nomenclature/items.tsv') if x['item_id'] in ['NOM-001080','NOM-001646','NOM-001836','NOM-002985']]
    form=[x for x in tsv(ROOT/'data/nomenclature/forms.tsv') if x['form_id']=='FORM-000201']
    print(json.dumps({'syntax_cases':syntax,'definite_omitted_uses':omission,'focus_contexts':focus,'accepted_item_rows_for_local_interfaces':notes,'accepted_title_form':form,'interpretation':'The C reasoning is in counter-review.md. Extracts are from generated Chinese critical paragraphs, not the raw baseline. Offsets are Python Unicode code points.'},ensure_ascii=False,indent=2))
elif mode=='verify-links':
    units={x['source_unit_id']:x for x in jl(ROOT/'build/manifests/source-units.jsonl')}
    errors=[]; segments=0
    for x in headings:
        u=units[x['source_unit_id']]
        for a,b in [('title_zh','title_zh'),('source_critical_sha256','critical_sha256'),('source_anchor_sha256','source_anchor_sha256')]:
            if x[a]!=u[b]: errors.append(['heading',x['source_unit_id'],a])
        for s in x['segments']:
            segments+=1
            if x['title_zh'][s['start']:s['end']]!=s['surface']:errors.append(['segment',x['source_unit_id'],s])
    prop=js(P/'M3-N2N4-0078-row-proposals.json'); checked_before=0; appended=0
    for table,changes in prop['updates'].items():
        current=tsv(ROOT/'data/nomenclature'/table)
        for c in changes:
            key={'items.tsv':'item_id','name-analysis.tsv':'name_analysis_id','rendering-candidates.tsv':'rendering_id'}[table]
            found=[x for x in current if x[key]==c[key]]
            if len(found)!=1:errors.append(['update-key',table,c[key]]);continue
            for k,v in c['before'].items():
                checked_before+=1
                if found[0][k]!=v:errors.append(['before',table,c[key],k])
    for table,new in prop['appends'].items():
        path=ROOT/'data'/table if '/' in table else ROOT/'data/nomenclature'/table
        current=tsv(path); key=next(iter(current[0]))
        old_ids={x[key] for x in current}; new_ids=[]
        for x in new:
            appended+=1;new_ids.append(x[key])
            if x[key] in old_ids:errors.append(['id-collision',table,x[key]])
        if len(set(new_ids))!=len(new_ids):errors.append(['duplicate-appended-id',table])
    source=jl(ROOT/'build/cli-construction/m3-first-production-20261006-a/job-04/use-mapping.jsonl')
    print(json.dumps({'heading_rows_checked':len(headings),'heading_segments_checked':segments,'before_values_checked':checked_before,'append_ids_checked':appended,'errors':errors,'scope':'Read-only linkage and before-value checks; does not imply literary acceptance or full m3-assemble validation.','source_mapping_row_count':len(source)},ensure_ascii=False,indent=2))
elif mode=='final-qa':
    import ast
    job=pathlib.Path(__file__).resolve().parent
    c=js(job/'counter-review.json'); errs=[]
    constants={}
    for n in ast.parse((ROOT/'scripts/novel_pipeline.py').read_text(encoding='utf-8-sig')).body:
        if isinstance(n,ast.Assign):
            for target in n.targets:
                if isinstance(target,ast.Name) and target.id in ('M3_N2N4_REVIEW_REQUIRED_KEYS','M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS'):
                    constants[target.id]=ast.literal_eval(n.value)
    rootkeys=constants.get('M3_N2N4_REVIEW_REQUIRED_KEYS')
    if rootkeys is None: errs.append('Pipeline counter-review required-key constant not found')
    elif not rootkeys<=set(c):errs.append('Missing required C root keys')
    expected={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':'M3-N2N4-0078','producer_receipt_id':'RCP-20261006-0001','producer_output_sha256':sha(P/'M3-N2N4-0078.producer.json'),'subject_sha256':producer['subject_sha256']}
    for k,v in expected.items():
        if c.get(k)!=v:errs.append(['root mismatch',k])
    pitems={x['item_id']:x['item_subject_sha256'] for x in producer['item_records']}
    ids=[]
    for x in c['item_reviews']:
        ids.append(x['item_id'])
        if not constants['M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS']<=set(x):errs.append(['item keys',x['item_id']])
        if x['item_subject_sha256']!=pitems.get(x['item_id']):errs.append(['item subject',x['item_id']])
        if x['recommendation'] not in {'accepted','rework-required','unresolved'}:errs.append(['recommendation',x['item_id']])
    if len(ids)!=len(set(ids)) or set(ids)!=set(pitems):errs.append('item coverage differs')
    def identity(path):
        for line in path.open(encoding='utf-8-sig'):
            x=json.loads(line)
            if x.get('type')=='thread.started':return x['thread_id']
        return None
    cid=identity(job/'stdout.jsonl');pid=identity(P/'stdout.jsonl')
    if cid!=c['counter_reviewer_task_id'] or pid!=c['producer_task_id'] or cid==pid:errs.append('actual identities differ/not independent')
    for link in re.findall(r'\]\(([^)]+)\)',(job/'counter-review.md').read_text(encoding='utf-8')):
        if not link.startswith(('https://','http://')) and not (job/link).is_file():errs.append(['missing local link',link])
    h=js(P/'handoff-locks.json'); drift=[]
    for record in h['locked_outputs']+h['reproduction_inputs']:
        if sha(ROOT/record['path'])!=record['sha256']:drift.append(record['path'])
    if drift:errs.append(['P/input drift',drift])
    evidence=js(job/'review-evidence.json')
    if len(evidence['definite_omitted_uses'])!=13 or any(x['covered_by_current_positive_or_exclusion_span'] for x in evidence['definite_omitted_uses']):errs.append('omission evidence mismatch')
    report={'schema_version':1,'check':'Local C contract, identity, exact item subjects, links and final drift check; no formal assembly','counter_task_id':cid,'producer_task_id':pid,'item_reviews':len(ids),'recommendations':dict(collections.Counter(x['recommendation'] for x in c['item_reviews'])),'p_locked_outputs_rechecked':len(h['locked_outputs']),'reproduction_inputs_rechecked':len(h['reproduction_inputs']),'pipeline_required_key_constants':{k:sorted(v) for k,v in constants.items()},'errors':errs,'passed':not errs}
    print(json.dumps(report,ensure_ascii=False,indent=2))
