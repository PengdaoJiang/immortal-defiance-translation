from recovery_audit import *
pkg=sys.argv[1];d=obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+pkg+'.final-20261013.producer.json'); cache={}; rows=[]
for r in d['item_records']:
    ch=r['effective_inherited_literary_chain'];p,loc=ch['selection_locator'].rsplit(':',1)
    if p not in cache:cache[p]=read(p).splitlines()
    n=int(loc);text=cache[p][n-1];q=r['exact_current_projection']; main=q['selection']['english_main']; owner=q['promotion']['owner_rows'][0]
    rows.append(f"{r['item_id']} {q['item']['zh_form']} | current: {main} | {q['selection']['rendering_id']} | {q['rendering_candidates'][[x['rendering_id'] for x in q['rendering_candidates']].index(q['selection']['rendering_id'])]['strategy']} | owner {q['promotion']['owner_id']}: {owner.get('en_preferred')}\nsource {p}:{n}\n{text}\n")
view=OUT/('source-rows-'+pkg+'.md');view.write_text('\n'.join(rows),encoding='utf-8');print(pkg,'chars',len(view.read_text(encoding='utf-8')),'sourcefiles',[(p,len(v)) for p,v in cache.items()]);finish()
