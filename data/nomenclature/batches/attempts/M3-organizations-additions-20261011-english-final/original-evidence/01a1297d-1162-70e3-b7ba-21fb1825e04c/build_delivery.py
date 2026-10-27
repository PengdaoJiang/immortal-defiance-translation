"""Read-only corpus locator and projection of this producer's explicit routing.
No identity, meaning, English choice, or acceptance is inferred by this script.
All outputs stay beside this script. Run without --freeze for reviewable QA.
"""
from inspect_inputs import *
from inspect_extra import names as discovery_names
from collections import Counter

TASK='01a1297d-1162-70e3-b7ba-21fb1825e04c'
def dump(name,obj): (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def tsv(name,data,fields=None):
    with (JOB/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(data[0]),delimiter='\t');w.writeheader();w.writerows(data)
def jsonl(name,data):
    (JOB/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data),encoding='utf-8')

# Human-authored paragraph domains, not automatically discovered identities.
BASE={
'诛天教':('R001','Heaven-Slaying Order'), '灭魂门':('R002','Soul-Extinguishing Order'),
'天一道教':('R003','Tianyidaojiao'),'元奎派':('R004','Yuankui School'),
'四派联盟':('R005','Alliance of Four Schools'),'四派':('R005','the four schools'),
'青木崖':('R006','Greenwood Cliff'),'青天门':('R007','Azure Sky Order'),
'天涯门':('R008',"Horizon's Edge Order"),'豸魔道':('R009','Zhimodao'),
'道法门':('R010','Order of Dao Arts'),'岳魂宗':('R011','Mountain Soul School'),
'遁行派':('R012','School of Hidden Passage'),'天门道':('R013',"Way of Heaven's Gate"),
'青云宗':('R014','Azure Cloud School'),'世界宗':('R015','World School'),
'松云道':('R016','Way of Pine and Cloud'),'休生门':('R017','Xiusheng Order'),
'毒魔宗':('R018','Poison Demon School'),'禁魔宗':('R019','Jinmo School'),
'火噬族':('R020','Huoshi Clan'),'火焰族':('R021','Flame Clan'),
'五行水族':('R022','Water Clan of the Five Elements'),'塔族':('R023','Tower Clan'),
'仙族':('R024','Immortal Clan'),'吕家':('R025','the Lü clan'),
'刘家':('R026','the Liu clan'),'李家':('R027','the Li clan'),
'赵家':('R028','the Zhao clan'),'许家':('R029','the Xu clan'),
'孙家':('R030','the Sun clan'),'千家':('R032','the Qian clan'),
'千姓家族':('R032','the Qian clan'),'云家':('R033','the Yun clan'),
'公孙家':('R034','the Gongsun clan'),'宋家':('R035','the Song clan'),
'罗天长老团':('R037','Luotian Council of Elders'),
'朱雀圣族':('R038','Sacred Vermilion Bird Clan'),'朱雀一族':('R038','Vermilion Bird Clan'),
'朱雀族':('R038','Vermilion Bird Clan'),'玄武一族':('R039','Black Tortoise Clan'),
'玄武族':('R039','Black Tortoise Clan'),'白虎族':('R040','White Tiger Clan'),
'白虎一族':('R040-U01','White Tiger clan'),'白虎灵族':('R040-U02','White Tiger spirit lineage'),
'青龙族':('R041','Azure Dragon Clan'),'青龙一族':('R041','Azure Dragon clan'),
'封命族':('R042','Fengming Clan'),'破灭宗':('R043','Pomie School'),
'掌尊会':('R044','Zhangzun Council'),
'许、吕、刘':('R025;R026','the Xu, Lü and Liu clans'),
'青龙、玄武、白虎':('R041;R039;R040','the Azure Dragon, Black Tortoise and White Tiger clans'),
}
HOLDS={'R004','R021','R036','R037','R042','R043','R044','R040-U01','R040-U02'}
def route(surface,p,start):
    key,en=BASE[surface]; a=p['paragraph_id']; unit=int(a.split('-')[1]); text=p['zh_critical']
    status='proposed-object-use'; note='Apply producer.md item and the complete anchor-specific construction in use-review.md; article/possessive is contextual, not a second name.'
    if key in HOLDS: status='bounded-use-no-new-object';note='Retain literal surface and Chinese A uncertainty; no automatic FORM or identity promotion. See use-review.md.'
    if surface=='四派' and text[start:start+4]=='四派联盟':
        return key,'nested-span-consumed-once','', 'Covered by the full 四派联盟 span; not a second output.'
    if surface=='四派' and unit in [130,217,294]:
        return 'X-local','excluded-other-four-schools','the four schools','130 Nandou division; 217 Huofen group; 294 accusation. Not R005.'
    if surface=='道法门' and unit in [141,1115]:
        return 'X-local','excluded-word-boundary','', 'Part of 魔道法门 / 修道法门; ordinary methods, not this named order.'
    if surface=='仙族' and unit!=1345:
        return 'E012','inherited-other-referent','', 'Inherit exact AY anchor judgment and original authors; not R024. No new 833/entire Xiangang merger.'
    if surface=='吕家' and unit in [770,1132]:
        return 'R025-local','bounded-homograph-not-attached','the Lü clan' if unit==770 else 'my Lü family','770 threat / 1132 Lü Yanfei ancestry. Do not attach to Donglin or create a new object.'
    if surface=='刘家' and unit==341:
        return 'X-local','excluded-place-word-boundary','', '刘家村 is a village name; no Liu clan object here.'
    if surface=='李家' and unit!=1480:
        return 'E021','excluded-other-family-or-household','', 'Existing Li Yuan family / southern Luotian / later Li clan or ordinary shop; inherit AY where present, not Xunling.'
    if surface=='赵家':
        if unit in [663,685]:key,en='R031','the Zhao clan'
        elif unit==1992:key,en,status,note='R036','the Zhao family','bounded-use-no-new-object','Xu Liguo boasts of stolen clothing; no city or clan identity supplied.'
        elif unit!=1480:return 'E021','excluded-other-family-or-household','', '675 village household; 761/762 western Luotian; 847 southern Luotian. Not R028/R031/R036.'
    if surface=='许家' and unit not in [646,666,667,670,671,672,695]:
        return 'E011','excluded-other-family-or-household','', 'Existing Donglin Xu records or 1413 childhood household; not R029. Keep existing two-ID boundary.'
    if surface=='孙家':
        if start>0 and text[start-1]=='公':return 'X-overlap','nested-other-surname','', '孙 inside compound surname 公孙; full 公孙家 consumes span.'
        if unit in [1480,1490]:return 'R030-local','bounded-homograph-not-attached','the Sun clan' if unit==1480 else 'the Sun family','1480 Pokong local family; 1490 mortal descendants of elderly woman. No automatic merge into Ranyun R030.'
    if surface=='公孙家' and unit==196:status='bounded-homograph-not-attached';note='Same-written Gongsun with hereditary treasure; not positive direct anchor for 866 object.'
    if surface=='宋家' and unit==2045:status='bounded-local-family-reference';en='her Song family';note='Local recollection by Jidu’s wife; do not promote a new named Blackstone branch or insert Song Tian into 1997.'
    if surface in ['朱雀一族','朱雀族'] and unit in [1195,1197]:status='bounded-earlier-clan-reference';note='Earlier clan/awakening account; usable name, no automatic new genealogical anchor or school identity.'
    if surface=='青龙一族':status='bounded-earlier-clan-reference';en='the ancient Azure Dragon clan';note='415 Yun Quezi’s account of Zhou Wutai’s blood and past aid; no automatic merge with 1391 lineage.'
    if surface=='青龙、玄武、白虎' and unit==1078:
        return 'E-four-schools','inherited-other-referent','the Sacred Schools of the Azure Dragon, Black Tortoise and White Tiger','Explicit 三圣宗; not R039–041 clans.'
    return key,status,en,note

