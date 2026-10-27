"""Record the precise, already-displayed local context selections for this P."""
import pathlib,json
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
TASK='01a1154b-068d-76c3-b8f9-0298ea83972b'
selectors='124:49:60 193:1:9 275:1:6 319:65:75 332:1:12 343:6:15 382:42:51 469:38:46 506:1:7 798:32:39 841:35:42 213:38:49 512:28:36 526:1:15 619:45:62 701:1:7 735:1:5 739:1:5 764:1:8 832:10:16 1098:38:44 1181:1:12 1297:34:41 1574:25:31 1630:15:25 735:36:45 739:48:68 764:48:63 1181:35:47 726:25:30 1120:20:33 1120:56:61 340:1:8 343:1:5 1181:48:62 1041:42:51 923:1:10 957:1:12 1419:32:42 1421:1:13 1422:1:10 1956:45:59 923:18:34 957:13:30 1419:3:19 1419:43:51 1420:1:12'.split()
desired=set()
for sel in selectors:
    u,a,b=map(int,sel.split(':'))
    desired|={f'SU-{u:06}-P{n:04}' for n in range(a,b+1)}
rows=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines()]
# The second set was fully displayed by the four-term local conflict search.
terms=['冰仙','饕兽','尊天兽','暗古神']
actual=[r for r in rows if r['paragraph_id'] in desired or any(t in r['zh_critical'] for t in terms)]
p=JOB/'context-use-map.jsonl'
if p.exists():raise SystemExit('refuse overwrite')
p.write_text(''.join(json.dumps({'anchor':r['paragraph_id'],'critical_sha256':r['critical_sha256'],'producer_task_id':TASK,'judgment':'species-production.md / naming-decisions-final.md: local context and minimal Chinese conflicts'},ensure_ascii=False)+'\n' for r in actual),encoding='utf-8')
print('context anchors',len(actual))
