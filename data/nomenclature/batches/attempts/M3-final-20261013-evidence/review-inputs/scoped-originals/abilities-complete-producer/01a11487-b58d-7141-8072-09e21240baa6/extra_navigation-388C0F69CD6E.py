"""Locate additional surface strings in fixed critical text; never certify reading."""
import json, pathlib, sys
ROOT=pathlib.Path(r'.')
JOB=pathlib.Path(__file__).resolve().parent
FORMS={
'211':['极识'], '551':['生机烙印'], '708':['雷之规则','雷霆规则'],
'717':['因果之境'], '1060':['因果之本源'], '1061':['生死之本源'],
'1062':['闪电本源','本源闪电','雷霆之本源'],
'1076':['火本源','火焰之本源'], '1102':['灵念雷'], '1117':['血脉雷'],
'1150':['禁制之本源'], '1152':['虚本源','虚之源'], '1187':['水本源'],
'1504':['圣雷','不灭的雷霆'], '1734':['生死之境'],
'1736':['朱雀之火'], '1749':['第一次觉醒','首次觉醒'], '1757':['第二次觉醒','二次觉醒'],
'1760':['黄泉冰焰','黄泉炎','黄泉火'], '1831':['九地气'],
'1950':['九黎气','九黎雾'], '1951':['极炎血光'],
'2133':['癫狂意境'], '2135':['绝情之境'], '2260':['玄阳力'],
'2315':['天酝雷'], '2316':['地融雷'], '2317':['元化雷'],
'2318':['磁含雷'], '2319':['道意雷'], '2388':['雷霆权利','雷霆权力'],
'2398':['雷界力量'], '2432':['冰之规则'], '2463':['洪泽之沙','洪泽沙土','洪泽幻法'],
'2483':['火的规则'], '2499':['剑的规则'], '2546':['返古力量'],
'2551':['火之权利','火之权力'], '2574':['逆行者之术'], '2641':['古妖力'],
'2695':['金仙力量'], '2774':['大成火本源','大成的火本源'],
'2737':['奉天狼身'], '2962':['本命火'], '2996':['血的规则'],
'3024':['返古借祖'], '3026':['兽灵术'], '3039':['雷山'],
'3040':['封雷'], '3174':['古之庇佑'], '3214':['芥子虚化'],
'3230':['末之则'], '3249':['紫彩本源'], '3263':['音本源']}
def corpus():
    out=[]
    for name in ['paratext','paragraphs']:
        out.extend({'anchor':p['paragraph_id'],'text':p['zh_critical'],'source_line':p['source_line']} for p in (json.loads(l) for l in (ROOT/('build/manifests/'+name+'.jsonl')).read_text(encoding='utf-8-sig').splitlines()))
    out.extend({'anchor':p['source_unit_id']+'#heading','text':p['heading_critical'],'source_line':p['source_line_start']} for p in (json.loads(l) for l in (ROOT/'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines()))
    return sorted(out,key=lambda p:p['source_line'])
def main():
    old={p['anchor'] for p in (json.loads(l) for l in (JOB/'candidate-passages.jsonl').read_text(encoding='utf-8').splitlines())}
    if sys.argv[1].startswith('ellipsis'):
        old.update(p['anchor'] for p in map(json.loads,(JOB/'additional-passages.jsonl').read_text(encoding='utf-8').splitlines()))
        words=['本源','意境','因果','生死','轮回','地融','元化','道意','火种','本命','黄泉']
        rows=[dict(p,terms=[w for w in words if w in p['text']]) for p in corpus() if p['anchor'] not in old and any(w in p['text'] for w in words)]
        if sys.argv[1]=='ellipsis-index':
            (JOB/'ellipsis-passages.jsonl').write_text(''.join(json.dumps(dict(p,ellipsis_index=i),ensure_ascii=False)+'\n' for i,p in enumerate(rows,1)),encoding='utf-8')
            print(json.dumps({'paragraphs':len(rows),'characters':sum(len(p['text']) for p in rows)},ensure_ascii=False))
        else:
            a,b=map(int,sys.argv[2:4])
            for i,p in enumerate(rows[a-1:b],a):print('L'+str(i),p['anchor'],p['text'].strip())
        return
    rows=[]
    counts={}
    for p in corpus():
        matches={i:[s for s in ss if s in p['text']] for i,ss in FORMS.items() if any(s in p['text'] for s in ss)}
        if not matches:continue
        for ss in matches.values():
            for s in ss:counts[s]=counts.get(s,0)+1
        rows.append(dict(p,matches=matches,in_primary=p['anchor'] in old))
    new=[dict(p,extra_index=i) for i,p in enumerate([p for p in rows if not p['in_primary']],1)]
    if sys.argv[1]=='index':
        (JOB/'additional-passages.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in rows),encoding='utf-8')
        print(json.dumps({'counts':counts,'all':len(rows),'new':len(new),'characters':sum(len(p['text']) for p in new)},ensure_ascii=False))
    else:
        a,b=map(int,sys.argv[2:4])
        for p in new[a-1:b]: print('E'+str(p['extra_index']),p['anchor'],json.dumps(p['matches'],ensure_ascii=False),p['text'].strip())
if __name__=='__main__':main()
