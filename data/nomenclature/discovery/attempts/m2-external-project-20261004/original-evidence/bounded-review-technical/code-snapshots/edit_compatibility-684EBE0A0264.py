from pathlib import Path
import json

job = Path(__file__).resolve().parent
exec((job / 'edit_candidate.py').read_text(encoding='utf-8').split("pipeline = ")[0])
path = 'scripts/m2_recovery_successor.py'
replace(path, "    if set(evidence) != expected or evidence['schema_version'] != 2", """    policy_prior = None
    if 'policy_predecessor' in evidence:
        expected.add('policy_predecessor')
        # One bounded policy update, with the exact former proof retained intact.
        prior_hash = 'C8CDA1AE412E330DEA90633D1596D8227765236F74C2BB85245C825A96489E8F'
        required_ref = {'path': f'data/editorial/history/M0-M2-EXTERNAL-COMPATIBILITY-20261003-{prior_hash}.json', 'sha256': prior_hash}
        if evidence['policy_predecessor'] != required_ref:
            raise p.PipelineError('M0 external compatibility policy predecessor differs')
        policy_prior = p.load_json(p._m2_locked_reference(required_ref))
        stable_keys = expected - {'policy_predecessor', 'file_transitions', 'technical_evidence', 'notes'}
        if any(evidence.get(key) != policy_prior.get(key) for key in stable_keys):
            raise p.PipelineError('M0 external compatibility policy update changes prior foundation')
        old_transitions = {row['path']: row for row in policy_prior['file_transitions']}
        for transition in evidence['file_transitions']:
            old = old_transitions.get(transition.get('path'))
            if (old is None or transition.get('before_sha256') != old['before_sha256']
                or (transition['path'] != 'AGENTS.md' and transition != old)):
                raise p.PipelineError('M0 external compatibility policy update exceeds AGENTS delta')
    if set(evidence) != expected or evidence['schema_version'] != 2""")
target = ROOT / path
raw = target.read_bytes().decode('utf-8')
start = raw.index("    technical = evidence['technical_evidence']", raw.index('def m0_external_route_compatibility'))
end = raw.index("    successor = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)", start)
block = raw[start:end]
newline = '\r\n' if '\r\n' in block else '\n'
block = block.replace("technical = evidence['technical_evidence']", "technical = proof['technical_evidence']").replace('in evidence.items()', 'in proof.items()')
block = ''.join('    '+line if line.strip() else line for line in block.splitlines(keepends=True))
raw = raw[:start] + ("    # The archived technical P/C remains independently locked and attributable."+newline+
                       "    for proof in ([policy_prior] if policy_prior is not None else []) + [evidence]:"+newline) + block + raw[end:]
target.write_bytes(raw.encode('utf-8'))

old_path = job/'original/data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
old_hash = 'C8CDA1AE412E330DEA90633D1596D8227765236F74C2BB85245C825A96489E8F'
history = f'data/editorial/history/M0-M2-EXTERNAL-COMPATIBILITY-20261003-{old_hash}.json'
archive = ROOT/history
archive.parent.mkdir(parents=True, exist_ok=True)
archive.write_bytes(old_path.read_bytes())
proof = json.loads(old_path.read_text(encoding='utf-8'))
proof['policy_predecessor'] = dict(path=history, sha256=old_hash)
proof['file_transitions'][0]['after_sha256'] = '628ABD831B83B236DC84E54F94244D55B75E656C85B1A5C4D3C3910DE49CBA48'
proof['technical_evidence'] = []
proof['notes'] = 'Technical producer candidate only; independent technical C is pending. Retain prior proof and its P/C byte-for-byte via policy_predecessor. No M0/M1 re-signing or M2 acceptance.'
(ROOT/'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
