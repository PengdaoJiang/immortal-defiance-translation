from review_tools import *
PAR=resolve('build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
ps={x['paragraph_id']:x for x in map(json.loads,PAR.read_text('utf-8-sig').splitlines())}
windows={
 'conflicts':[(152,49,54),(186,42,46),(722,24,30),(1136,38,44),(1812,1,6),(1126,9,21)],
 'speech':[(390,47,49),(1078,15,17),(1160,4,6),(1248,10,12),(1915,55,58),(1251,1,5),(1594,33,36)],
 'song':[(1998,8,9),(2010,15,15),(2034,36,37),(2035,37,38),(2036,11,13),(2043,44,44),(2044,1,1),(2045,49,49)],
}
if __name__=='__main__':
 for ch,lo,hi in windows[sys.argv[1]]:
  for n in range(lo,hi+1):
   k=f'SU-{ch:06d}-P{n:04d}'
   if k in ps:print(k,ps[k]['zh_critical'])
