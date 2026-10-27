import csv, json, hashlib, pathlib, sys
R = pathlib.Path('.')
J = pathlib.Path(__file__).resolve().parent
B = R/'build/cli-construction/m2-d9a4-seven-fixes-producer-20261011-ew/job-01/build'
N = B/'candidate-root'
O = R/'build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-01/build/candidate-root'
D = R/'data/nomenclature/discovery'
def read(p): return pathlib.Path(p).read_text(encoding='utf-8-sig')
def js(p): return json.loads(read(p))
def jl(p): return [json.loads(x) for x in read(p).splitlines() if x.strip()]
def tab(p): return list(csv.DictReader(read(p).splitlines(),delimiter='\t'))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest().upper()
def digest(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()
def out(v): print(json.dumps(v,ensure_ascii=False,indent=2))
A = js(D/'m2-d9a4-chinese-successor-20261011.adjudication.json')
C = js(D/'m2-d9a4-chinese-successor-20261011.counter-review.json')
P = js(D/'m2-d9a4-seven-fixes-20261011.producer.json')
S = js(N/'nomenclature/input-dispositions.json')
if __name__ == '__main__':
    exec(sys.argv[1])
