# V04 bounded presentation implementation status

Implemented the optional typed carrier, strict pipeline validation, exact original13-plus-four-spans candidate, deterministic local review HTML, fail-closed native policy, and a separate strict successor binder. No generic pending exception was added. No formal target, status, receipt, execution entry, frozen P/C/A, Git index/ref/commit, remote, source or master was changed by this task.

## Selected artifacts

- Selected technical plan: `candidate-v2/candidate-plan.json`; SHA256 `17cb391b34d8ff5271a5dda3c87cda86225b2de20fd2b9c223f58fd99591e927`.
- Final SU216 payload: `candidate-v2/payloads/translation/en/units/SU-000216.json`; 37,137 bytes; SHA256 `e172e166994e3d759c3975a314105dd05a0d69e7dcc9776d339df2580085841b`.
- Original SU216: 35,981 bytes; SHA256 `2de0a8d106c087ba16448ad939fdc9a5d2bacec06c49af68af7c0335e986c0ad`.
- Selected post-text SU216 before carrier: 36,043 bytes; SHA256 `0455593193d162464cf1a1365af9e22cd8a8a5d3f4cbe18f2fd761b39214c630`.
- Scoped review: `candidate-v2/review.html`; 1,749 bytes; SHA256 `cd58ad5d6128938b2ff0e459c2de22f443fad3c59b3d2f00da5f3b044188d495`.
- Complete current nine-path implementation identities: `implementation-manifest-v2.json`. Prior v1 identities remain in `implementation-manifest.json`.
- `candidate/` is an earlier unselected technical trial with identical final payload/review bytes but an obsolete implementation-bound plan. The v1 plan was subsequently superseded only for the reviewed projection-policy repair. Use only `candidate-v2/` for reception; all payload/HTML bytes are unchanged.

The six payloads reproduce all thirteen exact inherited en changes, plus only two presentation properties containing four italic title runs. All other 690 en paragraphs, eight headings, notes values/presence, source IDs, status and non-en fields remain unchanged. Removing the two new presentation fields from final SU216 yields the exact post-text document.

## Verification performed

- `python -B -m unittest discover -s scripts/optimized_translation -p 'test_*.py' -v`: 131 tests pass, including 16 new focused tests and the retained strict pending-A rejection tests. Current full log: `tests-v2.txt`; earlier passing run remains in `tests.txt`.
- Actual existing pipeline scoped validation via `scoped_source.qa`: eight units, 703 paragraphs, zero errors/warnings; all statuses remain draft. `QA-v2.json` (prior identical scoped validation retained in `QA.json`). No full corpus scan, new source admission or build occurred. This was a working-code technical QA call, not authenticated production `entry.py prepare`; parent must integrate the implementation and real successor before that production route.
- Parser tests verify exact four runs and extracted complete en strings, Unicode codepoints, escaping and unchanged prose. These do not constitute visual reading.

## Visual stage: completed offline document review

Cloud CUA browser `file://` navigation rejected its unsupported protocol; no retry of that protocol was made. The parent-approved supported HTTP path then returned `net::ERR_CONNECTION_REFUSED` against a server bound only to 127.0.0.1 exposing only the generated review HTML. The bounded server is now closed. No browser/CSS validation is claimed and standalone browser automation was not used.

Under the parent's explicit local-document-rendering assignment, the installed ReportLab 4.4.9 renderer consumed the exact selected HTML with strict known structure/no resource references and external network fetching disabled. Only its four exact `<i>` nodes map to an installed embedded real italic font. Actual PDF was rasterized by Poppler 26.05.0 and the resulting PNG was viewed.

- Selected visual PDF: `offline-visual-v2/review.pdf`, 81,007 bytes, SHA256 `048d171a91a1d692162565071ed14fb60d8b6ef963c9b4c5f22fdc287807d5e7`.
- Selected visual PNG: `offline-visual-v2/review.png`, 179,934 bytes, SHA256 `f97af06c9b61663c79ea1331f4dd4d70bea566ce0b09656414e659b8a497b49d`.
- `offline-visual-v2/verification.json` binds original HTML, frozen candidate plan, final SU216, renderer script and installed font hashes, records exact renderer versions, full extracted paragraph text, and font-boundary checks. Complete PDF text matches each en after line-wrap whitespace normalization; PyMuPDF per-glyph inspection matches every non-whitespace character and italic/upright boundary against the exact source spans. Exact unnormalized HTML text preservation is separately tested.
- Actual pixel inspection found all four titles italic, surrounding articles/quotes/punctuation and prose upright, complete paragraphs legible with no clipping or overlap. This is technical local PDF rendering evidence, not a literary C/A, browser/CSS observation or rendered master.
- `offline_render_review.py` is the retained reproducible no-fetch document-rendering evidence script. `offline-visual/` was an earlier unselected render with unembedded heading fonts; use only `offline-visual-v2/`. The candidate-v1 and original visual evidence bytes remain unchanged; a later reviewed native-projection policy fix changed implementation identities only. `visual-rebind-v2.json` explicitly binds selected candidate-v2 to those unchanged visual inputs and outputs. No new render was run for v2 and the original verification still truthfully names v1.

## Independent technical review repair

The reviewer found that a missing/partial domain dict could certify an en-only native projection without proving it described the selected unit. The bounded repair now requires authoritative raw unit bytes whose computed Git blob equals the selected unit blob, strict JSON parsing, a complete well-formed unit shape, and exact typed correspondence to the supplied document. Missing/partial/malformed/list/None/unbound/unrelated documents fail closed with an explicit unavailable response. Any carrier also remains unsupported.

Changed files after v1: `mainline_bridge.py`, focused tests, and the presentation contract documentation. Current hashes are retained in `implementation-manifest-v2.json`; 131 tests pass again. Candidate-v2 changes only implementation-binding metadata; all six selected target payloads, four spans and complete review HTML are identical. The old visual PDF/PNG/font/renderer/verification originals were preserved. `visual-rebind-v2.json` supplies the precise old-to-new plan linkage and explicitly records no new render.

## Remaining responsibility

Original text A remains byte-identical and retains real pending C-P1. New presentation P/C/A must read exact carrier and actual version-bound rendered evidence, close only C-P1, and select this precise candidate under `docs/workflow/v04-presentation.md`. Parent alone integrates and formally installs. The new binder verifies full locked outputs, selected direct edges, real distinct identities, original A/deltas, source/base guards, implementation and all final payload hashes. New plans preserve old limits/provenance separately from the new witnessed closure. No whole-volume/M6 acceptance, M7, publication or native presentation support follows from this work.
