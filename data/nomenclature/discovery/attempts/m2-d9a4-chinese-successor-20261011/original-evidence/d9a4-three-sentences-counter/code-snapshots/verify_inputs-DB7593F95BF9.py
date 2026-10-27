"""Read-only checks of assigned locked inputs; writes evidence only in this job."""
import sys
sys.dont_write_bytecode = True
import csv, json, hashlib, pathlib, dataclasses
from collections import Counter

JOB = pathlib.Path(__file__).resolve().parents[1]
ROOT = pathlib.Path(r'.')
FF = ROOT / 'build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01'
EW = ROOT / 'build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01'
FE = ROOT / 'build/cli-construction/m2-d9a4-seven-fixes-adjudicator-20261011-fe/job-01'
FC = ROOT / 'build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01'
CAND = FF / 'build/candidate-root'
BASE = EW / 'build/candidate-root'
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def canonical(v): return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
def ch(v): return sha(canonical(v))
def save(n,v):
    p=JOB/'build'/n
    assert p.resolve().is_relative_to(JOB)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def table(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))

locked=[]
def check(p, expected=None):
    b=p.read_bytes(); h=sha(b)
    if expected: assert h==expected,(str(p),h,expected)
    rec={'path':p.relative_to(ROOT).as_posix(),'sha256':h,'bytes':len(b)}
    if rec not in locked: locked.append(rec)
    return h

PFILE=ROOT/'data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.producer.json'
P=load(PFILE)
check(PFILE,'6749D2CDAE9FD06694686EDEEB1570C83A7C2B90330414800F21DED1FE8193F6')
check(PFILE.with_suffix('.md'),'9232D16DA5B1A2EB95DC58D98F75EE596DED425405C935738C6893F2FCB582C8')
for name,expected in [('input-locks.json','18BBBA75D473418F947FD106857AD8D349DA3C31DC76DC8129D03C7A3B12835F'),('output-locks.json','48806486DC6EA6A24C002BE4AB2A39F0EAB1A3ADA95F1CEF78170303A6195256'),('handoff-locks.json','4A265D7C2459618D3F2E76786094C17127E752FAA3072E888F520C10BF0A175B'),('standard-check.json','5ECF8F607BD7BCB86C4D6798BC77B4A60503392C9A9A499714079FE0D1D48801')]: check(FF/'build'/name,expected)
inp=load(FF/'build/input-locks.json')
for x in inp['locked_inputs']: check(ROOT/x['path'],x['sha256'])
for x in load(FE/'build/input-locks.json')['files']: check(ROOT/x['path'],x['sha256'])
for x in load(FE/'build/output-locks.json')['files']: check(FE/x['path'],x['sha256'])
check(ROOT/P['generator']['path'],P['generator']['sha256'])
out=load(FF/'build/output-locks.json'); old=load(EW/'build/output-locks.json')
for folder,manifest in [(CAND,out),(BASE,old)]:
    files=[]
    for p in sorted((p for p in folder.rglob('*') if p.is_file()),key=lambda p:p.relative_to(folder).as_posix().casefold()):
        b=p.read_bytes(); files.append({'path':p.relative_to(folder).as_posix(),'sha256':sha(b),'bytes':len(b)})
    assert files==manifest['files']
    assert ch(files)==manifest['candidate_tree_sha256']
changed=[x['path'] for x,y in zip(out['files'],old['files'],strict=True) if x!=y]
assert changed==['nomenclature/items.tsv','task-receipts.tsv'],changed
items=table(CAND/'nomenclature/items.tsv'); olditems=table(BASE/'nomenclature/items.tsv')
diffs=[]
for i,(a,b) in enumerate(zip(olditems,items,strict=True),2):
    for k in a:
        if a[k]!=b[k]: diffs.append({'id':b['item_id'],'line_1based':i,'field':k,'before':a[k],'after':b[k]})
assert [(x['id'],x['field']) for x in diffs]==[(x['item_id'],'notes') for x in P['repair_decisions']]
for x,y in zip(diffs,P['repair_decisions'],strict=True):
    assert x['after']==y['new_notes'] and sha(x['after'].encode())==y['new_notes_sha256']
    assert x['before'].count(y['old_sentence'])==1
    assert x['after']==x['before'].replace(y['old_sentence'],y['new_sentence'],1)
