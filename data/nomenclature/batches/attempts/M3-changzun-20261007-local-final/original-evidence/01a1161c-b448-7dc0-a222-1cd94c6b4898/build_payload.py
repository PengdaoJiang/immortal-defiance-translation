"""Construct this job's finite proposal and evidence ledger, not official tables."""
from pathlib import Path
import json, hashlib, re, csv, difflib, sys
sys.dont_write_bytecode=True
from inspect_scope import ROOT, JOB, AY, BM, BX, TASK, sha, dump

assert not (JOB/'handoff-locks.json').exists()
def rel(p): return p.relative_to(ROOT).as_posix()
def line(p,n): return p.read_text(encoding='utf-8').splitlines()[n-1]
ops=[]
def replace(p,n,new,reason):
    old=line(p,n); assert old!=new
    changes=[{'span_0_based':[a,z],'old':old[a:z],'new':new[b:y]} for tag,a,z,b,y in difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes() if tag!='equal']
    ops.append({'action':'overlay-only-listed-change-spans','path':rel(p),'file_sha256':sha(p),
        'selector':{'line_1_based':n,'line_sha256':hashlib.sha256(old.encode()).hexdigest().upper()},
        'old':old,'new':new,'change_spans':changes,'reason':reason,'new_judgment_producer_task_id':TASK,
        'immutable_ancestor_not_edited':True})
p=AY/'build/inherited/producer.md'
replace(p,364,'| NOM-000831长尊会／Changzun Council | Assembly of Elder Venerables保敬位而容易被读成成员类别；Changzun Assembly保名根但机构发令/治理感较弱；Council of Elders损失专名根。选Changzun Council，接受保音少一层透明尊位意象的代价。既有席位、长老、治理和发令由本地原文支持，不据Council增投票、平权或议会章程。短the Council，所有格the Changzun Council\'s/the Council\'s；`a seat on the Changzun Council`。930的席位仍是有条件野心；不把会名变个人号或修为境阶。Changzun沿现有保音文学路线，未获作者注音，不作为长字确定读音的中文结论。掌尊会字面接口及同指未决另保。N2限EN-COUNCIL-ELDER；当前CE局部P的比较及源位约束优先，旧取舍保史。 |','831唯一根、短式、席位和理由一并覆盖；备选不作活跃别名。')
replace(p,57,line(p,57).replace("the Assembly's Hall of Heaven's Punishment","the Council's Hall of Heaven's Punishment"),'只改1214从属构式中的831短根，天罚殿主选与含义不变。')
p=AY/'choices.tsv'
replace(p,52,line(p,52).replace('NOM-000831长尊会／Assembly of Elder Venerables','NOM-000831长尊会／Changzun Council'),'choices主选镜像随有效文学主行；旧来源身份仅说明祖先，不为CE新结论代签。')
p=AY/'build/inherited/use-review.md'
old=line(p,53)
new=old.replace('deputy head of the Assembly of Elder Venerables','deputy head of the Changzun Council').replace('`Chief Officer Yunluo`只保职掌中枢工作接口，不宣称真实官制','`Grand Diviner Yunluo of the Changzun Council`用于1506P44全形；无机构源短形为`Grand Diviner Yunluo`，继承BX的推衍/指挥并存界限，不宣称真实官制')
replace(p,53,new,'同一段同时消除副长机构根和旧Chief Officer接口的冲突，不借机构根改副职或1214名头。')
replace(p,82,line(p,82).replace("`the Assembly's chief diviner`工作职能接口仍不转实名氏族或独立会","`the Council's Grand Diviner`为已明机构后的属格；1387P70完整源形用`the Grand Diviner of the Changzun Council`，不转实名氏族或独立会"),'世代承职的旧临时职头改接BX Grand Diviner；王林声源及不论修为原限度不动。')
replace(p,100,line(p,100).replace('an order from the Assembly of Elder Venerables','an order from the Changzun Council').replace("`Yunluo, the Assembly's chief diviner`仅据此处推衍职能，不声称大司字面通译","`Grand Diviner Yunluo of the Changzun Council`用于1351P24全形；职衔保推衍/指挥并存，不声称大司字面通译"),'机构命令与云落完整组合统一；落生会及其十三席不在本次改动内。')
replace(p,187,line(p,187).replace('掌尊会在1194P56为三位族老所在','掌尊会实锚为当前B571的1195P1（旧稿1194P56是定位误记），该段说三人成为长老').replace('与既选长尊会`Assembly of Elder Venerables`不自动互代','与本次长尊会主选`Changzun Council`不自动互代'),'仅修本段旧831主根与错误 locator；掌尊会旧字面接口、中文源字、未决同指及其余后出局部覆盖不变。')
p=AY/'build/inherited/use-decisions.tsv'
replace(p,175,line(p,175).replace('SU-001194-P0056','SU-001195-P0001'),'当前定本的真实锚更正；旧NOM831列只能是疑点关联，不是正式指称分配。')