def main():
    if '--verify' in sys.argv:
        hand=readj(JOB/'handoff-locks.json')
        for r in hand['outputs']: assert sha(JOB/r['path'])==r['sha256'],r['path']
        for r in readj(JOB/'input-locks.json')['inputs']:assert sha(ROOT/r['path'])==r['sha256'],r['path']
        print('READ-ONLY: frozen outputs and all exact inputs match; no literary acceptance claimed.')
        return
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen output: use --verify only.'
    assert json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())['thread_id']==TASK
    ps=paras(); byid={p['paragraph_id']:p for p in ps}; oldmap={r['anchor']:r for r in rows(AY/'use-map.tsv')}
    overrides=rows(JOB/'use-overrides.tsv'); override_map={r['anchor']:r for r in overrides}
    assert len(override_map)==len(overrides)
    for r in overrides:
        assert r['anchor'] in byid and r['english_construction'] and r['limits'],r
    # Mechanical index; nouns and editorial exclusions above are this P's supplied decisions.
    hits=[]
    for p in ps:
        for s in BASE:
            for m in re.finditer(re.escape(s),p['zh_critical']):
                k,st,en,n=route(s,p,m.start()); inh=oldmap.get(p['paragraph_id'],{})
                ov=override_map.get(p['paragraph_id'])
                hits.append({'anchor':p['paragraph_id'],'surface':s,'start':m.start(),'end':m.end(),'paragraph_sha256':p['critical_sha256'],'local_key':k,'disposition':st,'english_name_fragment':en,'construction_and_limits':'use-review.md; producer.md '+k,'anchor_specific_priority':('use-overrides.tsv#'+p['paragraph_id']) if ov else 'shared constructions in use-review.md','local_note':n,'inherited_reading_task_id':inh.get('chinese_reading_task_id',''),'inherited_judgment_ref':inh.get('literary_judgment_refs',''),'inherited_reference_base':AY.relative_to(ROOT).as_posix() if inh else '', 'new_english_producer_task_id':TASK})
    tsv('use-map.tsv',hits)
    # Explicit relational/short forms checked separately from contiguous name matches.
    supplements=[
        ('SU-001195-P0028','朱雀','R038','a clan that called itself the Vermilion Bird','Earlier clan self-name; does not settle co-reference with 1391.'),
        ('SU-001404-P0029','青龙、玄武、白虎三族','R041;R039;R040','the Azure Dragon, Black Tortoise and White Tiger clans','Must surely still exist: Wang Lin’s inference, not established surviving history.'),
        ('SU-001391-P0055','青龙、玄武、白虎','R041;R039;R040','the Azure Dragon, Black Tortoise and White Tiger clans','Shared clans head supplied by 他们三族 in the same utterance; alleged stolen arts.'),
        ('SU-001997-P0008','大天尊宋家一脉','R035','the Song lineage of the Great Heavenly Venerable','Full father-level expression consumes included 宋家 only once; branch is unnamed.'),
        ('SU-000667-P0058','千、幻两家','R032;E021','the Qian and Huan clans','Two surnames share 家; does not join the organizations.'),
    ]
    sp=[]
    for a,s,k,en,reason in supplements:
        p=byid[a]; assert s in p['zh_critical'];sp.append({'anchor':a,'surface':s,'local_key':k,'english_fragment':en,'limits':reason,'paragraph_sha256':p['critical_sha256']})
    tsv('supplemental-uses.tsv',sp)
    # Every source heading was searched; five candidate headings belong to existing objects.
    headers=[]
    units=[json.loads(l) for l in (AY/'build/inputs/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    for u in units:
        found=[s for s in BASE if s in u['heading_critical']]
        if found: headers.append({'anchor':u['source_unit_id']+'#heading','chinese':u['heading_critical'],'matched':';'.join(found),'disposition':'Existing Donglin Xu or other immortal body/title/place; not these additions. Naming only; no heading translation.'})
    tsv('heading-dispositions.tsv',headers)
    paratext=[json.loads(l) for l in (AY/'build/inputs/paratext.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    paratext_hits=[p['paragraph_id'] for p in paratext if any(s in p['zh_critical'] for s in BASE)]
    assert not paratext_hits,paratext_hits
    # Exact newly displayed paragraph sets, including the extra windows actually read.
    sets=[['四派'],['诛天教','灭魂门','天一道教','元奎派','青木崖','青天门','天涯门','豸魔道','道法门','岳魂宗','遁行派','天门道','青云宗','世界宗','松云道','休生门','毒魔宗','禁魔宗','火噬族','火焰族','五行水族','塔族','罗天长老团','封命族','破灭宗','掌尊会'],['吕家','刘家','李家','赵家','许家','孙家','千家','云家','公孙家','宋家'],['朱雀圣族','朱雀一族','朱雀族','玄武一族','玄武族','白虎族','白虎一族','白虎灵族','青龙族','青龙一族']]
    readids={p['paragraph_id'] for p in ps if any(s in p['zh_critical'] for group in sets for s in group)}
    original_hit_anchors={r['anchor'] for r in rows(JOB/'surface-hits.tsv')}
    for p in ps:
        if any(s in p['zh_critical'] for s in discovery_names) and p['paragraph_id'] not in original_hit_anchors:readids.add(p['paragraph_id'])
    windows=[(3,'SU-000083-P0005,SU-000221-P0086,SU-000972-P0011,SU-000973-P0017,SU-001071-P0044,SU-001345-P0019,SU-001345-P0026,SU-001358-P0015,SU-001472-P0028,SU-001480-P0044,SU-001997-P0008,SU-002045-P0053'),(5,'SU-001633-P0021,SU-001633-P0031,SU-001633-P0044,SU-001195-P0029,SU-001803-P0007,SU-000770-P0024,SU-001132-P0028,SU-000415-P0030'),(3,'SU-000647-P0017,SU-001512-P0022,SU-001498-P0018,SU-001499-P0042')]
    idx={p['paragraph_id']:i for i,p in enumerate(ps)}
    for radius,ss in windows:
        for a in ss.split(','):
            readids.update(p['paragraph_id'] for p in ps[max(0,idx[a]-radius):idx[a]+radius+1])
    readids.add('SU-000647-P0001')
    readids.update(['SU-001633-P0037','SU-001633-P0038'])
    jsonl('read-evidence.jsonl',[{'anchor':p['paragraph_id'],'paragraph_sha256':p['critical_sha256'],'source_line':p['source_line'],'reading_task_id':TASK,'mode':'direct displayed complete paragraph; surrounding windows where stated'} for p in ps if p['paragraph_id'] in readids])
    # Table extraction only, without inventing formal IDs or schema objects.
    choices=[]
    for line in (JOB/'producer.md').read_text(encoding='utf-8').splitlines():
        if re.match(r'^\|R\d{3}',line):
            c=line.split('|');k=c[1]; lhs=c[2]; render=lhs.split(' → ')[1]
            choices.append({'local_key':k,'chinese_scope':lhs.split(' → ')[0],'selected_rendering':render.split('；')[0],'scoped_variants':'Vermilion Bird Clan' if k=='R038' else '', 'comparison_six_tests_limits':c[3],'n2_keys':c[4],'scope_type':'additional-bounded-use' if '-U' in k else ('bounded-Chinese-interface-no-new-object' if k in HOLDS else 'adopted-Chinese-object'),'status':'proposed-for-independent-bilingual-C','producer_task_id':TASK})
    tsv('choices.tsv',choices)
    assert len(choices)==46 and len({r['local_key'] for r in choices})==46
    assert sum(c['scope_type']=='adopted-Chinese-object' for c in choices)==37
    for c in choices:
        assert all(label in c['comparison_six_tests_limits'] for label in ['义：','位：','声：','形：','域：','误：']),c['local_key']
        assert not re.search('[\u4e00-\u9fff]',c['selected_rendering']),c['local_key']
    expected={f'R{i:03}' for i in range(1,45)}|{'R040-U01','R040-U02'}
    assert {r['local_key'] for r in choices}==expected
    used={k for h in hits for k in h['local_key'].split(';')}
    assert expected<=used,expected-used
    inherited=[dict(r) for r in oldmap.values() if r['anchor'] in {h['anchor'] for h in hits}]
    tsv('inherited-use-map.tsv',inherited)
    # Verify all actual locked inputs again; do not rewrite prior or host-managed files.
    locked=readj(JOB/'input-locks.json');checked=[]
    for inp in locked['inputs']:
        actual=sha(ROOT/inp['path']);assert actual==inp['sha256'],inp['path'];checked.append(inp['path'])
    mismatches=[]
    for h in hits:
        p=byid[h['anchor']]
        assert hashlib.sha256(p['zh_critical'].encode('utf-8')).hexdigest().upper()==p['critical_sha256'],p['paragraph_id']
        if p['zh_critical'][h['start']:h['end']]!=h['surface']:mismatches.append(h['anchor'])
    assert not mismatches
    ownmissing=sorted({h['anchor'] for h in hits if h['disposition'].startswith(('proposed','bounded')) and h['anchor'] not in readids})
    assert not ownmissing,ownmissing
    assert all(r['anchor'] in readids for r in overrides)
    q={'producer_task_id':TASK,'status':'local mechanical QA only; not independent literary review or M3 acceptance','input_files_verified':len(checked),'choices':len(choices),'chinese_adopted_objects':37,'bounded_chinese_interfaces':7,'R040_additional_uses':2,'candidate_spans':len(hits),'candidate_paragraphs':len({h['anchor'] for h in hits}),'directly_read_unique_paragraphs':len(readids),'inherited_reference_paragraphs':len(inherited),'heading_candidates':len(headers),'dispositions':dict(Counter(h['disposition'] for h in hits)),'checks':{'identity_from_first_thread_started':True,'44_plus_2_local_keys_unique':True,'all_local_keys_have_actual_uses':True,'literal_offsets_hashes_match':True,'all_proposed_or_bounded_uses_directly_read':True,'locked_input_bytes_unchanged':True},'limits':['No PROJECT acceptance check or formal table assembly attempted.','Programme only projects the producer-supplied routing above; no literary decisions from hit counts.','Read-only QA does not certify all exclusions reread or absence of unknown naming forms.','Source hashes remain B571/F6E3, 4D6960 and D82B; uninstalled source repairs are not consumed.']}
    q.update({'anchor_specific_constructions':len(overrides),'supplemental_name_spans':len(sp),'paratext_candidates':len(paratext_hits)})
    q['checks'].update({'six_literary_test_sections_present_each_choice':True,'selected_renderings_English_only':True,'override_anchors_directly_read':True,'paragraph_content_sha256_recomputed':True,'cross_package_A_input_hashes_match_actual_frozen_outputs':'verified by bind_interfaces.py'})
    dump('qa.json',q)
    if '--freeze' in sys.argv:
        files=['producer.md','n2-sources.md','use-review.md','choices.tsv','use-map.tsv','supplemental-uses.tsv','heading-dispositions.tsv','read-evidence.jsonl','inherited-use-map.tsv','input-locks.json','qa.json','surface-hits.tsv','inspect_inputs.py','inspect_extra.py','build_delivery.py','bind_interfaces.py','use-overrides.tsv']
        outputs=[{'path':p,'sha256':sha(JOB/p),'bytes':(JOB/p).stat().st_size} for p in files]
        dump('handoff-locks.json',{'producer_task_id':TASK,'identity_source':'stdout.jsonl first thread.started','stage':'M3 N2–N4 literary producer','status':'frozen-proposed-for-independent-bilingual-counter-review','date':'2026-10-11','scope':{'adopted_chinese_objects':37,'bounded_chinese_interfaces':7,'separate_R040_uses':2,'not_46_new_objects':True},'input_manifest':{'path':'input-locks.json','sha256':sha(JOB/'input-locks.json')},'outputs':outputs,'next_required':'Distinct real bilingual C on this exact locked output, then a distinct eligible A; main task alone may merge. No M4/TP5 or translation authorized.','formal_ids_allocated':False,'formal_tables_modified':False,'accepted':False})
    print(json.dumps(q,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
