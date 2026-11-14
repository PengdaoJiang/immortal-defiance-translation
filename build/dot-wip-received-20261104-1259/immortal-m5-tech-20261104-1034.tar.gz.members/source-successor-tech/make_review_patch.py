from pathlib import Path
import difflib,hashlib,json
root=Path(__file__).resolve().parent
paths=['scripts/novel_pipeline.py','scripts/source_preserved_successor.py','tests/test_source_preserved_issue_delta.py','tests/test_source_successor_boundaries.py']
chunks=[];hashes={}
for name in paths:
 new=(root/'candidate'/name).read_bytes();oldpath=root/'original'/name;old=oldpath.read_bytes() if oldpath.exists() else b''
 chunks.extend(difflib.unified_diff(old.decode().splitlines(keepends=True),new.decode().splitlines(keepends=True),fromfile='a/'+name if old else '/dev/null',tofile='b/'+name))
 hashes[name]=hashlib.sha256(new).hexdigest().upper()
patch=''.join(chunks).encode();(root/'source-preserved-delta.patch').write_bytes(patch)
hashes['source-preserved-delta.patch']=hashlib.sha256(patch).hexdigest().upper()
(root/'candidate-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
print(json.dumps(hashes,indent=2));print('patch bytes:',len(patch))
