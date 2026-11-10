"""Read exact P roots/deltas and current SU-001141; no A or QA execution.

Print only mechanical identities and observations. Never changes locked bytes,
builds a real candidate, imports project code, or grants literary acceptance.
"""
import argparse
import hashlib
import json
import os
import pathlib
import subprocess


PREFIX = 'data/editorial/m6/v09/'
CASES = [
    ('read-1131-1146-continuation-20261110', 5, 15129,
     '399d743aa8abb4486bafda22dc0db1aeeba7057aedb2266c24ec04b233f557da',
     29192, '34141b7f916d33e423c0910ef642d2bcf14a008a65394493d027078df309a40f'),
    ('revision-1141-p19-continuation-20261110', 0, 7303,
     'c68cdb01f134edfecacd377c1bd0bcf8223081bb556fc94b5211a614b86ec827',
     7156, '85430e240ae58f10a52d84e27301038d271de144cb8789a8a79016b83412d4b4'),
]
TARGET = 'translation/en/units/SU-001141.json'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row(path, raw):
    return {'path': path, 'bytes': len(raw), 'sha256': sha(raw)}


def read_pinned(repo, path, size, expected):
    raw = (repo / path).read_bytes()
    assert len(raw) == size and sha(raw) == expected, path + ' pin mismatch'
    return raw, json.loads(raw)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repository', type=pathlib.Path, required=True)
    args = parser.parse_args()
    repo = args.repository.resolve()
    environment = dict(os.environ, GIT_OPTIONAL_LOCKS='0')
    def git(*arguments):
        return subprocess.check_output(['git', '-C', str(repo), *arguments], env=environment)
    head = git('rev-parse', 'HEAD').decode().strip()
    target_raw, target = read_pinned(repo, TARGET, 18419,
        '38d64658b6c2bd107f016d61941546b722129425347d806d7ec4651cf7980858')
    assert git('show', head + ':' + TARGET) == target_raw
    target_blob = hashlib.sha1(b'blob ' + str(len(target_raw)).encode() + b'\0' + target_raw).hexdigest()
    observations = []
    for name, index, root_size, root_sha, delta_size, delta_sha in CASES:
        root_path = PREFIX + name + '/output-locks.json'
        delta_path = PREFIX + name + '/changes.json'
        root_raw, root = read_pinned(repo, root_path, root_size, root_sha)
        delta_raw, delta = read_pinned(repo, delta_path, delta_size, delta_sha)
        assert git('show', head + ':' + root_path) == root_raw
        assert git('show', head + ':' + delta_path) == delta_raw
        exact = row(delta_path, delta_raw)
        assert [item for item in root['outputs'] if item['path'] == delta_path] == [exact]
        assert root['producer_task_id'] == delta['producer_task_id']
        change = delta['changes'][index]
        assert change['path'] == TARGET
        assert change['field'] == 'notes' and change['field_kind'] == 'notes'
        assert change['pointer'] == '/segments/' + ('38' if index == 5 else '18') + '/notes'
        segment_index = int(change['pointer'].split('/')[2])
        segment = target['segments'][segment_index]
        assert change['op'] == 'add'
        assert change['before_present'] is False and change['before'] is None
        assert 'before_sha256' in change and change['before_sha256'] is None
        assert change['after_present'] is True and type(change['after']) is str
        assert sha(change['after'].encode()) == change['after_sha256']
        assert 'notes' not in segment
        assert segment['target_segment_id'] == change['target_segment_id'] == change['target']
        assert segment['source_paragraph_ids'] == change['source_paragraph_ids'] == change['source_ids']
        assert target['source_critical_sha256'] == change['source_unit_critical_sha256']
        assert change['complete_carrier_before'] == segment
        assert change['complete_carrier_after'] == {**segment, 'notes': change['after']}
        base = change['whole_unit_base']
        assert all(base[key] == value for key, value in row(TARGET, target_raw).items())
        assert base['git_blob'] == target_blob
        if 'unchanged_en_sha256' in change:
            assert sha(segment['en'].encode()) == change['unchanged_en_sha256']
        observations.append({
            'producer_root': row(root_path, root_raw),
            'delta': exact, 'delta_pointer': '/changes/' + str(index),
            'content_pointer': change['pointer'],
            'target_segment_id': segment['target_segment_id'],
            'source_paragraph_ids': segment['source_paragraph_ids'],
            'op': 'add', 'before_present': False, 'before': None,
            'before_sha256_key_explicit': True, 'before_sha256': None,
            'after_present': True, 'after_type': 'str',
            'after_utf8_bytes': len(change['after'].encode()),
            'after_sha256': change['after_sha256'],
            'after_hash_matches_full_note': True,
            'current_target_notes_key_absent': True,
            'current_target_matches_declared_whole_unit_base': True,
            'full_before_and_after_carriers_match_current_selected_segment': True,
            'target_source_ids_and_unit_source_hash_match_declared_inputs': True,
            'independent_source_paragraph_content_revalidation': False,
            'literary_judgment': False,
        })
    assert git('rev-parse', 'HEAD').decode().strip() == head
    print(json.dumps({
        'format': 'locked-note-mechanical-observation/v1',
        'observed_head': head, 'target': {**row(TARGET, target_raw), 'git_blob': target_blob},
        'observations': observations,
        'real_A_prepares': 0, 'real_QA_runs': 0, 'real_candidate_outputs': 0,
        'entry_or_tree_or_install_calls': 0, 'real_A_read': False,
        'source_admission_or_fullbook_validation': 0,
        'statement': 'Mechanical observations only; exact locked P bytes are not rewritten, and no final A or literary approval is inferred.'
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
