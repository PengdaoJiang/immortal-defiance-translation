"""Read-only extraction of the P-declared finite anchors; no novel discovery."""
import csv, json, pathlib, re, sys
ROOT = pathlib.Path('.')
P = ROOT / 'build/cli-construction/m3-organizations-additions-chinese-20261007-cd/job-01'
AY = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
def anchors(s):
    result=[]
    for m in re.finditer(r'(SU-\d{6})-P(\d{4})((?:(?:/|—)P\d{4})*)', s):
        u,n,tail=m.groups(); last=int(n); result.append(f'{u}-P{last:04}')
        for op,num in re.findall(r'(/|—)P(\d{4})',tail):
            n=int(num)
            result.extend(f'{u}-P{k:04}' for k in (range(last+1,n+1) if op=='—' else [n]))
            last=n
    return list(dict.fromkeys(result))
def rows():
    return list(csv.DictReader((P/'candidate-dispositions.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
def paragraphs():
    with (AY/'build/inputs/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        return {r['paragraph_id']:r for r in map(json.loads,f)}
if __name__=='__main__':
    rr=rows(); pp=paragraphs()
    lo,hi=map(int,sys.argv[1:3])
    for r in rr[lo:hi]:
        print('\n'+r['行键（仅本job）']+' '+r['表层或局部标签'])
        for a in anchors(r['稳定锚']):
            print(a,pp[a]['zh_critical'])
