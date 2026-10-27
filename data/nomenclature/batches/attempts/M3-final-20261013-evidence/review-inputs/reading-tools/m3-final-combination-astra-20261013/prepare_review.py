"""Package this C's already-written judgments; never transform P or source files."""
from review_tools import ROOT, JOB, P, read, sha, paras
import hashlib, json, re

C = '01a11607-50b7-7f92-8895-d5b36e00b858'
PH = '6B628AF414CD44A384987C46CD147063337470A17D6DBE0F351B73D62B504EE4'
assert not (JOB/'handoff-locks.json').exists(), 'Frozen'
assert sha(P/'handoff-locks.json') == PH
assert read(P/'handoff-locks.json')['producer_task_id'] == '01a115ea-4430-7811-9d81-0e1e74a8775f'
with (JOB/'stdout.jsonl').open(encoding='utf-8-sig') as f:
    event = json.loads(f.readline())
assert event == {'type':'thread.started', 'thread_id':C}

def put(name, data):
    assert name in {'findings.json','review-index.json','reading-register.json','input-locks.json'}
    (JOB/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def stable_hash(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()

def lock(p, purpose):
    return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size,'use':purpose}

d = read(P/'precise-delta.json')
dp = (P/'precise-delta.json').relative_to(ROOT).as_posix()
source = {r['paragraph_id']:r for r in paras()}
units = {r['source_unit_id']:r for r in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines())}

def pointer(obj, ptr):
    for k in ptr.strip('/').split('/'):
        obj = obj[int(k)] if isinstance(obj,list) else obj[k]
    return obj

def correction(ptr, replacement):
    return {'reviewed_path':dp,'reviewed_file_sha256':sha(P/'precise-delta.json'),
            'json_pointer':ptr,'reviewed_value':pointer(d,ptr),'C_suggested_value':replacement,
            'status':'suggested wording only; not installed or accepted'}

f01 = [
 correction('/form_completions/0/reason', '保仙罡地理限定与集合，不补Venerables；采用既有仙罡大陆地名接口表达仙罡的地理所指。1652P39–40有前文全称，1652P42本段全称在仙罡九阳之后；1763P49与1999P20沿已确立简称，不称同段前文有全称。'),
 correction('/exact_use_priorities/16/reason', '保仙罡地理限定与集合，不补Venerables；1652P39–40前文及P42后文明确仙罡大陆，采用既有全地名接口；保王林反驳的声源与比较。'),
 correction('/exact_use_priorities/17/reason', '保仙罡地理限定与集合，不补Venerables；此处仙罡沿既有大陆简称，P49同段无全地名；保掌尊惊呼及随后九大天尊的解释。'),
 correction('/exact_use_priorities/18/reason', '保仙罡地理限定与集合，不补Venerables；此处仙罡沿既有大陆简称，P20同段无全地名；保P19–22当时九人与新增一人的对照，不添永久九席。')]
f02_old = d['operations'][21]['new']
assert f02_old.count('不机械升回Grand') == 1
f02_new = f02_old.replace('不机械升回Grand','不机械补回Great Heavenly Venerable')
findings = {
 'reviewer_task_id':C, 'reviewed_producer_task_id':d['producer_task_id'],
 'reviewed_handoff_sha256':PH, 'stage':'M3',
 'disposition':'Support the four actual English choices; require explicit disposition of two narrow explanation corrections. No acceptance or A signature.',
 'findings':[
  {'id':'F01','kind':'source-position explanation correction','group':'C04',
   'reason':'四个reason均误称同段前文已有全地名；并不影响既有仙罡地理所指或所选完整英语。',
   'evidence':[{'anchor':a,'zh_critical':source[a]['zh_critical'],'paragraph_sha256':hashlib.sha256(source[a]['zh_critical'].encode()).hexdigest().upper()} for a in ['SU-001652-P0039','SU-001652-P0040','SU-001652-P0042','SU-001763-P0049','SU-001999-P0019','SU-001999-P0020','SU-001999-P0021','SU-001999-P0022']],
   'corrections':f01,
   'preserve':'the Nine Suns of the Immortal Astral Continent; FORM-000038; all spans and three current source voices; no permanent nine seats.'},
  {'id':'F02','kind':'obsolete shorthand in new explanation','group':'C01',
   'reason':'旧Grand指旧Grand Celestial Venerable，改头后须说清不得把极古道尊补成Great Heavenly Venerable；Grand Venerable本身是受保护的另一称类，不能继续用含混简写。',
   'target_of_P_operation':{'path':d['operations'][21]['path'],'selector':d['operations'][21]['selector']},
   'corrections':[correction('/operations/21/new',f02_new)],
   'preserve':'Great Heavenly Venerable of Jigu; the Jigu Great Heavenly Venerable; Dao Venerable of Jigu; Jigu lineage and local disclosure limits.'}
 ],
 'next':'A must read this actual locked C and the locked P, explicitly dispose of F01/F02, and control any later correction. C suggestions are not future producer bytes or a signed subject.'}
put('findings.json',findings)

