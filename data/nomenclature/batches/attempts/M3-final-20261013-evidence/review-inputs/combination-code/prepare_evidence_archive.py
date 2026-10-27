"""Copy exact locked literary evidence to candidate formal-target paths, never install it."""
import json
import shutil
from pathlib import Path
from prepare_use_association import sha, js, rel, save, verify

ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).resolve().parent
FS=ROOT/'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination'
V2=ROOT/'build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output-final'
OUT=WORK/'evidence-archive-v1'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
LOCKS=[(FS/'output-locks.json','A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911'),(V2/'output-locks.json','E56B1D733DE9950AB2EE10BA929390CF499A7577C26AB60CCE30737CF9AD1125'),(ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-candidate-check-20261013/output-locks.json','C66457B858766C699A7A9F31366FA0B8D931226B557B2165BE97F855195EE0C8'),(ROOT/'build/native-construction/m3-p-species-artifacts-20261013/final-candidate-check-20261013/output-locks.json','696DF73C15CCDE6D8B1327525AFD0B875B9BD2005F393EB5B1EE7CC5AD38B120')]

def main():
    assert not OUT.exists()
    verified=[verify(p,h) for p,h in LOCKS]
    install=OUT/'installation-root'/TARGET
    catalogue=[];seen={};unresolved=[]
    def add(source,digest,dest_suffix,role):
        assert sha(source)==digest,(source,digest)
        target=install/dest_suffix
        if target in seen:assert seen[target]==digest;return
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
        assert sha(target)==digest
        seen[target]=digest
        catalogue.append({'original_path':rel(source),'sha256':digest,'bytes':source.stat().st_size,'candidate_local_path':rel(target),'formal_target_path':TARGET+'/'+str(dest_suffix).replace('\\','/'),'role':role,'installed':False})
    for lock,report in zip(LOCKS,verified):
        add(lock[0],lock[1],Path('control')/rel(lock[0]),'original output lock')
        for row in report['files']:
            src=ROOT/row['path']
            # Keep full source packages/precedence and frozen P evidence, not duplicate candidate tables.
            if src.is_relative_to(FS):
                relative=src.relative_to(FS)
                if relative.parts[0] not in {'evidence','packages','provenance'}:continue
            elif src.is_relative_to(V2):
                relative=src.relative_to(V2)
                if not ('evidence-culture' in relative.parts or 'evidence-species' in relative.parts):continue
            add(src,row['sha256'],Path('original-files')/rel(src),'byte-identical locked inherited literary evidence')
    # Explicit current P input locks provide exact original build P/C records beyond shared archives.
    roots=[ROOT/'build/native-construction/m3-p-culture-techniques-20261013',ROOT/'build/native-construction/m3-p-species-artifacts-20261013']
    for parent in roots:
        for sub in ('input-locks.json','strategy-supplement-20261013/input-locks.json','final-candidate-check-20261013/input-locks.json'):
            p=parent/sub
            if not p.is_file():continue
            doc=js(p)
            records=doc.get('files',doc.get('inputs',[]))
            for r in records:
                raw=r.get('path',r.get('source_path',''));digest=r.get('sha256',r.get('source_sha256',''))
                if not raw or not digest:continue
                src=ROOT/raw
                if not raw.startswith('build/'):continue
                if not src.is_file() or sha(src)!=digest:
                    unresolved.append({'input_manifest':rel(p),'source_path':raw,'expected_sha256':digest,'note':'historical path drift/not available; preserved source lock, do not substitute new bytes'})
                    continue
                if src.name in {'output-locks.json','input-locks.json'}:role='original locked dependency manifest'
                else:role='exact P-declared historical build dependency; original authorship preserved'
                add(src,digest,Path('original-files')/raw,role)
    save(install/'archive-index.json',{'status':'candidate archive for root controlled installation; no acceptance','mechanical_task_id':'/root/m3_final_combination_astra','files':catalogue,'unresolved_historical_paths':unresolved,'original_frozen_references_are_not_rewritten':True})
    save(OUT/'input-locks.json',{'locks':verified,'script_sha256':sha(Path(__file__))})
    save(OUT/'output-locks.json',{'status':'candidate archive, not installed','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
    print(json.dumps({'output':rel(OUT),'output_lock_sha256':sha(OUT/'output-locks.json'),'archived_files':len(catalogue),'unresolved_historical_paths':unresolved},ensure_ascii=False))
if __name__=='__main__':main()
