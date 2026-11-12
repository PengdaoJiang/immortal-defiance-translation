"""Bounded synthetic review of candidate insertion; no project imports or source reads."""
import copy, hashlib, json, pathlib, re, textwrap
HERE=pathlib.Path(__file__).resolve().parent
REPO=HERE.parents[4]
patch=(HERE/'candidate.patch').read_text()
added=''.join(line[1:] for line in patch.splitlines(True) if line.startswith('+') and not line.startswith('+++'))
code=compile(textwrap.dedent(added),'<exact-candidate-insertion>','exec')
path='data/editorial/m6/v10/read-1580-1603-followup-extents-20261112/changes.json'
raw=(REPO/path).read_bytes(); rawsha=hashlib.sha256(raw).hexdigest()
assert len(raw)==21836 and rawsha=='d20f05e6dbf6467f4ecac4dc21db0d748a0501853a1f874b8fcf690b5994b281'
root=json.loads((REPO/path.replace('changes.json','output-locks.json')).read_text())
producer='/root/continue_m6_correction/produce_v10_1580_1603'
class Need:
 @staticmethod
 def need(value,message):
  if not value: raise ValueError(message)
b=Need()
base={'delta':json.loads(raw),'delta_path':path,'delta_row':{'bytes':len(raw),'sha256':rawsha},'producer':producer,'plock':root,'b':b}
results=[]
def run(name,mutate=None,accept=True):
 state=copy.deepcopy(base)
 if mutate: mutate(state)
 old=copy.deepcopy(state['delta']); oldobj=state['delta']
 try:
  exec(code,state)
  d=state['delta']
  b.need(d['producer_task_id']==state['producer'],'role mismatch')
  b.need(type(d['changes']) is list,'changes list')
  b.need(type(d['change_count']) is int and d['change_count']==len(d['changes']),'declared count')
 except (ValueError,KeyError,TypeError,AttributeError):
  assert not accept,name+' unexpectedly rejected';results.append({'test':name,'result':'expected rejection'});return
 assert accept,name+' unexpectedly accepted'
 if type(old) is list:
  assert d['changes'] is oldobj and d['changes']==old
  assert all(c['base_git_revision']==d['base_git_revision'] for c in d['changes'])
 else: assert d is oldobj and d==old
 results.append({'test':name,'result':'pass; original objects unchanged'})
run('exact original fifteen')
for key,value in [('delta_path','other/changes.json'),('producer','/root/other')]:
 run('wrong '+key,lambda s,k=key,v=value:s.update({k:v}),False)
for key,value in [('bytes',21835),('sha256','0'*64)]:
 run('wrong delta '+key,lambda s,k=key,v=value:s['delta_row'].update({k:v}),False)
for key,value in [('base_git_revision','0'*40),('candidate_en_changes',14)]:
 run('wrong P '+key,lambda s,k=key,v=value:s['plock'].update({k:v}),False)
run('fourteen-object array',lambda s:s.update(delta=s['delta'][:-1]),False)
run('sixteen-object array',lambda s:s['delta'].append(copy.deepcopy(s['delta'][0])),False)
run('ordinary object identity unchanged',lambda s:s.update(delta={'producer_task_id':producer,'change_count':15,'changes':s['delta']}))
# Existing authenticated-reader premise: changed original bytes cannot keep the pinned digest.
tampered=json.loads(raw);tampered[0]['after']+=' changed'
assert hashlib.sha256(json.dumps(tampered).encode()).hexdigest()!=rawsha
results.append({'test':'changed carrier bytes fail exact SHA identity','result':'pass'})
# Existing all-selection expression, unchanged by this patch.
regex=re.compile(r'/changes/(0|[1-9][0-9]*)\Z')
def selected(a):return len(a)==15 and all(type(p) is str and regex.fullmatch(p) for p in a) and {int(regex.fullmatch(p)[1]) for p in a}==set(range(15))
a=['/changes/'+str(i) for i in range(15)]
assert selected(a) and not selected(a[:-1]) and not selected(a[:-1]+[a[0]]) and not selected(['/'+str(i) for i in range(15)])
results.append({'test':'unchanged canonical all-selected guard rejects missing duplicate physical-only selectors','result':'pass'})
print(json.dumps({'scope':'candidate insertion plus selected existing predicates only; no prepare, QA, source read, target mutation or whole integration run','tests':results,'count':len(results)},indent=2))