rules = {
 'C01':'counter-review.md / C01：独立支持Heavenly/Great/Lesser/Ascendant；保姜早期问鼎、白/黑/跃长短、冠词复数与力量谓语、1389试炼接口、受保护异头及0080/0079旧终裁。',
 'C02':'counter-review.md / C02：默认Perfected Huanglong；554指定Huang Long the Perfected等完整优先及同场裸名优先；不合并ID、不提前确证画像/分身、全称只发一次。',
 'C03':'counter-review.md / C03：Grand Diviner突出持续推衍，正文军令仍保；不认证准确/神授，保云落与机构边界及分身/本尊/死亡信息差。',
 'C04':'counter-review.md / C04：三完整形及四人复数可支持；不添神、永久九席或唯一首席。',
 'Nie':'counter-review.md / C01天尊涅段：逐段新读175绑定，保场所借代/层/神识/条件和外层英文，内部天尊不重复发；0079三路由终裁不回退。',
 'Retained':'counter-review.md / C01末段和C02：保现存接口和原P/C/A责任，核实际字段不变，不重签旧全包。'
}

def row(name, ptr, value, group, choice=None, finding=None):
    result = {'producer_file':name,'producer_json_pointer':ptr,'record_sha256_canonical_json':stable_hash(value),
              'C_disposition':'supported within stated inherited and local limits', 'reason_ref':group}
    for key in ['anchor','source_anchor','span_0_based','span','surface','item','item_id','form_id']:
        if key in value: result[key]=value[key]
    if choice is not None: result['reviewed_English_or_new_field']=choice
    if finding:
        result['C_disposition']='English choice supported; explanation correction requires explicit A disposition'
        result['finding_ref']=finding
    return result

index = {'reviewer_task_id':C,'producer_handoff_sha256':PH,
 'scope':'All actual rows below examined. Pointers bind unchanged locked P bytes; this index does not replace the readable literary review.',
 'canonical_record_hash':'SHA256 of UTF-8 JSON, ensure_ascii=False, sort_keys=True, separators=(comma,colon). This is not a file hash.',
 'rules':rules,
 'producer_files':[lock(P/name,'actual reviewed payload') for name in ['precise-delta.json','title-inventory.json','heading-heads.json','dasi-use-bindings.json','nie-use-bindings.json']],
 'operations':[], 'form_completions':[], 'exact_use_priorities':[], 'retained_interfaces':[],
 'explicit_existing_form_changes':[], 'title_inventory':[], 'heading_heads':[], 'dasi_uses':[], 'nie_uses':[]}
for i,r in enumerate(d['operations']):
    rr = row('precise-delta.json',f'/operations/{i}',r,r['group'],r['new'],'F02' if i==21 else None)
    rr['original_target']={'path':r['path'],'selector':r['selector']}
    index['operations'].append(rr)
for field in ['form_completions','exact_use_priorities','retained_interfaces','explicit_existing_form_changes']:
    for i,r in enumerate(d[field]):
        group = r.get('group', 'Retained' if field=='retained_interfaces' else 'C01')
        finding = 'F01' if (field=='form_completions' and i==0) or (field=='exact_use_priorities' and i in [16,17,18]) else None
        rr = row('precise-delta.json',f'/{field}/{i}',r,group,r.get('new') if field!='retained_interfaces' else None,finding)
        if field=='retained_interfaces':
            rr['original_target']={'path':r['path'],'selector':r['selector']}
            rr['retained_value_sha256_canonical_json']=stable_hash(r['new'])
        index[field].append(rr)
for name,key,group,choice_field in [
 ('title-inventory.json','title_inventory','C01','new_main'),
 ('heading-heads.json','heading_heads','C01','new_naming_construction'),
 ('dasi-use-bindings.json','dasi_uses','C03','new'),
 ('nie-use-bindings.json','nie_uses','Nie','new_head')]:
    for i,r in enumerate(read(P/name)):
        index[key].append(row(name,f'/{i}',r,group,r[choice_field]))
index['execution']=[{'index':i,'reviewed_value':r,'C_disposition':'preserve exact priority and scope; no future byte certification'} for i,r in enumerate(d['execution'])]
index['protected_unrelated_heads']=[{'English':r,'C_disposition':'preserve; outside this head replacement'} for r in d['protected_unrelated_heads']]
index['counts']={k:len(v) for k,v in index.items() if isinstance(v,list)}
assert [index['counts'][k] for k in ['operations','form_completions','exact_use_priorities','retained_interfaces','explicit_existing_form_changes','title_inventory','heading_heads','dasi_uses','nie_uses']]==[54,3,26,21,1,26,13,106,175]
put('review-index.json',index)

