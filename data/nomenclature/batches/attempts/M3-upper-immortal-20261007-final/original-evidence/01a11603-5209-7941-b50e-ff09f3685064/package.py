"""Local M3 packet assembly and finite QA; never transforms or writes project inputs."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from collections import Counter

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
REL = JOB.relative_to(ROOT).as_posix()
TASK = '01a11603-5209-7941-b50e-ff09f3685064'
BASE = 'build/cli-construction/'
AC = BASE + 'm3-materials-species-complete-producer-20261007-ac/job-02/'
AY = BASE + 'm3-resume-natural-producers-20261007-ay/job-04/'
AH = BASE + 'm3-persons-titles-complete-producer-20261007-ah/job-02/'
AT = BASE + 'm3-resume-natural-producers-20261007-ay/job-07/'
BH = BASE + 'm3-species-persons-counters-20261007-bh/job-01/'
BS = BASE + 'm3-places-resume-titles-counter-20261007-bs/job-02/'
B571 = 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
D82B = 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
F0CA = 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def obj(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def jl(p):
    return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines()]

def write(name, content):
    assert Path(name).name == name and name not in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen packet: no writes permitted'
    (JOB/name).write_text(content, encoding='utf-8', newline='\n')

def jwrite(name, data):
    write(name, json.dumps(data, ensure_ascii=False, indent=2)+'\n')

def linewrite(name, rows):
    write(name, ''.join(json.dumps(x, ensure_ascii=False)+'\n' for x in rows))

def record(path):
    p=ROOT/path
    return {'path':path,'sha256':sha(p),'bytes':p.stat().st_size}

def anchor(u,p):
    return f'SU-{u:06d}-P{p:04d}'

# Literal, human-authored naming decisions. No machine inference of meaning.
# source phrase, English fragment, source voice and local limits.
SPECS = [
(768,45,'八品上仙','Eighth-grade High Immortal','测试人影报阶；仅命名标签，不改随后四层与仙缘限制。'),
(768,46,'八品上仙','Eighth-grade High Immortal','王林复述；原省略号保留，仍不懂仙阶全表。'),
(779,11,'区区上仙级别的炼气士','a cultivator of merely the High Immortal class','邪气青年轻蔑王林；不添八品。'),
(780,11,'四品上仙','Fourth-grade High Immortal','邪气青年识被充作法灵的元神；与王林阴虚判断分声源。'),
(780,19,'九品上仙，不错','Ninth-grade High Immortal. Not bad','邪气青年平淡评价；只报眼前一魂，不给后来十三魂加阶。'),
(789,16,'上仙来此，不知有何要求？','High Immortal, what may we do for you?','老者恭敬询问来此所需；不是惊叫，不先加八品；震惊属P17王林内心。'),
(789,18,'上仙这个称呼','the title “High Immortal”','承王林所思的语义对照；引同一源词不统一早期普通敬称。'),
(789,19,'上仙，并非只是尊称','“High Immortal” was more than a form of respect','承王林所思的叙述，不误写老者当场解释制度。'),
(789,21,'八品上仙','An eighth-grade High Immortal','老者判断并自称下民说可以认出；本片段只覆盖八品上仙，其余句子不在替换span内。'),
(789,27,'上仙','High Immortal','老者称王林；相同判断后的敬呼，不添仙王亲属关系或确定身份。'),
(789,29,'上仙','High Immortal','同段第一次；上仙请来可回代Please come, High Immortal。'),
(789,29,'上仙','you','同段第二次；供上仙品尝可回代for you to taste，第一次保称头；此代词不成第二个阶名。'),
(789,38,'上仙','High Immortal','老者对王林解释阵法；不添品数。'),
(790,6,'上仙请','This way, High Immortal','老者引路；同一受称者。'),
(790,11,'上仙','High Immortal','老者被打断，保原省略号，不扩完整新句。'),
(790,12,'不瞒上仙','to be frank with you, High Immortal','老者对王林自述；此生唯一仙人是其见识范围。'),
(790,13,'上仙的身份','your identity as a High Immortal','老者称据典籍辨认，保其声源；不据此认可其余族人已信。'),
(790,18,'上仙的出现','your arrival, High Immortal','同段第一次；老者承上解释别人的恐惧。'),
(790,18,'上仙','you','同段第二次，是否为雾兽仍是族人的不确定；首处保称头。'),
(790,22,'上仙现在可是要去？','Would you go there now, High Immortal?','老者恭敬问王林；不改禁地归属。'),
(790,31,'对上仙不敬','disrespect the High Immortal','老者斥塔山；定指王林，不加八品。'),
(791,15,'上仙','High Immortal','老者求息怒、留塔山一命；这里只替称头，不增原谅已发生。'),
(792,13,'上仙不可！','High Immortal, no!','老者急阻；真正短促喊话，仍不加品数。'),
(792,17,'上仙快回来','High Immortal, come back quickly','老者急呼；后接开启仙阵及雾兽条件不改。'),
(792,37,'上仙请！','This way, High Immortal!','老者鞠躬引路；呼语无冠词。'),
(792,40,'上仙之前已经手下留情','the High Immortal has already shown you mercy','老者对塔山说王林；P41叙述证其手下留情，仍不替其加阶。'),
(792,48,'上仙','High Immortal','老者于入口说话；器物主名留原包。'),
(792,53,'上仙','High Immortal','塔山改用敬呼；不由此声称他已独立量出八品。'),
(792,55,'上仙','High Immortal','塔山再次自荐领路；同阶称头，原名不改。'),
(795,2,'上……上仙','High… High Immortal','老者看王林元神迟疑问话；称头适用于元神，不增加肉身。'),
(795,11,'上仙','the High Immortal','老者内心赞叹王林有此仆从；忠义是他对许立国表演的评价。'),
(805,16,'那区区上仙','that mere High Immortal','龙道子轻蔑王林；说话者此刻三品仙王，不混称者与受称者。'),
]

FALSE = {(29,32),(33,33),(291,11),(401,29),(425,43),(460,27),(539,11),(676,33),(719,62),(791,46),(798,12),(799,30),(1012,2),(1327,38),(1652,42),(1674,61),(1675,33),(1932,9),(1983,12)}
RANGES = {768:[(39,57)],779:[(1,14)],780:[(1,62)],789:[(6,40)],790:[(1,34)],791:[(10,19)],792:[(10,19),(34,55)],795:[(1,13)],796:[(18,33)],805:[(1,19)]}

def build():
    first=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
    assert first=={'type':'thread.started','thread_id':TASK}
    pins={BH+'handoff-locks.json':'1367A9DDDB486FA0A1590EF4C29162320D215B82EE25ABDBA1902D11313EE4EE',BS+'handoff-locks.json':'0A772BDF00AA076B5FD4E93ADAA07DD293342FF1FAC4C223C9CC575891C5D818',AY+'handoff-locks.json':'B42BEFEEC49CB41DF7096BBCD9975B0C28ECC71F069E2C45C229155054FA942A','build/zh-critical.txt':B571,'data/editorial/m2-chinese-nomenclature-snapshot.json':D82B}
    def collect(x):
        if isinstance(x,dict):
            if 'path' in x and 'sha256' in x and isinstance(x['path'],str) and isinstance(x['sha256'],str):
                if x['path'] in pins:assert pins[x['path']]==x['sha256']
                pins[x['path']]=x['sha256']
            for v in x.values():collect(v)
        elif isinstance(x,list):
            for v in x:collect(v)
    for f in [BH+'handoff-locks.json',BS+'handoff-locks.json',AY+'handoff-locks.json',AY+'production-subject.json',BH+'review-subject.json']:
        if f in pins:assert sha(ROOT/f)==pins[f],f
        collect(obj(ROOT/f))
    paths=['AGENTS.md','data/governance/schema.md','docs/workflow/nomenclature-research.md','data/nomenclature/batches/attempts/M3-species-20261007-complete/adjudication.md','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','build/manifests/paratext.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json','data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/nomenclature/chinese-origins.tsv','data/nomenclature/name-analysis.tsv']
    paths += [AC+x for x in ['species-production.md','naming-decisions.md','english-evidence.md']]
    paths += [AY+x for x in ['species-production.md','naming-decisions-final.md','handoff-locks.json','production-subject.json']]
    paths += [AH+x for x in ['producer.md','sources.md']]
    paths += [AT+x for x in ['producer.md','sources.md']]
    paths += [BH+x for x in ['handoff-locks.json','review-subject.json','counter-review.md','source-review.md','reading-notes.md']]
    paths += [BS+x for x in ['handoff-locks.json','counter-review.md','sources-review.md']]
    locked=[]
    for p in paths:
        x=record(p); x['upstream_expected_sha256']=pins.get(p)
        if p in pins:assert x['sha256']==pins[p],p
        locked.append(x)
    jwrite('input-locks.json',{'producer_task_id':TASK,'identity_event':first,'status':'observed_exact_inputs','source_critical_sha256':B571,'m2_snapshot_sha256':D82B,'chinese_projection_sha256':F0CA,'projection_check':'bound snapshot declaration; no PROJECT revalidation','inputs':locked})
    paras=jl(ROOT/'build/manifests/paragraphs.jsonl')
    sources={x['paragraph_id']:x for x in paras}
    covered_positions=set(); uses=[]
    for u,p,phrase,en,note in SPECS:
        aid=anchor(u,p); s=sources[aid]['zh_critical']
        candidates=[m.start() for m in re.finditer(re.escape(phrase),s) if not any((aid,k) in covered_positions for k in range(m.start(),m.end()))]
        assert candidates,(aid,phrase)
        start=candidates[0]
        covered=[m.start() for m in re.finditer('上仙',s) if start<=m.start()<start+len(phrase)]
        assert len(covered)==1
        covered_positions.add((aid,covered[0]))
        occurrence=1+sum(m.start()<covered[0] for m in re.finditer('上仙',s))
        item={'四品':'NOM-001694','八品':'NOM-002287','九品':'NOM-001695'}.get(phrase[:2])
        uses.append({'use_id':f'UI-{len(uses)+1:03d}','anchor':aid,'source_critical_sha256':sources[aid]['critical_sha256'],'source_phrase':phrase,'start_char':start,'end_char':start+len(phrase),'root_occurrence':occurrence,'root_zh':'上仙','selected_root':'High Immortal','item_id':item,'english':en,'voice_and_limit':note,'status':'proposed_for_C_A'})
    heads=jl(ROOT/'build/manifests/source-units.jsonl'); h=next(x for x in heads if x['source_unit_id']=='SU-000789')
    uses.append({'use_id':'UI-033','anchor':'SU-000789#heading','source_phrase':h['title_zh'],'source_heading':h['heading_critical'],'selected_root':'High Immortal','english':'High Immortal','item_id':None,'voice_and_limit':'章题不加品数；保原章号803和稳定SU编号。','status':'proposed_for_C_A'})
    linewrite('uses.jsonl',uses)
    write('uses.md','# 上仙品阶与承接称呼：全部命名回代\n\n完整字符锚及哈希见uses.jsonl。命名片段不授权省略句中其它信息。\n\n|编号／源锚|源片段|可消费英语片段|声源、条件与限度|\n|---|---|---|---|\n'+''.join(f"|{x['use_id']} / {x['anchor']}（{x.get('root_occurrence',1)}）|{x['source_phrase']}|{x['english']}|{x['voice_and_limit']}|\n" for x in uses))
    scoped={x['anchor'] for x in uses}; inv=[]
    for x in paras:
        s=x['zh_critical']
        if '上仙' not in s:continue
        u=int(x['source_unit_id'][3:]); p=x['ordinal']; aid=x['paragraph_id']
        if aid in scoped:
            disposition='covered_rank_or_continuing_address'; reason='命名片段逐次见uses.jsonl；含同词元语言说明。'
        elif (u,p) in FALSE:
            disposition='substring_not_shangxian'; reason='上／仙…跨词界或无上…整体；无本词品阶／敬称。'
        else:
            disposition='ordinary_honorific_original_package'; reason='保原包敬称责任，不由本品阶词根覆盖。'
        if (u,p)==(796,32):reason='受称者转青袍男子；奴符强制服从，无上仙品数断言；805P9另述其先前一品天仙。'
        if (u,p) in {(509,54),(509,61)}:reason='黄龙接口交bx/job-02；未读其未冻稿，不受本品阶选择覆盖。'
        inv.append({'anchor':aid,'critical_sha256':x['critical_sha256'],'substring_occurrences':s.count('上仙'),'disposition':disposition,'reason':reason})
    inv.append({'anchor':'SU-000789#heading','substring_occurrences':1,'disposition':'covered_heading','reason':'High Immortal；原第803章。'})
    linewrite('source-inventory.jsonl',inv)
    para_extra=[x for x in jl(ROOT/'build/manifests/paratext.jsonl') if '上仙' in x.get('zh_critical','')]
    assert not para_extra, 'Unexpected paratext hit needs human reading'
    assert [x['source_unit_id'] for x in heads if '上仙' in x['heading_critical']]==['SU-000789']
    fresh=[x['paragraph_id'] for x in paras if any(a<=x['ordinal']<=b for a,b in RANGES.get(int(x['source_unit_id'][3:]),[]))]
    jwrite('reading-scope.json',{'task_id':TASK,'new_continuous_reading_ranges':{f'SU-{u:06d}':v for u,v in RANGES.items()},'new_continuous_paragraph_count':len(fresh),'lexical_reading':'107 上仙 substring paragraphs displayed; later tail1125+ separately reread to repair output truncation; each disposition is in source-inventory. Other-word continuity inherited unless explicitly ranged.','heading':'SU-000789#heading','paratext':'zero hits mechanically; not a claim to reread all paratext','inherited_reading_ownership':[{'task_id':'01a11480-8300-72c0-8663-34fd066c3cb8','scope':'AC原族类阅读，不改署'},{'task_id':'01a1154b-068d-76c3-b8f9-0298ea83972b','scope':'AY完整族类签认、补读与覆盖'},{'task_id':'01a1148f-9ada-7e61-858b-cb220212e74a','scope':'AH仙阶14项与相关全词形、邻文'},{'task_id':'01a1154b-065c-7313-91c7-d8c2073b81ee','scope':'AY完整343包明确继承AH仙阶14项'},{'task_id':'01a1157b-60bf-7d20-864f-097978ad96f2','scope':'bh局部上仙／N2与全包意见的原接触限度'},{'task_id':'01a115c3-0f74-7f70-af99-79e0ecbfbb49','scope':'bs仙阶14项及敬称分域意见的原接触限度'}],'new_document_reading':'两完整包的有效上仙／品阶／声源段，相关N2及对应C意见；非本人全文重读106／343。','scope_counts':dict(Counter(x['disposition'] for x in inv))})
    changes=[]
    def delta(path,line,old,new,reason,action='replace_consumption_only'):
        text=(ROOT/path).read_text(encoding='utf-8-sig').splitlines()[line-1]
        assert text.count(old)==1,(path,line,old)
        changes.append({'delta_id':f'DUP-{len(changes)+1:03d}','path':path,'file_sha256':sha(ROOT/path),'line_1based':line,'old':old,'new':new,'occurrences_in_line':1,'action':action,'reason':reason})
    delta(AY+'naming-decisions-final.md',21,'789明列品级才 **Upper Immortal**','上仙品阶及789承接称呼用 **High Immortal**，先称头而不先填品数','统一族类最终覆盖条中的等级词根。')
    delta(AY+'species-production.md',19,'789题名Upper Immortal接本章品级义','789题名High Immortal接本章品级义','题名也覆盖。')
    delta(AY+'species-production.md',51,'不套八品Upper rank','不套eighth-grade High Immortal品阶','仅更新否定性等级引用；1498普通敬称原接口不变。')
    delta(AY+'species-production.md',57,'789老者明言上仙不只是尊称，据八品误/认身份而敬，用Upper Immortal（首次可rank标示）保制度而非凡人通称','789P18—19承王林所思叙述上仙不只是尊称；老者P16称呼、P21报八品，用High Immortal保阶名，首次称头不加品数或rank解释','修正说明中的声源和先后；不改源字。')
    delta(AY+'species-production.md',59,'ranked Upper Immortal','High Immortal品阶（fourth-/eighth-/ninth-grade）','768与780三品数接口同根，不造单独ranked词头。')
    for n,s in [(67,'fourth-grade High Immortal'),(79,'fourth-grade High Immortal'),(80,'eighth-grade High Immortal'),(81,'ninth-grade High Immortal'),(96,'High Immortal')]:
        delta(AH+'producer.md',n,s,s,'原主选／专业构件限度保留，由本P统一跨包消费。','retain_selected')
    delta(AH+'producer.md',80,'000789-P0016上仙短称`High Immortal`','000789-P0016上仙称头`High Immortal`，问句片段`High Immortal, what may we do for you?`','完整实际称呼保疑问口气与零品数。')
    delta(AH+'producer.md',94,'声音：High Immortal最短，Celestial Immortal较舒展，King/Lord短收束','声音：High Immortal相较Upper Immortal少一轻音节；Celestial Immortal较舒展，King/Lord短收束','缩限声音判断，不改后三中心。')
    delta(AH+'producer.md',94,'呼语是当场识别的短促惊呼，完整解释不得塞进呼语','报阶标签保持简短；789P16为恭敬问句，保High Immortal称头且不加品数，完整解释不得塞进称头','不能把全部上仙呼语套成惊叫。')
    # The other High Immortal tokens in line94 remain selected in the same finite line overlay.
    keep=[{'path':AH+'producer.md','line':94,'scope':'大小写、High Immortals复数与身体不死限制保留；仅用上两条精确说明覆盖。'},{'path':AH+'producer.md','line':156,'scope':'High Immortal Daoxu为域外敬称；不改。'},{'path':AH+'producer.md','line':157,'scope':'High Immortal Huanglong交bx；本P不改。'},{'path':AT+'producer.md','line':7,'scope':'AH172项继承链须一并消费本局部覆盖；不改AY继承史。'},{'path':AT+'producer.md','line':362,'scope':'仙阶14项沿原选择的有效承接现须链接本局部覆盖；无Upper/High文本新根。'},{'path':AC+'species-production.md','line':189,'scope':'原789—793判断无明确Upper/High值；连同AY的明确根由uses接续，非漏改。'},{'path':BH+'counter-review.md','line':58,'scope':'旧C对Upper的支持是锁定审史，不改成C曾审High。'},{'path':BH+'source-review.md','line':8,'scope':'旧C的Upper品级引用留历史，不能在新消费中继续输出旧根。'},{'path':BH+'reading-notes.md','scope':'Upper出现为旧C实际阅读记录，原样保留，不回写审史。'},{'path':BS+'counter-review.md','line':47,'scope':'旧C支持High属原锁判断；不能替代本跨包新C。'}]
    jwrite('duplicate-coverage.json',{'scope':'四个指定P目录的有效文学稿英文Upper Immortal/Upper rank/High Immortal重复及明确继承边；非全仓替换','application':'Only after distinct C and A: apply these exact spans to the governed consumption view. Never mutate these frozen source files or old C/A. Verify file hashes first.','changes':changes,'retained_or_outside':keep,'new_actual_use_responsibility':'uses.jsonl全部33片段优先；旧稿批次未逐句英译的同源用法不凭空编造old值。'})
    print(json.dumps({'built':True,'uses':len(uses),'inventory':len(inv),'fresh_continuous':len(fresh),'dispositions':dict(Counter(x['disposition'] for x in inv))},ensure_ascii=False))

def verify():
    checks=[]
    def ck(name,value,detail=None):checks.append({'check':name,'passed':bool(value),'detail':detail})
    first=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
    ck('own first thread.started',first=={'type':'thread.started','thread_id':TASK})
    locks=obj(JOB/'input-locks.json')
    for r in locks['inputs']:ck('input unchanged: '+r['path'],sha(ROOT/r['path'])==r['sha256'])
    snap=obj(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    ck('B571/D82B/F0CA fixed bindings',sha(ROOT/'build/zh-critical.txt')==B571 and sha(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')==D82B and snap['chinese_projection_sha256']==F0CA)
    paras={x['paragraph_id']:x for x in jl(ROOT/'build/manifests/paragraphs.jsonl')}
    uses=jl(JOB/'uses.jsonl'); inventory=jl(JOB/'source-inventory.jsonl')
    observed=set(); valid=True
    for x in uses:
        if x['anchor'].endswith('#heading'):continue
        p=paras[x['anchor']]; s=p['zh_critical']; span=s[x['start_char']:x['end_char']]
        valid &= span==x['source_phrase'] and x['source_critical_sha256']==p['critical_sha256']
        hit=[m.start() for m in re.finditer('上仙',s)][x['root_occurrence']-1]
        valid &= x['start_char']<=hit<x['end_char']
        observed.add((x['anchor'],x['root_occurrence']))
    ck('exact source spans and critical paragraph hashes',valid)
    expected={(x['anchor'],n) for x in inventory if x['disposition']=='covered_rank_or_continuing_address' for n in range(1,x['substring_occurrences']+1)}
    ck('every scoped occurrence once',observed==expected and len(observed)==len(uses)-1,{'actual_occurrences':len(observed),'scoped_paragraphs':len({a for a,n in observed})})
    ck('all substring hits inventoried',set(x['anchor'] for x in inventory if not x['anchor'].endswith('#heading'))=={a for a,p in paras.items() if '上仙' in p['zh_critical']})
    ck('numeric complete forms exact source coverage',{x['anchor'] for x in uses if x.get('item_id')}=={a for a,p in paras.items() if re.search('[一二三四五六七八九十]+品上仙',p['zh_critical'])})
    ck('numerical named IDs exactly 1694 1695 2287',{x['item_id'] for x in uses if x.get('item_id')}=={'NOM-001694','NOM-001695','NOM-002287'})
    ck('no grade introduced at first789 address',next(x['english'] for x in uses if x['anchor']==anchor(789,16))=='High Immortal, what may we do for you?')
    ck('all active use roots unique',all(x['selected_root']=='High Immortal' and 'Upper Immortal' not in x['english'] for x in uses))
    ck('separate796 and Huanglong honorifics excluded',not {anchor(796,32),anchor(509,54),anchor(509,61)} & {x['anchor'] for x in uses})
    coverage=obj(JOB/'duplicate-coverage.json'); overlays={}
    for d in coverage['changes']:
        p=ROOT/d['path']; lines=p.read_text(encoding='utf-8-sig').splitlines()
        ck(d['delta_id']+' exact old',sha(p)==d['file_sha256'] and lines[d['line_1based']-1].count(d['old'])==1)
        overlays.setdefault(d['path'],lines)
        if d['action']=='replace_consumption_only':
            n=d['line_1based']-1; overlays[d['path']][n]=overlays[d['path']][n].replace(d['old'],d['new'],1)
    ck('species effective English Upper removed from selected clauses',all('Upper Immortal' not in '\n'.join(lines) and 'Upper rank' not in '\n'.join(lines) for path,lines in overlays.items() if path.startswith(AY)))
    # A positive-inventory check: every actual Upper/High line in the four P directories must have a declared disposition.
    mapped={(x['path'],x['line_1based']) for x in coverage['changes']}|{(x['path'],x['line']) for x in coverage['retained_or_outside'] if 'line' in x}
    scanned=[]; unmapped=[]
    for folder in [AC,AY,AH,AT]:
        for f in (ROOT/folder).iterdir():
            if f.suffix not in {'.md','.json','.jsonl'} or f.name in {'result.md','request.json','stdout.jsonl'}:continue
            for n,s in enumerate(f.read_text(encoding='utf-8-sig').splitlines(),1):
                if re.search(r'Upper Immortal|High Immortal|Upper rank',s):
                    pair=(f.relative_to(ROOT).as_posix(),n);scanned.append(pair)
                    if pair not in mapped:unmapped.append(pair)
    ck('all four-P active duplicate lines have exact disposition',not unmapped,{'matched_lines':len(scanned),'unmapped':unmapped})
    ck('all output task role still P',locks['producer_task_id']==TASK)
    if (JOB/'handoff-locks.json').exists():
        frozen=obj(JOB/'handoff-locks.json')
        for r in frozen['outputs']:ck('frozen output '+r['path'],sha(ROOT/r['path'])==r['sha256'])
    return {'producer_task_id':TASK,'stage':'M3','accepted':False,'all_checks_pass':all(x['passed'] for x in checks),'checks':checks,'limits':'Finite hash/identity/anchor/coverage checks only. F0CA checked as snapshot binding, not recomputed PROJECT validation. Does not decide semantics, accept literature, or authorize installation.'}

def freeze():
    report=verify(); assert report['all_checks_pass'],report
    jwrite('qa.json',report)
    governed=['sources.md','uses.jsonl','uses.md','source-inventory.jsonl','duplicate-coverage.json','reading-scope.json','input-locks.json']
    jwrite('production-subject.json',{'producer_task_id':TASK,'role':'producer','stage':'M3','status':'completed_for_independent_bilingual_C_A','accepted':False,'input_manifest':record(REL+'/input-locks.json'),'governed_artifacts':[record(REL+'/'+s) for s in governed],'canonical_root':'High Immortal','scope_item_ids':['NOM-001694','NOM-001695','NOM-002287'],'cross_package_interface':'NOM-000025; only rank and explicitly listed continuing uses','limits':'Local actual-byte subject manifest; no formal governance receipt or future installed subject is signed.'})
    subject=sha(JOB/'production-subject.json')
    producer=(JOB/'producer.md').read_text(encoding='utf-8')
    assert not re.search(r'^subject_sha256:',producer,re.M)
    write('producer.md',producer+'\nsubject_sha256: '+subject+'\n\n此为本job production-subject.json的实际主体清单哈希；不预签尚未安装的正式M3 subject。主稿自身由handoff-locks.json另锁，避免自引用。\n')
    write('handoff.md',f'''# 局部P交接\n\n生产者 `{TASK}`，首条thread.started已核。M3，上仙品阶词根统一提案：**High Immortal**；四／八／九品分别 fourth-/eighth-/ninth-grade High Immortal。这是冻结P，不是C/A或accepted。\n\n阅读顺序：producer.md → uses.md／uses.jsonl → duplicate-coverage.json → sources.md → reading-scope.json → input-locks.json／qa.json。production-subject.json锁定以上文学主体；handoff-locks.json锁定本交接及实际输出字节。\n\nsubject_sha256: {subject}\n\n此哈希仅指本job实际production-subject.json，不冒作尚未安装的正式M3 payload。主任务注册正式收据时须依data/governance/schema.md绑定实际受控payload与案卷；本P未写收据、根表或旧史。\n\n本稿覆盖33处命名片段（30个正文段内32处、1题名），完整数品5次报阶／复述；108个字串导航记录各有处分。精确重复差分处理五处族类Upper值及称号保留／语气说明，保两包相同声源、品数与承接称呼。789P16原文是恭敬问句；最小回代High Immortal, what may we do for you?，不添八品或惊叫。\n\n796P32另受称者与黄龙、0080等普通敬称留原接口；bx未冻稿未读取。后三品阶中心、人物身份、源字与大天尊／云落未改。B571／D82B／F0CA完整锁见输入清单；有限QA全通过，不构成M3验收。\n\n须另真实双语C核本次锁定全文、每个命名片段和跨包差分，随后适格第三真实A明确处置。旧C支持各原构式的意见不得代替新C；通过后仅由主任务作有效消费覆盖，旧P/C/A保持不可改写。冻结即停；不派生，不试译，不进入M4。\n''')
    output_names=['producer.md']+governed+['production-subject.json','qa.json','package.py','handoff.md']
    jwrite('handoff-locks.json',{'producer_task_id':TASK,'identity_source':'own stdout.jsonl first thread.started.thread_id','role':'producer','stage':'M3','status':'frozen_completed_P_for_independent_bilingual_C_A','accepted':False,'input_manifest':record(REL+'/input-locks.json'),'subject_sha256':subject,'outputs':[record(REL+'/'+s) for s in output_names],'next':'Distinct real bilingual counter-reviewer, then eligible distinct adjudicator; main alone installs.','not_modified':'Root, immutable baseline, old drafts/reviews/locks, official tables/receipts, host-maintained files.','freeze_rule':'No changes after this lock. No self-hash; host-maintained files excluded.'})
    print(json.dumps({'frozen':True,'task_id':TASK,'subject_sha256':subject,'handoff_sha256':sha(JOB/'handoff-locks.json'),'outputs':len(output_names)},ensure_ascii=False))

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else '--check-only'
    if mode=='--build':build()
    elif mode=='--freeze':freeze()
    elif mode=='--check-only':
        r=verify(); print(json.dumps({'passed':r['all_checks_pass'],'checks':len(r['checks']),'failed':[x for x in r['checks'] if not x['passed']]},ensure_ascii=False,indent=2)); sys.exit(0 if r['all_checks_pass'] else 1)
    else:raise SystemExit('Use --build, --check-only, or --freeze')