bxdelta=json.loads((BX/'precise-delta.json').read_text(encoding='utf-8'))
bxb=json.loads((BX/'dasi-use-bindings.json').read_text(encoding='utf-8'))
retained=[]
for i,o in enumerate(bxdelta['operations']):
    retained.append({'path':rel(BX/'precise-delta.json'),'pointer':f'/operations/{i}',
        'record_sha256':hashlib.sha256(json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper(),
        'disposition':'inherit unchanged; CE neither re-decides nor accepts this BX operation'})
dump('precise-delta.json',{'producer_task_id':TASK,'role':'producer','stage':'M3','status':'proposal-not-accepted',
    'scope':'NOM-000831 institutional root; dependent 3034/3035/FORM505 and local institution-bearing offices only',
    'execution':['Never alter the named locked files. These selectors describe effective overlays in a later assembled candidate.',
        'Apply this finite CE root/use overlay to the declared AY/BM/A and BX composition. Existing unrelated later local overlays continue to govern their own substrings; do not resurrect other clauses of ancestor lines.',
        'Full institution-title-person span emits once. BX previous subspans remain evidence only where the CE full span covers them.',
        'BX all 54 operations, all other forms and all other title/person choices remain unchanged; Grand Diviner is inherited, its independent C/A not presumed.',
        'C review quotations and prior A descriptions are historical evidence, never replacement targets. No new source/FORM/identity/receipt installation.'],
    'operations':ops,'bx_operations_retained':retained,
    'historical_unselected':['Assembly of Elder Venerables (831 former selection)','Changzun Assembly (former alternative)','Council of Elders (comparison only)','Chief Officer Yunluo (superseded interface)','chief diviner (superseded office interface)','Grand Intendant (BX superseded title choice)'],
    'retained_boundary':'the Assembly of the Presiding Venerable at 掌尊会 remains a bounded literal interface; NOT an accepted 831 alias or independently accepted institution.'})

# Every ancestor duplicate is addressed by exact, immutable carrier rather than global replacement.
inventory=[]
for i,o in enumerate(ops):
    inventory.append({'path':o['path'],'line':o['selector']['line_1_based'],'action':'active overlay','delta_pointer':f'/operations/{i}'})
    if '/build/inherited/' in o['path']:
        wp=ROOT/'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-01'/Path(o['path']).name
        assert line(wp,o['selector']['line_1_based'])==o['old']
        inventory.append({'path':rel(wp),'line':o['selector']['line_1_based'],'file_sha256':sha(wp),
            'action':'immutable ancestral mirror; consumed only through AY inherited composition and the same CE overlay, never a second live choice','delta_pointer':f'/operations/{i}'})
for p,n,note in [
    (ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/producer.md',201,'effective row comes from BX operations/48; Grand Diviner + Changzun Council retained'),
    (ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/producer.md',205,'3166 deputy head of the Changzun Council unchanged'),
    (ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/producer.md',215,'effective shared prose comes from BX operations/49; unchanged'),
    (ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/decisions.md',63,'3035 Yunluo and short personal interface unchanged'),
    (ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/decisions.md',94,'effective FORM505 row comes from BX operations/50; unchanged'),
    (ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/decisions.md',125,'effective prose comes from BX operations/51; no divine-oracle claim revived')]:
    inventory.append({'path':rel(p),'line':n,'old':line(p,n),'action':'retain effective BX/AY value','note':note})
for p in [BX/'producer.md',BX/'precise-delta.json',BX/'dasi-use-bindings.json',BM/'item-opinions.tsv',BM/'group-opinions.md',BM/'source-checks.md',ROOT/'data/nomenclature/batches/attempts/M3-organizations-20261007-complete/adjudication.md']:
    inventory.append({'path':rel(p),'file_sha256':sha(p),'action':('BX C03 actual values retained; full-span qualification in use ledger' if p.parent==BX else 'immutable C/A historical reasoning; no text edits or new signature'),'note':'All English alternatives/old fields remain evidence, not duplicate active primary names.'})
dump('carrier-inventory.json',inventory)
input_manifest=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
known={x['path'] for x in input_manifest['inputs']}
for x in inventory:
    if 'file_sha256' in x and x['path'] not in known:
        input_manifest['inputs'].append({'path':x['path'],'sha256':x['file_sha256'],'kind':'specific immutable ancestral mirror, read/checked only for the CE root conflict'})
        known.add(x['path'])
dump('input-locks.json',input_manifest)

ps=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8')]
byid={p['paragraph_id']:p for p in ps}
bybx={}
for i,b in enumerate(bxb): bybx.setdefault(b['anchor'],[]).append((i,b))
aymap={p['anchor']:p for p in csv.DictReader((AY/'use-map.tsv').open(encoding='utf-8-sig'),delimiter='\t') if 'NOM-000831' in p['navigation_candidate_ids_only']}
readrows=json.loads((JOB/'source-context.json').read_text(encoding='utf-8'))+json.loads((JOB/'source-context-supplement.json').read_text(encoding='utf-8'))
readset={x['anchor'] for x in readrows}
bare_seen=set()
bindings=[]
pattern=re.compile(r'长尊会(?:的)?(?:大司云落|云落大司|大司)|长尊会|掌尊会|长尊|云落大司|大司云落|大司|云落')
for p in ps:
    t=p['zh_critical']; pid=p['paragraph_id']
    for m in pattern.finditer(t):
        s=m.group();a,z=m.span(); inherited=[]
        for i,b in bybx.get(pid,[]):
            if a<=b['span_0_based'][0] and b['span_0_based'][1]<=z:
                inherited.append({'path':rel(BX/'dasi-use-bindings.json'),'array_index':i,'old_surface':b['surface'],'old_span':b['span_0_based'],'old_english':b['new']})
        b={'anchor':pid,'span_0_based':[a,z],'surface':s,'source_sha256':p['critical_sha256'],
            'bx_exact_inputs':inherited,'AY_reading_index':aymap.get(pid,{}).get('reading_index'),
            'reading':'CE continuous local reread' if pid in readset else 'inherit applicable complete AY/BX reading; exact span/hash checked here'}
        if pid=='SU-000431-P0055' and s=='云落':
            b.update({'disposition':'exclude cross-word false positive','item_ids':[],'old':None,'new':None,'limit':'慕容云 + 落下; not Yunluo. No word or source correction.'})
        elif s=='掌尊会':
            b.update({'disposition':'retain local unresolved surface','item_ids':[],'related_issue_item':'NOM-000831','old':'the Assembly of the Presiding Venerable','new':'the Assembly of the Presiding Venerable',
                'limit':'Literal inherited interface only; neither 831 co-reference, accepted organization, new FORM nor source-letter correction.'})
        elif s=='长尊':
            assert pid=='SU-001393-P0023'
            b.update({'disposition':'local interrupted institution invocation','item_ids':['NOM-000831'],'old':None,'old_status':'no independent exact English token was supplied; inherited complete-institution rule only','new':'Changzun—',
                'limit':'Fragment 我长尊…… cut off by following speaker; use our Changzun— as phrase, do not finish Council or invent a personal title/form.'})
        elif s=='长尊会':
            b.update({'disposition':'replace institution naming component','item_ids':['NOM-000831'],'old':'Assembly of Elder Venerables','new':'Changzun Council',
                'old_status':'exact inherited primary stem, applied as naming component; not an old translated sentence',
                'limit':'Use the Changzun Council / the Council and their possessives according to local syntax; no blanket source abbreviation, equality of strength or new membership.'})
        elif s.startswith('长尊会'):
            named='云落' in s
            val='Grand Diviner Yunluo of the Changzun Council' if named else 'the Grand Diviner of the Changzun Council'
            b.update({'disposition':'retain BX English with complete shared-institution span','item_ids':['NOM-000831','NOM-003034']+(['NOM-003035'] if named else []),'form_id':'FORM-000505' if '云落大司' in s else None,
                'old':inherited[0]['old_english'],'new':val,
                'limit':'Only one emitted complete phrase; suppress separate 831, 3034, 3035 outputs inside this span. 的 belongs to the same dependent name, not a second institution output.'})
        elif '大司' in s:
            assert len(inherited)==1,(pid,s)
            val=inherited[0]['old_english']
            b.update({'disposition':'inherit unchanged BX title/name phrase','item_ids':['NOM-003034']+(['NOM-003035'] if '云落' in s else []),'form_id':'FORM-000505' if s=='云落大司' else None,'old':val,'new':val,
                'limit':'No institution or name inserted when absent. Body, voice, prediction, command, departure, succession and uncertainty follow source.'})
        else:
            assert s=='云落'
            bare_seen.add(pid)
            val='I' if pid=='SU-001354-P0026' else 'me' if pid=='SU-001387-P0069' else 'Yunluo'
            b.update({'disposition':'inherit bare personal name/self-reference policy','item_ids':['NOM-003035'],'old':val,'new':val,
                'old_status':'inherited AY/BX name and I/me policy applied to source; not a previously locked per-token translation',
                'limit':'1354P26 self-report I; 1387P69 self-reference me; 1387P57 self-introduction keeps Yunluo; no extra full title or institution.'})
            if pid not in readset:b['reading']='CE displayed complete bare-name paragraph; surrounding full reading inherited'
        bindings.append(b)
dump('use-bindings.json',bindings)
dump('bare-name-read-paragraphs.json',[{'anchor':pid,'text':byid[pid]['zh_critical'],'source_sha256':byid[pid]['critical_sha256']} for pid in sorted(bare_seen-readset)])

coverage=[]
for anchor,row in aymap.items():
    matches=[i for i,b in enumerate(bindings) if b['anchor']==anchor and (b['surface'].startswith('长尊') or b['surface']=='掌尊会')]
    assert matches,anchor
    coverage.append({'AY_use_map_anchor':anchor,'AY_reading_index':row['reading_index'],'CE_use_binding_indices':matches,'candidate_not_identity':True})
bxcoverage=[]
for i,old in enumerate(bxb):
    hits=[j for j,b in enumerate(bindings) if any(v['array_index']==i for v in b['bx_exact_inputs'])]
    assert len(hits)==1,(i,hits)
    bxcoverage.append({'BX_index':i,'CE_index':hits[0],'disposition':'retained phrase' if bindings[hits[0]]['old']==bindings[hits[0]]['new'] else 'two 的 source spans extended to include governing institution; same office and root'})
dump('coverage.json',{'AY_831_anchor_routes':coverage,'BX_106_span_routes':bxcoverage,
    'scope_counts':{'AY_candidate_anchors':len(coverage),'BX_inherited_spans':len(bxcoverage),'use_records_including_exclusions':len(bindings),'root_full_occurrences':sum(p['zh_critical'].count('长尊会') for p in ps),'unresolved_palms':sum(p['zh_critical'].count('掌尊会') for p in ps),'bare_name_tokens':sum(b['surface']=='云落' and b['item_ids']!=[] for b in bindings)},
    'limits':'Finite textual inventory plus inherited complete literary reading. Counts do not decide co-reference or acceptance.'})
print(json.dumps({'operations':len(ops),'retained_BX_operations':len(retained),'bindings':len(bindings),'AY_anchors':len(coverage),'BX_spans':len(bxcoverage),'bare_paragraphs_new':len(bare_seen-readset)},ensure_ascii=False))