window_text = '''1110:20:30 1110:31:45 1387:61:73 1388:1:8 1506:66:73 1513:20:29 1524:24:33 1563:53:60 1564:18:28 1643:52:59 1652:36:45 1763:45:52 1900:1:15 1908:1:6 1916:31:36 1952:15:23 1952:1:14 1952:24:31 1957:1:9 1973:33:40 1988:1:7 1998:1:15 1999:17:24 2012:18:24 2041:25:34 2042:1:10 260:10:22 477:1:15 509:45:66 887:21:26 892:53:59'''
extra_text = '''1952:1:35 2041:1:14 2041:15:24 1916:5:8 1917:11:16 1695:1:19 1908:15:24 1960:9:16 1960:20:29 1960:30:35 1986:1:8 1986:9:18 1986:30:37 1988:15:24 1988:35:42 2028:11:18 1970:25:33 1652:36:46'''
read_groups = {}
def add(anchor,group):
    read_groups.setdefault(anchor,set()).add(group)
for field,name in [('dasi','dasi-use-bindings.json'),('nie','nie-use-bindings.json'),('headings','heading-heads.json')]:
    for r in read(P/name): add(r.get('anchor',r.get('source_anchor')),field+' all rows with full current source')
for r in d['exact_use_priorities']: add(r['anchor'],'all exact priorities with full current source')
queries=[]
for pattern,expected in [('黄龙真人',36),('白发(?:跃)?天尊|黑发跃天尊',50),('姜天尊|道一天尊|八极天尊|雪雨跃天尊|子奀跃天尊',25)]:
    hits=[r for r in source.values() if re.search(pattern,r['zh_critical'])]
    assert len(hits)==expected
    queries.append({'pattern':pattern,'paragraphs':len(hits),'scope':'all complete matching paragraphs displayed and read'})
    for r in hits:add(r['paragraph_id'],'complete query: '+pattern)
windows=[]
for spec in (window_text+' '+extra_text).split():
    unit,a,b=map(int,spec.split(':'))
    hits=[r for r in source.values() if r['source_unit_id']==f'SU-{unit:06d}' and a<=r['ordinal']<=b]
    windows.append({'displayed_window':spec,'actual_paragraph_ids':[r['paragraph_id'] for r in hits]})
    for r in hits:add(r['paragraph_id'],'complete displayed window: '+spec)
entries=[]
for a,groups in sorted(read_groups.items()):
    text = units[a.split('#')[0]]['heading_critical'] if '#heading' in a else source[a]['zh_critical']
    entries.append({'anchor':a,'text_sha256':hashlib.sha256(text.encode()).hexdigest().upper(),'read_in':sorted(groups)})
put('reading-register.json',{'reviewer_task_id':C,'source_binding':d['source_binding'],
 'basis':'Reconstruction of this C’s actual displayed-and-read ranges, described in reading-scope.md. Mechanical enumeration adds no claim of literary reading outside those ranges.',
 'queries':queries,'windows':windows,'counts':{'unique_paragraphs':sum('#heading' not in r['anchor'] for r in entries),'unique_headings':sum('#heading' in r['anchor'] for r in entries)},'entries':entries,
 'inherited':'Other old title/person/Wang Lin/0079/0080 use records retain their direct P/C/A reading and qualifications; not recounted as newly read.',
 'not_read_as_a_result_of_query':'166-paragraph 天尊 with 境界/修为 count-only query is excluded from this register.'})

inputs=[]
inputs.append(lock(P/'handoff-locks.json','direct producer byte lock, fully read structure; dispatch expected hash verified'))
for r in read(P/'handoff-locks.json')['outputs']:
    p=ROOT/r['path']; assert sha(p)==r['sha256']
    name=p.name
    purpose = ('full literary payload read' if name in ['producer.md','precise-delta.json','title-inventory.json','heading-heads.json','dasi-use-bindings.json','nie-use-bindings.json','sources.md','reading-scope.md']
               else 'script read only, not executed' if name in ['verify.py','inspect_inputs.py']
               else 'lock, structural or hash verification; not a claim of full literary reading')
    inputs.append(lock(p,purpose))
for r in read(P/'input-locks.json')['inputs']:
    p=ROOT/r['path']; assert sha(p)==r['sha256']
    inputs.append(lock(p,'inherited P dependency verified intact; this C’s narrower actual reading is specified in reading-scope.md'))
extra=ROOT/'docs/editorial/codex-governance.md'
if not any(r['path']==extra.relative_to(ROOT).as_posix() for r in inputs):inputs.append(lock(extra,'governance contract fully read'))
put('input-locks.json',{'reviewer_task_id':C,'identity_source':'own stdout.jsonl first thread.started; event recorded, mutable host log not locked',
 'identity_event':event,'authority':'root AGENTS plus host-pasted current entry and finite assignment; no historical continuation dispatch',
 'source_binding':d['source_binding'],'inputs':inputs,
 'scope_limit':'Hashing a dependency is not a claim that this C re-read its entire book, dossier, code or prior review. See reading-scope.md. No future projection or subject is signed.'})
print(json.dumps({'findings':2,'exact_correction_fields':5,'review_rows':sum(index['counts'][k] for k in ['operations','form_completions','exact_use_priorities','retained_interfaces','explicit_existing_form_changes','title_inventory','heading_heads','dasi_uses','nie_uses']),
                  'new_read_paragraphs':sum('#heading' not in r['anchor'] for r in entries),'new_read_headings':sum('#heading' in r['anchor'] for r in entries),'input_files':len(inputs)},ensure_ascii=False))
