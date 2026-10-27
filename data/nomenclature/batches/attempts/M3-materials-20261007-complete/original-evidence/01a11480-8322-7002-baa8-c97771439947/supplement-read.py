"""Reader-chosen recall and context only; no automatic literary classification."""
import json,pathlib,re,sys
J=pathlib.Path(__file__).resolve().parent
R=pathlib.Path('.')
ps=[json.loads(s) for s in (R/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
old={json.loads(s)['anchor'] for s in (J/'candidate-paragraphs.jsonl').read_text(encoding='utf-8').splitlines()}
patterns=['归元丹','树灵','古祖之血','古祖血','魂之血','道血','解魂','鸡血','金炎脉','望月骨','三尸','线虫草','紫月藤','化灵','次极品','阴寒露','雷枝','白色石块','白色沙石']
# Generic heads are examined in their actual continuing scenes, not globally assigned.
scenes={275:['金线','火线'],811:['金丹'],1507:['三滴','鲜血','红衣'],1508:['三滴','鲜血','红衣'],1189:['此物','骨髓','骨','髓'],1190:['髓'],1921:['光团','树灵'],1925:['此灵','树灵'],1926:['树灵'],1929:['树灵'],297:['虚脑','虚丹','三宝'],321:['此丹','丹药','结晶','晶化'],322:['次极品','血线'],1362:['石块','白石'],658:['矿脉'],659:['矿脉'],660:['矿脉'],661:['矿脉'],662:['骨','矿脉'],697:['骨','矿脉'],698:['骨','矿脉'],699:['骨','矿脉'],705:['骨','矿脉'],707:['骨'],1812:['仙果'],1133:['草','花','芝'],1147:['药材','丹方','引子','丹药']}
selected=[]
for p in ps:
    u=int(p['source_unit_id'].split('-')[-1]); t=p['zh_critical']
    hits=[s for s in patterns+scenes.get(u,[]) if s in t]
    if hits and p['paragraph_id'] not in old:selected.append(dict(n=len(selected)+1,anchor=p['paragraph_id'],text=t,triggers=sorted(set(hits))))
if sys.argv[1]=='prepare':
    (J/'supplement-paragraphs.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in selected),encoding='utf-8')
    print(len(selected),sum(len(x['text']) for x in selected))
else:
    a,b=map(int,sys.argv[1:]);
    for p in selected[a-1:b]:print('S'+str(p['n']),p['anchor'],','.join(p['triggers']), '\n'+p['text'])
