# V11 narrow successor compatibility candidate

v11-successor-candidate.patch is a targeted diff against current prepare.py. Only the V11 accepted-reception pin exception changes: permit exactly the pre-existing approved SU-001761 SHA in addition to SU-001740, require historical baseline bytes/SHA to equal A reception pin, prove only the named approved en field differs, and verify selected note unchanged. Existing add() binds source SHA to the actual current whole file. No literary judgment or general drift allowance.

SU-001761 accepted SHA: 7cf9f4b5a7a6edbb913355329a8df68cc436b0a6a3535c29490eb7e9f05c1f50; sole allowed pointer /segments/48/en (1761T49).

Tests: test_v11_successor_candidate.py, 5/5 PASS in 0.877s. Positive proves exact whole-object equality after substituting only T49 en and actual current source SHA on all selected 1761 notes. Negative tests reject unknown successor SHA, altered notes even with mocked allowlisted SHA, other en changes even with mocked allowlisted SHA, and mismatched baseline/reception pin.

V11-only preview: 232 segments + 6 placements, 0 holds.
Five-A joint preview (v01-v05/v10/v11/v12/v13): 378 segments + 715 placements, 0 holds, coverage partial; output build/m7/reader-note-assembly/five-a-successor-candidate.json.

Candidate only. Formal prepare.py, reader-notes.json and Git untouched. Integrator should review/apply patch, not introduce second formal outlet.

prepare_v11_successor_candidate.py SHA256 98ba589e02eea3eebbdb3b108933387b7de543c8a3d235847a41668b165c786a
v11-successor-candidate.patch SHA256 c7c1926c102beef5049c01f90b52dd49c928ba96403254136fe5fe8e95a48af0
test_v11_successor_candidate.py SHA256 fff4a59ba1e6f1012df0388dcf4ed2692d6111af1f8cb0787fd813905d35cd4e