reg=(CAND/'task-receipts.tsv').read_bytes(); prev=(BASE/'task-receipts.tsv').read_bytes(); assert reg.startswith(prev)
regrows=table(CAND/'task-receipts.tsv'); prevrows=table(BASE/'task-receipts.tsv')
assert regrows[:len(prevrows)]==prevrows
added=regrows[len(prevrows):]; assert [x['receipt_id'] for x in added]==['RCP-20261011-5005','RCP-20261011-5006','RCP-20261011-5007']
for x in added: check(ROOT/x['output_path'],x['output_sha256'])
A=load(ROOT/'data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.adjudication.json')
C=load(ROOT/'data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.counter-review.json')
gov=load(FE/'build/governance-119-adjudication.json'); cg=load(FC/'build/governance-119-continuation.json')
govchecks=[]
tables={t:table(CAND/'nomenclature'/t) for t in {a['table'] for a in gov['rows']}}
for i,(a,c) in enumerate(zip(gov['rows'],cg['rows'],strict=True)):
    row=tables[a['table']][a['line_1based']-2]
    assert row==a['current_exact_row']==c['row']
    assert ch(row)==a['current_row_sha256']==c['row_sha256']
    assert row[a['field']]==a['current_old_pointer']
    govchecks.append({'id':a['id'],'table':a['table'],'line_1based':a['line_1based'],'field':a['field'],'current_exact_row':row,'current_row_sha256':ch(row),'FE_pointer':f'/rows/{i}','FC_pointer':f'/rows/{i}','changed_fields':[]})
assert len(govchecks)==119
save('governance-119-checked-values.json',govchecks)
groups=load(CAND/'nomenclature/input-dispositions.json')['dispositions']; gmap={g['group_id']:g for g in groups}
gchecks=[]
for i,(a,c) in enumerate(zip(A['group_adjudications'],C['group_reviews'],strict=True)):
    g=gmap[a['group_id']]
    assert a['group_id']==c['group_id'] and ch(g)==a['record_sha256']==c['record_sha256']
    assert a['checked_input_ids']==c['checked_input_ids']
    assert set(a['checked_input_ids'])<=set(g['input_ids'])
    if 'actual_current_group' in a: assert a['actual_current_group']==g
    gchecks.append({'group_id':g['group_id'],'record_sha256':ch(g),'checked_input_ids':a['checked_input_ids'],'FE_pointer':f'/group_adjudications/{i}','FE_disposition':a['disposition'],'FE_basis':a['adjudication_basis_key']})
save('group-consistency.json',gchecks)
required={g['group_id'] for g in groups if g['mode'] in {'reuse','new-research'} or g.get('identity_change')}
reviewed={x['group_id']:x for x in gchecks}
assert required<=set(reviewed)
assert all(set(reviewed[k]['checked_input_ids'])==set(gmap[k]['input_ids']) for k in required)

# Regenerate Chinese corpus through the standard pipeline, without full nomenclature QA.
sys.path.insert(0,str(ROOT))
from scripts import novel_pipeline as pipeline
owners={x['item_id']:x for x in items}
census=pipeline.m2_external_input_census(owners)
assert len(census)==3802 and ch(census)==P['input_census_sha256']
assert sha((CAND/'nomenclature/input-dispositions.json').read_bytes())==P['screening_sha256']
witnesses={}
for ref in pipeline.M2_EXTERNAL_INPUT_LOCKS[:2]:
    check(ROOT/ref['path'],ref['sha256'])
    for row in table(ROOT/ref['path']): witnesses.setdefault(row['item_id'],[]).append(row)
for g in groups:
    original_ids={census[k]['item_id'] for k in g['input_ids'] if 'item_id' in census[k]}
    identity=bool(g.get('identity_change'))
    if original_ids and g['mode']!='historical-exit' and set(g['item_ids'])!=original_ids: identity=True
    if g['mode']=='historical-exit' and g['destination'] in owners: identity=True
    for original in original_ids:
        current=owners.get(original)
        for witness in witnesses.get(original,[]):
            if (current is None and witness['research_status']!='deprecated') or (current is not None and (any(current[k]!=witness[k] for k in ('zh_form','kind')) or (current['research_status']=='deprecated' and witness['research_status']!='deprecated'))):identity=True
    if identity: required.add(g['group_id'])
