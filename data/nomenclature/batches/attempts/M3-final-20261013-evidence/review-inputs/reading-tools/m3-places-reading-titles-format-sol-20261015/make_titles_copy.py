"""Create the invocation-local minimal copy; not an editorial artifact."""
from pathlib import Path
import difflib

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
SOURCE = ROOT/'build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-02/prepare_local_handoff.py'
original = SOURCE.read_text('utf-8')
text = original.replace("JOB = Path(__file__).resolve().parent", """JOB = Path(__file__).resolve().parent
SOURCE_JOB = ROOT / 'build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-02'
C_OUTPUT_ROOT = ROOT / 'build/native-construction/m3-titles-final-counter-20261015'
SIGNED_P_SHA = 'EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C'
CONFIRMATION_SHA = '5161BAE8C180763CBB99F14D3763CE3BD75B03D601D2863EA06DBE4CE07F3733'

def format_target(out_dir):
    target = (JOB / out_dir).resolve()
    local = target.is_relative_to(JOB) and target != JOB
    authorized_C = target.parent == C_OUTPUT_ROOT.resolve()
    assert (local or authorized_C) and not target.exists(), 'requires a new local or explicitly authorized C subdirectory'
    assert not any((a / 'output-locks.json').exists() for a in target.parents if a != JOB and a.is_relative_to(JOB)), 'frozen local parent'
    return target

def checked_producer(path):
    raw = Path(path).read_bytes()
    assert digest(raw) == SIGNED_P_SHA, 'exact dispatched signed P required'
    old_raw = (ROOT / PRODUCER).read_bytes()
    assert digest(old_raw) == P_SHA
    p, old = json.loads(raw), json.loads(old_raw)
    assert p.get('producer_task_id') == '/root/m3_p_names_titles'
    assert len(p['item_records']) == 343 and p['item_records'] == old['item_records']
    assert len(old['attachments']) == 19 and len(p['attachments']) == 20
    assert p['attachments'][:19] == old['attachments']
    confirmation = p['attachments'][19]
    assert confirmation == {
        'formal_target_path': FORMAL + '/P-final-confirmation.md',
        'candidate_local_path': 'build/native-construction/m3-p-names-titles-20261013/final-standard-titles-v17-20261013/producer-confirmation.md',
        'sha256': CONFIRMATION_SHA, 'bytes': 8034}
    confirmation_raw = (ROOT / confirmation['candidate_local_path']).read_bytes()
    assert digest(confirmation_raw) == CONFIRMATION_SHA and len(confirmation_raw) == confirmation['bytes']
    for attachment in p['attachments'][:19]:
        content = (ROOT / attachment['candidate_local_path']).read_bytes()
        assert digest(content) == attachment['sha256'] and len(content) == attachment['bytes']
    assert p['subject_sha256'] == SUBJECT and p['input_manifest_sha256'] == MANIFEST
    return p, old
""")
text = text.replace("    target=(JOB/args.out_dir).resolve()\n    assert target.is_relative_to(JOB) and target!=JOB and not target.exists()\n    p=json.loads(Path(args.signed_producer).read_bytes());old=json.loads((ROOT/PRODUCER).read_bytes())\n    assert p.get('producer_task_id')=='/root/m3_p_names_titles'\n    assert p['item_records']==old['item_records'] and p['attachments']==old['attachments']", "    target=format_target(args.out_dir)\n    p,old=checked_producer(args.signed_producer)")
text = text.replace("json.loads((JOB/'identity.json').read_bytes())['task_id']", "json.loads((JOB/'stdout.jsonl').open('rb').readline())['thread_id']")
text = text.replace("    src=Path(args.format_existing_review).read_bytes();r=json.loads(src)", "    if target.parent == C_OUTPUT_ROOT.resolve():\n        assert ev['thread_id'] == '/root/m3_titles_final_counter', 'authorized real C only'\n    src=Path(args.format_existing_review).read_bytes();r=json.loads(src)")
text = text.replace("(JOB/'counter-review.predecessor.json')", "(SOURCE_JOB/'counter-review.predecessor.json')")
text = text.replace("    target.mkdir()\n    write(args.out_dir+'/counter-review.candidate.json',encode(r))\n    write(args.out_dir+'/format-qa.json',encode(", "    target.mkdir(parents=True, exist_ok=False)\n    (target/'counter-review.candidate.json').write_bytes(encode(r))\n    (target/'format-qa.json').write_bytes(encode(")
# write() and Path.write_bytes() have the same two closing parentheses here.
text = text.replace("    a=ap.parse_args()\n", "    a=ap.parse_args()\n    assert a.format_existing_review, 'this compatibility copy exposes only --format-existing-review; original reader stays at SOURCE_JOB'\n    assert a.signed_producer and a.c_log and a.out_dir\n")
assert text != original and "p['attachments']==old['attachments']" not in text
assert not (JOB/'titles-output-locks.json').exists()
(JOB/'prepare_titles_format.py').write_text(text,'utf-8',newline='')
(JOB/'titles-compatibility.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),text.splitlines(True),fromfile=SOURCE.relative_to(ROOT).as_posix(),tofile='prepare_titles_format.py')),'utf-8',newline='')
