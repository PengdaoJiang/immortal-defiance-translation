from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = next(path for path in HERE.parents if (path / "project.json").is_file())

def ref(path):
    raw = path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))

direct = {}
for name in ("input-locks.json", "chinese-direct-inputs.json", "observer-direct-inputs.json"):
    for row in json.loads((HERE / name).read_bytes())["files"]:
        path = ROOT / row["path"]
        assert ref(path) == row
        direct[row["path"]] = row
# Preserve the first diagnostic's already-emitted input-locks bytes. The
# combined direct list is a new file, never an edit of that earlier result.
(HERE / "combined-input-locks.json").write_text(json.dumps(dict(schema_version=1,
    scope="direct bounded diagnostic references; signed complete manifests remain original references, not recursive copies",
    files=sorted(direct.values(), key=lambda row: row["path"])), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
files = [ref(path) for path in sorted(HERE.iterdir()) if path.is_file() and path.name != "output-locks.json"]
(HERE / "output-locks.json").write_text(json.dumps(dict(schema_version=1,
    scope="read-only component and exact observer-alias diagnostic only; not transaction success",
    files=files), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
for name in ("REPORT.md", "combined-input-locks.json", "output-locks.json"):
    print(json.dumps(ref(HERE / name)))
