# Maintaining the translation

This is a complete literary English translation of 《仙逆》, maintained through ordinary pull requests. M7 records the initial whole-book acceptance. Use the [maintenance entry](docs/workflow/continuation-20260919.md#当前执行入口) and the user's request for current work.

## Reading and storage

- [README.md](README.md) links the full English text, bilingual text and approved glossary for this Git revision. Edit the translation in `translation/en/units/` and `translation/en/metadata.json`; use `translation/en/reader-notes.json` for reader-note selection and placement. Do not hand-edit the generated files in `translation/en/master/`.
- From the repository root, `python -B scripts/restore_master.py` regenerates the three delivery files from the current source and translation inputs. `python -B scripts/restore_master.py --check` compares the delivery with a fresh render without changing it. Include changed outputs with the corresponding input changes.
- Use Git history to read previous editions. The M7 checksums and receipts identify that historical release, not later revisions. Reading or regenerating the current edition does not require its stage gates or a local deployment. `build/` is for temporary work.
- Store each necessary original in its subject area: research in `data/research/` and `docs/research/`, nomenclature in its existing attempts, source/alignment in `data/alignment/` or `data/editorial/`, editorial evidence in `data/editorial/`, target snapshots in `data/editorial/history/`, and current prose in `translation/en/`.
- Use project-relative paths or pinned Git references. Retain the sources, decisions, qualifications and credit needed to understand the change. Keep historical evidence intact; do not rewrite a previous release's checksums to bless a new rendering.

## Literary work

- `仙逆.txt` is the immutable source baseline. `source-cleaning-log.md` records provenance. Chinese corrections are expressed in `data/editorial/patches.json` with the baseline identity and exact anchors; translation uses the generated critical text and stable paragraph IDs.
- Independent translation draws on the Chinese text and original cultural research. The [source policy](docs/editorial/source-policy.md) specifies eligible sources and treatment of source uncertainty.
- Whole-book research supports local wording that preserves voice, speaker, conditions, ambiguity and disclosure. Research citations include a URL/source ID and access date.
- Use the approved termbase with its senses, aliases and usage scope. Confirmed surname–given-name structures use surname-first standard pinyin; other forms follow the documented literary route.
- Professional religious, mythological, historical and literary correspondences, derivatives and coinages are available for fictional adaptation. Explain the supported relationship, concrete semantic differences and affected uses.
- Accept proposals through ordinary PRs. A change to meaning, voice, or approved terminology needs independent literary review of the affected passages; the maintainer records the decision and reason. Routine corrections use ordinary review. Contributors do not need Codex task IDs, signed commits, or project receipts.
- Keep the reasons and source anchors with substantive decisions. The historical Codex production, counter-review and adjudication roles remain documented in their artifacts and receipts; those receipts describe the original production releases, not PR admission.
- Inherit unchanged conclusions. Review the actual change and affected passages or terms; the maintainer resolves conflicts before merge.
- Detailed contracts: [milestones](docs/workflow/milestones.md), [termbase](docs/editorial/termbase-policy.md), [style](docs/editorial/translation-style-guide.md), [governance](docs/editorial/codex-governance.md).

## Maintenance and exchange

- For a proposal, check the changes and their necessary dependencies. Use full historical stage checks only when replaying an original production version. Platform adapters provide filesystem and process support without machine-specific paths in the project.
- Keep current entry points focused on present facts, useful procedures and evidence links. Reuse the existing subject directories and coordination facilities.
- Git tracks the maintained edition and its history; retain any LFS objects needed to recover older versions. Credentials, backups and machine-specific deployment state are not project inputs.
- Commits, synchronization and literary acceptance have separate responsibilities. Uploads, pushes, publication and sharing changes follow explicit user authorization. Fetch and reconcile remote work before updating a shared branch.
- Follow the [contribution privacy guide](CONTRIBUTING.md) before any outbound Git operation or GitHub post. Use a clean clone of the sanitized official history, a public alias and GitHub no-reply email, and check the staged index and full outgoing range locally before upload. Preserve literary reasoning and public citations; leave credentials, private identifiers, machine state and raw transcripts out of commits, PRs, issues and attachments. Do not push from private archives or use `--all` or `--mirror` for contributions.
- Coordinate overlapping edits against the same Git base and merge each accepted revision once. If a user requests a new production task, its coordinator may allocate up to sixteen helpers and remains responsible for their scope and integration.
