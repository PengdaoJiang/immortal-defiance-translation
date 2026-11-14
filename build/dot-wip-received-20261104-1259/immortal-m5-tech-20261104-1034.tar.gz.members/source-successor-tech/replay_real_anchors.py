"""Read real source anchors into a NON-INSTALLABLE in-memory test fixture.

No receipt or formal source decision is created. The words, source identities
and full alignment rows are real; added issue IDs and prose are test-only.
"""
from pathlib import Path
import csv
import io
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "candidate"))
from scripts import novel_pipeline as p


def tsv(header, records):
    return ("\t".join(header) + "\n" + "".join(
        "\t".join(row[key] for key in header) + "\n" for row in records)).encode()


root = Path(sys.argv[1]).resolve(strict=True)
before = {name: (root / name).read_bytes() for name in p.M1_ALIGNMENT_INPUT_PATHS}
source = {"baseline": (root / "仙逆.txt").read_bytes(),
          "critical": (root / "data/source/history/zh-critical-B180D6461297.txt").read_bytes(),
          "paragraphs": (root / "data/source/history/paragraphs-BFB1F7BD9B4C.jsonl").read_bytes(),
          "source_units": (root / "data/source/history/source-units-8E0A7047DCB2.jsonl").read_bytes()}
selected = [("SU-002073-P0029", 126563, "犯人", 61, 63),
            ("SU-002073-P0034", 126568, "一切未知", 40, 44),
            ("SU-002074-P0001", 126601, "凄后", 53, 55)]
needed = {row[0] for row in selected}
paragraphs = {}
for line in source["paragraphs"].decode().splitlines():
    row = json.loads(line)
    if row["paragraph_id"] in needed:
        paragraphs[row["paragraph_id"]] = row
issues, links, anchors = [], [], []
for pid, line, observed, start, end in selected:
    sid = pid.rsplit("-P", 1)[0]
    issue_id = "ISSUE-TEST-" + pid
    issues.append(dict(zip(p.ISSUE_HEADER, [issue_id, "high", "interpretive", "accepted", str(line),
        observed, "TEST ONLY: retained-source delta fixture, not a literary decision.", "high",
        "TEST ONLY: exact source-byte comparison.", "Not installable; no real ID allocated or receipt issued."])))
    links.append(dict(zip(p.ISSUE_SCOPE_HEADER,
        [issue_id, sid, "unresolved-source-condition", "TEST ONLY: no hold is released."])))
    anchors.append(dict(issue_id=issue_id, paragraph_id=pid, source_line=line, start=start, end=end,
                        observed=observed, paragraph_sha256=paragraphs[pid]["critical_sha256"]))
after = dict(before)
for name, header, records in (("data/editorial/issues.tsv", p.ISSUE_HEADER, issues),
                              ("data/editorial/issue-scopes.tsv", p.ISSUE_SCOPE_HEADER, links)):
    after[name] += tsv(header, records).split(b"\n", 1)[1]
prior = (root / "data/alignment/zh-review.tsv").read_bytes()
alignment = list(csv.DictReader(io.StringIO(prior.decode()), delimiter="\t"))
notes = {sid: "TEST ONLY: retained-source disposition for mechanical replay; not an accepted source result."
         for sid in {row["scope_id"] for row in links}}
for row in alignment:
    sid = row["scope_id"]
    if sid in notes:
        row.update(review_status="unresolvable", notes=notes[sid],
                   issue_ids=";".join(link["issue_id"] for link in links if link["scope_id"] == sid))
result = p._source_preserved_issue_delta(before, after,
    dict(schema_version=1, source_sha256s={key: p.sha256_bytes(raw) for key, raw in source.items()},
         issues=issues, issue_scopes=links, anchors=anchors, scope_notes=notes),
    before_source=source, after_source=source, before_alignment=prior,
    after_alignment=tsv(p.CHINESE_REVIEW_HEADER, alignment),
    batch_scope_ids=[f"SU-{number:06d}" for number in range(2064, 2076)])
print(json.dumps({"fixture": "NON-INSTALLABLE; test-only issue IDs and prose; no receipts",
                  "comparison": result, "anchors": anchors,
                  "source_sha256s": {key: p.sha256_bytes(raw) for key, raw in source.items()},
                  "alignment_rows_checked": len(alignment)}, ensure_ascii=False, indent=2))
