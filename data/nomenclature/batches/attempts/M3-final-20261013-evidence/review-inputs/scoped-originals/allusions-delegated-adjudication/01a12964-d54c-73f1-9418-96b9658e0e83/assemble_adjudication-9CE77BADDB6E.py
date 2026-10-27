"""Assemble explicit A decisions and verify locked inputs; never edits the repository.

Literary judgments are authored in adjudication.md and decision-groups.tsv.
The script copies exact locked clauses and maps those judgments without choosing
translations. This bounded check does not replace novel_pipeline formal QA.
"""
from pathlib import Path
import collections
import csv
import hashlib
import json
import re

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
ME = '01a12964-d54c-73f1-9418-96b9658e0e83'
DIRS = {
 'P':'build/cli-construction/m3-final-natural-producers-20261007-bp/job-01',
 'C':'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-02',
 'CN':'build/cli-construction/m3-allusions-local-rework-20261007-cn/job-01',
 'CQ':'build/cli-construction/m3-four-local-successor-counters-20261007-cq/job-03',
}
EXPECTED_HANDOFF = {
 'P':'B3CA4069DAE8939323421FA475A0D9CA5C947042B008BA750FEF2942BDBF8F5F',
 'C':'E04A3DE78B17E953EBD6C6FF38639368376BB2BF0BFACDBACBEC642C3FEC5119',
 'CN':'56D2739DD2F8FECB54B26142B4A720B19175EEB87C8CBF1FACE0DA769B53D982',
 'CQ':'44EC24B2CDAD0D62BEEE34AB789CDFE0C35AAFA3127CD5C45183A7D2AB7E4E50',
}
TASKS = {'P':'01a115a4-fd1f-7822-9ec7-bed4fe7859a0','C':'01a115fc-be35-7ab1-b0e9-11b6d1fc6264',
 'CN':'01a11652-5c23-7d73-b7ff-16949dd04e99','CQ':'01a11666-628e-7bc2-9b1a-ef2beb90fa39'}
