"""Local navigation/hash accounting only; never writes the formal repository.

Choices come from the producer's already-read explicit literary sections.
This script does not decide meanings, accept outputs or certify reading.
"""
import csv, json, re, pathlib, sys, hashlib
from resume_scope import ROOT, JOB, OLD, js, sha, corpus
BZ=ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-04'
CL=ROOT/'build/cli-construction/m3-other-local-rework-20261007-cl/job-01'
PID='01a11670-4c74-7da1-9579-3be75e0a4013'

def rel(p): return p.relative_to(ROOT).as_posix()
def save(name,obj):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen: do not mutate'
    (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def record(p): return {'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size}
def lines(p): return p.read_text(encoding='utf-8-sig').splitlines()

if __name__=='__main__':
    assert sys.argv[1]=='build'
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen: do not mutate'
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert identity=={'type':'thread.started','thread_id':PID}
    scope=js(OLD/'scope-inputs.json'); scopeids={x['item_id'] for x in scope['items']}
    selected={}
    for job in [OLD,BZ,JOB]:
        ls=lines(job/'producer.md'); heads=[i for i,t in enumerate(ls,1) if t.startswith('#')]
        for n,t in enumerate(ls,1):
            m=re.match(r'^\|\s*(NOM-\d{6})\b',t)
            if job==OLD and n in (27,41,45,51): m=re.search(r'NOM-\d{6}',t)
            if not m: continue
            item=m.group(1) if m.lastindex else m.group(0)
            assert item in scopeids
            h=max(i for i in heads if i<=n); end=min([i-1 for i in heads if i>n]+[len(ls)])
            selected[item]={'source_path':rel(job/'producer.md'),'source_line':n,'section_start':h,'section_end':end,'choice_text':t}
    assert set(selected)==scopeids and len(selected)==206
    bl_use={23:'25–28',37:'29–60',55:'61–90',79:'91–127',109:'128–136',142:'137–146',174:'147–155',206:'156–164',230:'165–171',261:'172–179',281:'180–185',312:'186–197',328:'5–18',363:'206–end'}
    bz_use={12:'5–70; BL:19–24,198–205',33:'71–203',54:'204–243',69:'244–358',87:'359–411'}
    current=lines(JOB/'producer.md')
    def point(needle):return next(i for i,t in enumerate(current,1) if t.startswith(needle))
    overrides={}
    groups=[([221,604],'**221'),([210],'**210'),([94,141,136,536,2010],'**古魔'),([209,319],'**209'),([197,420,394,93,105],'**197'),([511],'**511'),([1073,3229],'**1073'),([20,62,409],'**020'),([2717,2274,2138,595],'对应旧表')]
    for nums,needle in groups:
        for num in nums: overrides[f'NOM-{num:06}']=f'{rel(JOB/"producer.md")}:{point(needle)}'
    assert set(overrides)<=scopeids
    rows=[]
    for position,item in enumerate(scope['items']):
        sid=item['item_id']; d=selected[sid]; source=ROOT/d['source_path']; job=source.parent
        use=bl_use.get(d['section_start']) if job==OLD else bz_use.get(d['section_start']) if job==BZ else 'full; plus BZ:412–end'
        assert use, (sid,d)
        d=dict(d,item_id=sid,zh_form=item['zh_form'],chinese_input=f'{rel(OLD/"scope-inputs.json")}#/items/{position}',source_anchor=item['context_anchor'],use_locator=f'{rel(job/"use-decisions.md")}:{use}',n2_locator=f'{rel(job/"n2-sources.md")}; current n2-sources.md; inherited source levels mandatory',current_override=overrides.get(sid,''),current_usage='use-decisions.md; forms.md if listed; producer.md precedence applies',literal_navigation=f'{rel(OLD/"literal-navigation.json")}#/{sid}',combination_rule='choice_text is the locked BASE, not a standalone final rendering; apply current_override and current_usage; retain all unmodified restrictions and the full source section')
        rows.append(d)
    with (JOB/'item-index.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
    locks=js(BZ/'input-locks.json'); inputs={}
    for x in locks['inherited_input_observation']+locks['inherited_outputs']:
        p=ROOT/x['path']; assert sha(p)==x['sha256'],x['path']; inputs[x['path']]=record(p)
    for p in [BZ/n for n in ['producer.md','use-decisions.md','n2-sources.md','input-locks.json','request.json','inherited-reading-spec.json','new-reading-spec.json','inherited-read-anchors.json','new-read-anchors.json','dao-read-anchors.json','residual_scope.py','resume_scope.py','stdout.jsonl']]+[CL/'handoff-locks.json',CL/'producer.md',ROOT/'data/cli-construction/m3-cultural-concepts-complete-producer-20261007.txt',ROOT/'scripts/novel_pipeline.py',JOB/'request.json',JOB/'prompt.txt']:
        inputs[rel(p)]=record(p)
    assert sha(CL/'handoff-locks.json')=='E12D9AE751AF5FE71C5E9FE3D252E8E5A2AE997B110EE5F3EFBDFE6C39D220E9'
    expected={'producer.md':'16596B0CB965E5DC203183CBB178064FB729C4FE20CE4A480D69A80D00E2AAD9','use-decisions.md':'9FD09E47B3944C5E8ADE80B95B073A8CD84864362771A6B4E5F3D1D146DADC9D','n2-sources.md':'1239E1F9BAE95F61368465C6120F9B900F732B940EA107D4E6532FD2AEC714AD','input-locks.json':'C9E2A397F44784E5DA35E08E2D5285F08AC7B82BA5006B602D07DC0655AD2BBA','request.json':'FF58ACC9DC37B03B0E6E2AC754727434893694D10294E17FB563436CBDE60719'}
    for n,h in expected.items():assert sha(BZ/n)==h
    save('input-locks.json',{'producer_task_id':PID,'identity_evidence':identity,'identity_source':'host stdout.jsonl first thread.started only; not owner or inherited environment','inputs':list(inputs.values()),'old_status':'both previous cultural producers timed out without handoff; unchanged','old_stdout_read_scope':'BZ final100 event navigation, narrowed to completed events281–299 for actual stop; not whole log reading','new_cl_read_scope':'handoff, producer R4 and associated bounded lines only; no whole-package acceptance','chinese_projection_sha256':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C','source_fixes_installed':False})
    active=list(csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    assert scopeids=={x['item_id'] for x in active if x['kind']=='cultural-concept' and x['research_status']!='deprecated'}
    fs=list(csv.DictReader((ROOT/'data/nomenclature/forms.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    expected_forms={x['form_id'] for x in fs if x['item_id'] in scopeids}
    actual_forms=set(re.findall(r'FORM-\d{6}',(JOB/'forms.md').read_text(encoding='utf-8')))
    assert len(expected_forms)==12 and actual_forms==expected_forms
    anchors={p['anchor'] for p in corpus()}
    for x in scope['items']+scope['forms']:assert x['context_anchor'] in anchors
    for d in rows:assert lines(ROOT/d['source_path'])[d['source_line']-1]==d['choice_text']
    snap=js(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C' in json.dumps(snap)
    # Reproduce navigation only after the prose declares actual completed work.
    import runpy
    prior_argv=sys.argv[:]; sys.argv=['residual_scope.py','spec-only']
    nav=runpy.run_path(str(JOB/'residual_scope.py'));sys.argv=prior_argv
    dao=nav['hits']('道')[0];reuse=nav['reuse'];cc=nav['c']
    assert len(dao)==2631
    base=reuse|{p['anchor'] for p in dao}
    risk=r'霸道|融道|(?:这|那|此|其|何|多|少|各|每|一|二|三|四|五|六|七|八|九|十|万|亿|数|几|两)道(?=[，。！？：:”])'
    short=r'第二神|元神之阳|残神|原神|回轮天道|因与果|因和果|有因有果|金木水火土|金、木、水、火、土|火元(?!力)|阴寒气|仙灵气'
    narrow=r'古神虚|古神之虚|入魔杀道|祭祀令牌'
    def query(q,skip):return [p['anchor'] for p in cc if re.search(q,p['text']) and p['anchor'] not in skip]
    full={'dao_tail': [p['anchor'] for p in dao[1535:] if p['anchor'] not in reuse], 'mask_risk':query(risk,base),'short_forms':query(short,base),'narrow_full':query(narrow,set())}
    oldmask=nav['patterns']['道'];nav['patterns']['道']=oldmask.replace(r'|道[：:]','')
    full['colon']=[p['anchor'] for p in nav['hits']('道')[0] if p['anchor'] not in base]
    nav['patterns']['道']=oldmask
    assert [len(full[k]) for k in ['mask_risk','short_forms','narrow_full','colon']]==[289,47,55,30]
    windows={'xu':[p['anchor'] for p in nav['hits']('虚')[0] if p['anchor'] not in reuse],'jin_bare':query(r'禁(?!制|术|幡|法|锢|止|地|不起|不住|忌|固|区|闭|令)',base)}
    assert len(windows['xu'])==247 and len(windows['jin_bare'])==330
    centers=['SU-000593-P0009','SU-000621-P0026','SU-000636-P0007','SU-001434-P0045','SU-001300-P0050','SU-000222-P0036','SU-000433-P0030','SU-000540-P0050','SU-002011-P0019']
    ni={j for i,p in enumerate(cc) if p['anchor'] in centers for j in range(i-1,i+2)}
    spans=[(735,14,28),(1300,30,43),(631,15,51),(631,55,57),(628,15,17),(636,4,11)]
    for unit,start,end in spans:
        ni.update(i for i,p in enumerate(cc) if p['anchor'].startswith(f'SU-{unit:06}-P') and start<=int(p['anchor'].split('-P')[1])<=end)
    full['necessary_neighbors']=[cc[i]['anchor'] for i in sorted(ni)]
    save('reading-navigation.json',{'reader_task_id':PID,'nature':'navigation reproduced after explicit human-readable P judgments; not a machine reading certificate','source_binding':'input-locks.json','inherited_sources':{'BL':rel(OLD/'use-decisions.md'),'BZ':rel(BZ/'use-decisions.md'),'dao_BZ_valid_stop':'0–1534; last displayed un-reused SU-001206-P0011; completed events287/288; later displays not inherited as judgment'},'dao_stable_navigation':[p['anchor'] for p in dao],'current_complete_paragraph_navigation':full,'current_window_only_navigation':windows,'patterns':{'risk':risk,'short':short,'narrow':narrow},'overlap_policy':'Do not sum groups as unique reading. Inherited/new maps are navigation and retain original responsibility; readable dossiers control.'})
    save('qa.json',{'producer_task_id':PID,'mechanical_only':True,'active_items':206,'registered_forms':12,'choice_rows':len(rows),'distinct_items':len(scopeids),'all_input_bytes_unchanged':True,'scope_and_form_anchors_exist':True,'choice_text_equals_locked_source_line':True,'snapshot_projection_matches_declared':True,'canonical_projection_recomputed':False,'formal_pipeline_install_or_acceptance_run':False,'method':'existing manifests and source scope; no generated critical-text transformation; local accounting only','limitations':'literary completion is explicitly signed in producer.md, not inferred by this script; no C/A or PROJECT acceptance'})
    print(json.dumps({'items':len(rows),'forms':len(actual_forms),'inputs':len(inputs),'qa':'passed limited checks'},ensure_ascii=False))
