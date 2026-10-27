from inspect_inputs import *
names=['诛天','灭魂门','天一道教','元奎','四派','青木崖','青天门','天涯门','豸魔','岳魂','遁行派','天门道','青云宗','世界宗','松云','休生','毒魔宗','禁魔','火噬','火焰族','五行水族','塔族','仙族','吕家','刘家','李家','赵家','许家','孙家','千家','云家','公孙家','宋家','罗天长老团','朱雀圣族','朱雀一族','朱雀族','玄武一族','玄武族','白虎族','白虎一族','白虎灵族','青龙族','青龙一族','封命族','破灭宗','掌尊会','千姓家族','许、吕、刘','青龙、玄武、白虎']
mode=sys.argv[1] if len(sys.argv)>1 else ''
if mode=='headings':
    for l in (AY/'build/inputs/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines():
        p=json.loads(l)
        if any(n in p['heading_critical'] for n in names):print(p['source_unit_id']+'#heading',p['heading_critical'])
elif mode=='extra':
    old={r['anchor'] for r in rows(JOB/'surface-hits.tsv')}
    for p in paras():
        if any(n in p['zh_critical'] for n in names) and p['paragraph_id'] not in old:print(p['paragraph_id'],p['zh_critical'])
elif mode=='immortal':
    rr={r['anchor']:r for r in rows(AY/'use-map.tsv')}
    hits=[p for p in paras() if '仙族' in p['zh_critical']]
    missing=[p for p in hits if p['paragraph_id'] not in rr]
    print('Immortal candidate paragraphs',len(hits),'inherited',len(hits)-len(missing))
    for p in missing:print(p['paragraph_id'],p['zh_critical'])