ROOT_A = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
PRIOR_A = {
 'M3-allusions-20261007-local-issues':'728C19DF0E5434696D97FA266F8F9A29E22EBAEA0654A0B0C49A499685066FE1',
 'M3-allusions-20261007-local-final':'6A747C58988BAA74469972564D5E97E122503C0B1BF7CDE91611AC25C99C9CF7',
 'M3-allusions-two-chinese-20261007-partial':'8897EEEE8C2D7B24AC3E6E86860CC0272FB5F103B2613681AC2A0D36753A8216',
 'M3-670-container-20261011-chinese-final':'3DC2AE646515F33057147F260014C0461D4DFA1073605E8AA185104DF0EE39EB',
}

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(name,obj): (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def lines(p): return p.read_text(encoding='utf-8-sig').splitlines()
def first(p): return json.loads(p.open(encoding='utf-8-sig').readline())
def check(path,expected=None,scope='byte verification only'):
 p=ROOT/path; raw=p.read_bytes(); actual=sha(raw)
 if expected is not None: assert actual==expected,(path,expected,actual)
 return {'path':path,'sha256':actual,'bytes':len(raw),'read_scope':scope}
def tablecell(s): return str(s).replace('|','&#124;').replace('\n','<br>')

assert not (JOB/'handoff-locks.json').exists(),'Frozen; no further writes.'
assert JOB==Path.cwd().resolve(),'Run only in this job.'
me=first(JOB/'stdout.jsonl')
assert me=={'type':'thread.started','thread_id':ME}
assert ME not in {*TASKS.values(),ROOT_A}
assert len(set(TASKS.values()))==4

input_checks=[]; manifests={}; identities={'A':me}
for role,d in DIRS.items():
 p=ROOT/d
 input_checks.append(check(d+'/handoff-locks.json',EXPECTED_HANDOFF[role],'identity, scope, version and output-lock metadata'))
 m=readj(p/'handoff-locks.json'); manifests[role]=m
 assert m['frozen'] is True
 identities[role]=first(p/'stdout.jsonl'); assert identities[role]['thread_id']==TASKS[role]
 for o in m['outputs']:
  input_checks.append(check(d+'/'+o['path'],o['sha256']))
for name,h in PRIOR_A.items():
 input_checks.append(check('data/nomenclature/batches/attempts/'+name+'/adjudication.md',h,'complete literary reading; prior disposition inherited, not re-signed'))

source_expected={
 'build/zh-critical.txt':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
 'data/editorial/m2-chinese-nomenclature-snapshot.json':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
 'data/nomenclature/items.tsv':'79EAC255A448A7C89413F83FFC1D2EAD75B05B4D21AA9602951AA2F04ED317E6',
 'data/nomenclature/forms.tsv':'6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D',
 'build/manifests/paragraphs.jsonl':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
 'build/manifests/paratext.jsonl':'2F4F0903AF2A8308A7E7A96248DFC41B52C4304E703CF436B609CCFACCF157F6',
 'build/manifests/source-units.jsonl':'8DCBAE75A03321343D21F290B8DA3E9B5262866D620DCB47FC9A3C8D095E9E20',
 'build/manifests/volumes.jsonl':'7AF50FDDF0B3C4DC26473CA1BD4D2BC1EBA2B66218B885553C27046AD4DE3180',
}
for p,h in source_expected.items():input_checks.append(check(p,h,'version check; Chinese excerpts actually read are separately enumerated'))
for p in ['AGENTS.md','data/governance/schema.md']:
 input_checks.append(check(p,scope='complete instruction/contract reading'))
snapshot=readj(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
assert snapshot['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'

# Check every replacement's original bytes and independently reconstruct all views.
cn=ROOT/DIRS['CN']; cq=ROOT/DIRS['CQ']; pp=ROOT/DIRS['P']; cc=ROOT/DIRS['C']
changes=readj(cn/'replacement-payload.json')['changes']; assert len(changes)==38
assert [d['change_id'] for d in changes]==[f'CN-{i:03}' for i in range(1,39)]
by_path=collections.defaultdict(list)
for d in changes:
 raw=(ROOT/d['source_path']).read_bytes(); assert sha(raw)==d['source_sha256']
 loc=d['locator']; assert raw[loc['byte_start_0based']:loc['byte_end_exclusive']]==d['old'].encode('utf-8')
 assert raw.count(d['old'].encode('utf-8'))==loc['old_occurrences']==1
 by_path[d['source_path']].append(d)
reconstructed={}
for path,ds in by_path.items():
 ordered=sorted(ds,key=lambda x:x['locator']['byte_start_0based'])
 assert all(a['locator']['byte_end_exclusive']<=b['locator']['byte_start_0based'] for a,b in zip(ordered,ordered[1:]))
 raw=(ROOT/path).read_bytes()
 for d in reversed(ordered):
  loc=d['locator']; raw=raw[:loc['byte_start_0based']]+d['new'].encode('utf-8')+raw[loc['byte_end_exclusive']:]
 reconstructed[path]=raw
for v in readj(cn/'effective-views.json')['views']:
 assert reconstructed[v['source']['path']]==(cn/v['path']).read_bytes()
cd=readj(cq/'delta-review.json')['decisions']; assert len(cd)==38
assert {d['change_id'] for d in cd}=={d['change_id'] for d in changes}
for a,b in zip(changes,cd):
 for key in ['change_id','source_path','source_sha256','locator']:
  assert a[key]==b[key],(key,a['change_id'])

# Original C's derived representations add no unread literary opinion.
units=readj(cc/'usage-unit-map.json')['units']; assert len(units)==151
oldusage=lines(pp/'usage-decisions.md'); effectiveusage=lines(cn/'effective/usage-decisions.md')
cusage=(cc/'usage-review.md').read_text(encoding='utf-8-sig'); citems=(cc/'item-review.md').read_text(encoding='utf-8-sig')
for i,u in enumerate(units,1):
 assert u['producer_text']==oldusage[u['p_line']-1][2:]
 assert '> '+u['producer_text'] in cusage
 assert f'### U{i:03}' in cusage
 for co in u['counter_opinions']:assert co['reason'] in cusage and co['reason'] in citems
notes=lines(cc/'item-notes.txt'); assert len(notes)==174
for line in notes:
 _,verdict,reason=line.split('|',2); assert reason in citems

# Mechanical equality of the old source attachments to current generated text.
source={}
for name in ['paragraphs','paratext']:
 for line in lines(ROOT/f'build/manifests/{name}.jsonl'):
  d=json.loads(line);source[d['paragraph_id']]=d['zh_critical']
for name,idkey in [('source-units','source_unit_id'),('volumes','volume_id')]:
 for line in lines(ROOT/f'build/manifests/{name}.jsonl'):
  d=json.loads(line);source[d[idkey]+'#heading']=d['heading_critical']
old_docs={}; literal=[]
for name in ['literal-occurrences.jsonl','supplement-candidates.jsonl','context-readings.jsonl','additional-readings.jsonl']:
 for line in lines(pp/name):
  d=json.loads(line); assert source[d['anchor']]==d['text'],(name,d['anchor'])
  assert sha(d['text'].encode('utf-8'))==d['text_sha256']
  if d['anchor'] in old_docs: assert old_docs[d['anchor']]['text']==d['text']
  old_docs[d['anchor']]=d
  if name=='literal-occurrences.jsonl':
   literal.append(d)
   for match in d['matches']:
    for offset in match['offsets']:assert d['text'][offset:offset+len(match['surface'])]==match['surface']
assert len(old_docs)==1319

# The following 21 documents were displayed in full in this A's recitation read.
recitation=[d for d in literal if any(m['item_id'] in ['NOM-000007','NOM-000991'] for m in d['matches'])]
assert len(recitation)==21
(JOB/'source-read-recitation.jsonl').write_text(''.join(json.dumps({k:d[k] for k in ['anchor','text','text_sha256']},ensure_ascii=False)+'\n' for d in recitation),encoding='utf-8')
own_docs={};own_files=[]
for p in sorted(JOB.glob('source-read-*.jsonl')):
 count=0
 for line in lines(p):
  d=json.loads(line);assert source[d['anchor']]==d['text'];assert sha(d['text'].encode('utf-8'))==d['text_sha256']
  own_docs[d['anchor']]=d;count+=1
 own_files.append({'path':p.name,'count':count,'sha256':sha(p.read_bytes()),'basis':'complete text displayed and read by this A; repeated anchors deduplicated'})

scope=manifests['P']['scope']['item_ids']; assert len(scope)==174
groups=list(csv.DictReader((JOB/'decision-groups.tsv').open(encoding='utf-8'),delimiter='\t'))
gmap={}
for g in groups:
 for n in g['items_decimal'].split(','):
  iid=f'NOM-{int(n):06}'; assert iid not in gmap; gmap[iid]=g
assert set(gmap)==set(scope)
itemrows={}
for n,line in enumerate(lines(cn/'effective/literary-production.md'),1):
 if re.match(r'^\| NOM-\d{6} \|',line):
  cells=[v.strip() for v in line.strip('|').split('|')];iid=cells[0]
  itemrows[iid]={'item_id':iid,'line':n,'choice_and_alternatives':cells[1],'exact_effective_n3':line,'effective_line_sha256':sha(line.encode('utf-8'))}
assert set(itemrows)==set(scope)
opinions={}
for line in notes:
 n,v,why=line.split('|',2); opinions[f'NOM-{int(n):06}']={'verdict':v,'reason':why}
delta_by_line=collections.defaultdict(list)
for d in changes:
 delta_by_line[(Path(d['source_path']).name,d['locator']['line_1based'])].append(d['change_id'])
userecords=[]
for i,u in enumerate(units,1):
 line=effectiveusage[u['p_line']-1]; gids=list(dict.fromkeys(gmap[iid]['group_id'] for iid in u['item_ids']))
 inherited=delta_by_line.get(('usage-decisions.md',u['p_line']),[])
 status='采用本单元未裁余部；所列已裁差分只继承原A' if inherited else '采用本单元完整未裁命题，依各项/旧A边界'
 if i==1:status+='；670仅继承中文专案转出'
 userecords.append({'unit_id':f'U{i:03}','item_ids':u['item_ids'],'effective_p_line':u['p_line'],'exact_effective_clause':line,
  'clause_sha256':sha(line.encode('utf-8')),'groups':gids,'adjudication':status,'inherited_cn_changes':inherited,
  'new_adjudicator_task_id_for_unadjudicated_remainder':ME,'prior_adjudicator_for_any_inherited_portions':ROOT_A})
itemrecords=[]
for iid in scope:
 d=itemrows[iid]; ds=delta_by_line.get(('literary-production.md',d['line']),[])
 itemrecords.append({**d,'group_id':gmap[iid]['group_id'],'adjudication':'有效选择：未裁余部采用，已有A精确范围仅继承',
  'reason':gmap[iid]['adjudicator_reason'],'counter_opinion':opinions[iid],
  'usage_units':[u['unit_id'] for u in userecords if iid in u['item_ids']],
  'inherited_cn_n3_changes':ds,'new_adjudicator_task_id_for_unadjudicated_remainder':ME,
  'prior_adjudicator_for_any_inherited_portions':ROOT_A,
  'inheritance_scope_note':'CN column locates N3 row changes only; N2 withdrawals, N4 changes and prior Chinese dispositions are separately governed by adjudication.md and the complete 38-change manifest. Copied unchanged text in a replacement row is not automatically prior-A adjudicated.'})
assert all(i['usage_units'] for i in itemrecords)

groupmd=['# 逐项处分组 G01—G29','',f'A：`{ME}`。每组手写理由对所列全部项生效；“采用”仅对未裁余部，已裁差分保原A。完整边界以adjudication.md为准。','']
for g in groups:
 groupmd+=['## '+g['group_id'],'','、'.join(f'NOM-{int(n):06}' for n in g['items_decimal'].split(',')),'',g['adjudicator_reason'],'']
(JOB/'group-adjudication.md').write_text('\n'.join(groupmd),encoding='utf-8')
itemmd=['# 174项明确处分索引','',f'A：`{ME}`。主选/备选栏原样复制有效N3；采用的是主选及N4明确许可的分支，不使全部备选同时成为规范名。组理由见group-adjudication.md；CN差分、撤证及两中文专案保原A。','',
 '| item | 有效N3行与主选/备选 | 原C意见 | 本A处分组 | N4全部U单元 | 本行继承CN |','|---|---|---|---|---|---|']
for d in itemrecords:
 itemmd.append('| '+' | '.join(map(tablecell,[d['item_id'],str(d['line'])+'：'+d['choice_and_alternatives'],d['counter_opinion']['verdict'],d['group_id']+'：有效选择采用/继承，理由见该组',','.join(d['usage_units']),','.join(d['inherited_cn_n3_changes']) or '无本行替换；其他已裁范围见主稿']))+' |')
(JOB/'item-adjudication.md').write_text('\n'.join(itemmd)+'\n',encoding='utf-8')
usemd=['# 全部151用法单元终裁','',f'A：`{ME}`。以下每条完整有效N4命题已经文学审理并明确处分，含全命中规则、排除、转出、短形及全部例外。不是代表例摘要；表中锚依N4简写规则解析。旧A的条件在adjudication.md列明并优先，原稿过时的待决/在途字样仅为历史。','']
for d in userecords:
 usemd += [f"## {d['unit_id']} · 有效N4第{d['effective_p_line']}行",'',d['exact_effective_clause'],'',
  'A处分：'+d['adjudication']+'。理由：'+', '.join(d['groups'])+'（group-adjudication.md）。',
  '继承CN：'+(', '.join(d['inherited_cn_changes']) or '无本行差分；仍服从主稿明确的既裁范围')+'。',
  '完整行UTF-8 SHA-256：`'+d['clause_sha256']+'`。','']
(JOB/'usage-adjudication.md').write_text('\n'.join(usemd),encoding='utf-8')
dump('scope-dispositions.json',{'adjudicator_task_id':ME,'stage':'M3','formal_acceptance':False,'new_rework_items':[],
 'scope_count':174,'registered_form_count':6,'explicit_usage_units':151,'items':itemrecords,'usage':userecords,
 'inherited_delta_ids':[d['change_id'] for d in changes],
 'scope_rule':'All new decisions apply only to not-previously-adjudicated conclusions. Every old-A disposition retains its exact task identity, bytes, scope and limits; no receipt edge is created here.'})

complete_reads={
 'P':['literary-production.md','usage-decisions.md','n2-evidence.md'],
 'C':['counter-review.md','item-review.md','usage-review.md','external-review.md','usage-introduction.md'],
 'CN':['rework.md','effective/literary-production.md','effective/usage-decisions.md','effective/n2-evidence.md','effective-views.json'],
 'CQ':['counter-review.md','delta-review.md','reading-scope.md'],
}
reading=[]
for role,names in complete_reads.items():
 for name in names:
  path=DIRS[role]+'/'+name
  reading.append(check(path,scope='complete literary text: effective views plus every old replacement line' if role=='P' else 'complete text read'))
reading += [check('data/nomenclature/batches/attempts/'+name+'/adjudication.md',h,'complete prior-A reading') for name,h in PRIOR_A.items()]
dump('reading-scope.json',{'task_id':ME,'full_documents':reading,'cn_payload':'all 38 locators and old strings; all 36 package new strings read in full effective files; CN037/038 new strings separately read',
 'c_derived_equivalence':'item-notes and all usage-unit-map opinions exactly represented in completely-read C manuscripts; JSON metadata mechanically checked, not called an additional literary reading',
 'own_source_files':own_files,'own_unique_source_documents':len(own_docs),'own_source_anchors':sorted(own_docs),
 'old_p_unique_docs_inherited_not_claimed_as_own':1319,'m2_groups_inherited':144,
 'external_accesses_by_this_A':0,'local_original_external_extractions_by_this_A':0,
 'limits':'No claim to reread full novel, every old P/C source document, all external works, all M2 exclusions or adjoining packages. Source attachment equality is mechanical, not literary reading.'})

receiptpath=ROOT/'data/governance/task-receipts.tsv';receipts=list(csv.DictReader(receiptpath.open(encoding='utf-8-sig'),delimiter='\t'))
matches=[d for d in receipts if d['task_id'] in TASKS.values() or 'M3-allusions-' in d['output_path'] or 'M3-670-container-' in d['output_path']]
assert not matches,'Relevant formal chain now exists: inspect before issuing any new A edge.'
input_checks.append(check('data/governance/task-receipts.tsv',scope='parsed exact registry columns; searched selected P/C identities and allusions/670 output paths only'))
dump('input-audit.json',{'task_id':ME,'identity_first_events':identities,'checks':input_checks,
 'locked_outputs_checked':{k:len(v['outputs']) for k,v in manifests.items()},'all_checks_passed':True,
 'scope_item_count':len(scope),'kind_counts':manifests['P']['scope']['kind_counts'],
 'exact_package_replacements':36,'inherited_adjacent_proposals':2,'all_three_effective_views_reconstructed':True,
 'old_p_documents_mechanically_equal_current':len(old_docs),'old_c_item_notes_equivalent':174,'old_c_usage_map_equivalent':151,
 'receipt_rows_at_check':len(receipts),'matching_formal_chain_rows':matches,
 'source_locks':source_expected,'chinese_projection_sha256':snapshot['chinese_projection_sha256'],
 'limits':'No formal receipt/subject validation; no source transformation; checks cannot establish literary acceptance.'})
dump('preflight.json',{'task_id':ME,'status':'passed-bounded-preflight','formal_M3_QA':False,
 'item_count':174,'groups':len(groups),'usage_count':151,'registered_forms':6,'source_groups':24,
 'identity_distinct':True,'locked_input_checks_pass':True,'all_item_and_usage_dispositions_present':True,
 'source_reader_output_hashes_pass':True,'old_A_not_resigned':True,'new_rework_count':0,
 'formal_tables_or_receipts_written':False,'future_subject_or_source_accepted':False})
print(json.dumps({'preflight':'passed','items':174,'usage':151,'groups':len(groups),'own_source_unique':len(own_docs),
 'locked_outputs':sum(len(v['outputs']) for v in manifests.values()),'inherited_cn':38,'formal_acceptance':False},ensure_ascii=False))