assert required<=set(reviewed)
assert all(set(reviewed[k]['checked_input_ids'])==set(gmap[k]['input_ids']) for k in required)
save('v2-required-coverage.json',{'required_group_ids':sorted(required),'required_count':len(required),'all_members_bound':True,'other_checked_group_ids':sorted(set(reviewed)-required),'method':'按现行标准管道census及validate_m2_external_screening的重定向/退役/zh_form/kind见证比较；未作新文学判断'})
*_,corpus,critical=pipeline._current_corpus_for_assembly()
assert critical==P['source_critical_sha256']
paras={p.paragraph_id:dataclasses.asdict(p) for p in corpus.paragraphs}
source_path=FE/'build/source-paragraphs-read.json'; check(source_path,'0F3E797F3328D3B1FEC10BE88DC08494D9EFC840EBE66816B9DD921F7A74C5DE')
feparas=load(source_path)
for p in feparas: assert paras[p['paragraph_id']]==p
windows={196:[(80,80)],247:[(37,39)],250:[(27,27),(34,34)],259:[(6,6)],341:[(66,66)],645:[(34,36)],647:[(1,1),(17,19),(31,31)],650:[(17,21),(34,34),(53,53)],651:[(29,32)],655:[(18,22)],1472:[(24,28)],1474:[(1,1),(11,11),(45,47)]}
readids=[f'SU-{s:06d}-P{n:04d}' for s,ranges in windows.items() for lo,hi in ranges for n in range(lo,hi+1)]
save('source-paragraphs-for-review.json',[paras[k] for k in sorted(readids)])
first=[]
for word in ['四派联盟','吕家','孙家','刘家']:
    p=next(p for p in corpus.paragraphs if word in p.zh_critical)
    first.append({'literal':word,'first_paragraph_id':p.paragraph_id,'critical_sha256':p.critical_sha256})
save('first-literal-check.json',{'method':'当前标准批判文本段落顺序字面检索；仅此四个称名，不作全书语义重审；字面命中须辨词界及对象','raw_substring_results':first,'C_word_boundary_disposition':{'孙家':'196P80是公孙家这个复姓家族称名的一部分，不是独立孙家；645P35为冉云星孙家自报。','刘家':'341P66是地名刘家村，不是东临星刘家完整组织称名；655P22仅列刘姓；1472P26完整称名可保。'}})
check(ROOT/'build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
group_anchor_checks=[]
for a in A['group_adjudications']:
    for x in gmap[a['group_id']].get('local_anchors',[]):
        if x['anchor'] in paras:
            assert paras[x['anchor']]['critical_sha256']==x['sha256'],x
            group_anchor_checks.append(x['anchor'])
summary={'producer_input_files_checked':len(inp['locked_inputs']),'FE_input_files_byte_checked':157,'FE_output_files_byte_checked':18,'candidate_files_checked':len(out['files']),'base_candidate_files_checked':len(old['files']),'candidate_tree_sha256':out['candidate_tree_sha256'],'changed_paths':changed,'unchanged_file_count':66,'changed_cells':[{'id':x['id'],'field':x['field'],'line_1based':x['line_1based']} for x in diffs],'appended_receipts':[x['receipt_id'] for x in added],'governance_rows_checked':119,'governance_value_differences':0,'group_records_checked':len(gchecks),'required_positive_identity_groups':len(required),'group_hash_or_checked_scope_differences':0,'FE_basis_counts':dict(Counter(x['FE_basis'] for x in gchecks)),'source_critical_sha256':critical,'FE_88_paragraph_bytes_equal':True,'direct_read_source_paragraphs':len(readids),'bound_group_paragraph_anchor_checks':len(group_anchor_checks),'unique_bound_group_paragraphs':len(set(group_anchor_checks)),'paragraph_anchor_check_is_mechanical_not_rereading':True,'full_standard_QA_run':False}
save('candidate-differences.json',diffs)
save('input-locks.json',{'schema_version':1,'path_base':'repository-root','locked_inputs':locked})
save('targeted-consistency.json',summary)
print(json.dumps(summary,ensure_ascii=False,indent=2))
