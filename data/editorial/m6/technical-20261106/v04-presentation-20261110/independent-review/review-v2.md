# Independent bounded re-review: V04 presentation v2

Reviewer: `/root/continue_m6_translation/review_v04_technical_change`.

**Disposition: prior P2 closed; no new blocking technical finding in the reviewed fix.**

At `scripts/optimized_translation/mainline_bridge.py:231–271`, native availability now requires complete supported unit shape, exact selected raw bytes whose computed Git blob equals `unit_git_blob`, canonical parsed-document correspondence, matching projection identity, no pending operation paths and absence of every presentation property. Missing, partial, malformed, unrelated or unbound documents fail unavailable. The fix closes the old empty-dict/empty-segment gap and cannot substitute an unrelated valid same-length unit or an en-only document for a carrier-bearing selected raw unit. This is a technical projection check, not independent source/translation acceptance.

Verified evidence:

- All nine paths match `implementation-manifest-v2.json`, whose SHA256 is `3342bff5e3d8cb3337ca35390113df44daf90083767a76a8a74862b18ca9673f`. Reviewed runtime fix SHA256: `b5c0b738c82ba5f17cda1c2a1543122897c19cc7399867aa97db123a8568a2bf`.
- Independently recomputed the entire candidate-v2 plan, all six payloads and HTML from the exact current source/base/evidence inputs. Selected plan: 22,531 bytes, SHA256 `17cb391b34d8ff5271a5dda3c87cda86225b2de20fd2b9c223f58fd99591e927`. All payloads and HTML remain byte-identical to v1. Final SU216 remains SHA256 `e172e166994e3d759c3975a314105dd05a0d69e7dcc9776d339df2580085841b`.
- Ordinary old-A preparation still rejects with `pending A requirements or unresolved holds`.
- Sixteen focused tests pass again (`focused-tests-v2.txt`). Nineteen independent probes pass (`adversarial-tests-v2.txt`): eight native identity/type/shape/malformed/carrier cases and the eleven retained successor binding/limit probes. The equal-length unrelated valid document/raw, identical semantics with different raw bytes, and exact selected positive controls are included.
- Verified SHA256 `10d7f4a22785cc3714ab7a8725764a8dfb30c287569f4e9edd82fb6f547bee0a` for `visual-rebind-v2.json`, all its referenced file byte/hash rows, unchanged final unit identity, and exact old/new HTML equality. This supports reuse of the same pixels for unchanged content, not a new rendering run or visual/literary certification by this reviewer.

Machine-readable checks: `verification-v2.json`. New adversarial test source: `test_adversarial_review_v2.py`.

No duplicate scoped QA, whole-book QA/admission/native build, Git object/index/ref/commit or formal artifact write was performed. Only this independent-review area was written. Original13-plus-four-span technical review is now clear for the parent's next governed step; actual visual P/C/A, authenticated integrated preparation, sole-writer formal reception/installation and M6 completion remain separately required. No M7/publication/shared-permission authority is implied.
