# Completed-project maintenance

This is a traceable literary English translation of 《仙逆》. M7 is accepted and the project is in maintenance. Current work is described in the [maintenance entry](docs/workflow/continuation-20260919.md#当前执行入口) and the user's request.

## Reading and storage

- [README.md](README.md) links the full text, bilingual edition and approved glossary. The accepted delivery is in `translation/en/master/`; structured originals are in `translation/en/units/` and `translation/en/metadata.json`.
- `python -B scripts/restore_master.py --check` checks the delivery. Running it without `--check` restores missing files from accepted inputs; existing differences are reported for investigation.
- `build/` holds temporary work and is empty at completed handoff. Reading and recovery use the domain files. Frozen `build/master/` labels retain their historical identity.
- Store each necessary original in its subject area: research in `data/research/` and `docs/research/`, nomenclature in its existing attempts, source/alignment in `data/alignment/` or `data/editorial/`, editorial evidence in `data/editorial/`, target snapshots in `data/editorial/history/`, and current prose in `translation/en/`.
- Use project-relative paths and exact domain or pinned Git references. Reuse retained originals; place new role outputs and necessary attachments in their domain before freezing. Retire temporary copies after checking the actual readers.
- Locked originals retain their exact bytes, real identities, conclusions and qualifications. Past versions and execution records are available through Git history.

## Literary work

- `仙逆.txt` is the immutable source baseline. `source-cleaning-log.md` records provenance. Chinese corrections are expressed in `data/editorial/patches.json` with the baseline identity and exact anchors; translation uses the generated critical text and stable paragraph IDs.
- Independent translation draws on the Chinese text and original cultural research. The [source policy](docs/editorial/source-policy.md) specifies eligible sources and treatment of source uncertainty.
- Whole-book research supports local wording that preserves voice, speaker, conditions, ambiguity and disclosure. Research citations include a URL/source ID and access date.
- Use the approved termbase with its senses, aliases and usage scope. Confirmed surname–given-name structures use surname-first standard pinyin; other forms follow the documented literary route.
- Professional religious, mythological, historical and literary correspondences, derivatives and coinages are available for fictional adaptation. Explain the supported relationship, concrete semantic differences and affected uses.
- Codex performs production, review and adjudication. The user supplies goals, taste and necessary direction.
- New literary acceptance uses three distinct real canonical Codex task IDs: producer → counter-reviewer → adjudicator. The reviewer reads the locked output; the adjudicator reads the complete effective chain and applicable uses, and gives explicit dispositions.
- Keep substantive reasons with the original artifacts and responsibility in `data/governance/task-receipts.tsv`, following `data/governance/schema.md`. Codex decides literary matters; deterministic tools check identity, anchors, coverage and reproducibility.
- Inherit unchanged accepted conclusions. Review the actual change and its necessary dependencies; the formal merger handles scope, version and cross-package consistency.
- Detailed contracts: [milestones](docs/workflow/milestones.md), [termbase](docs/editorial/termbase-policy.md), [style](docs/editorial/translation-style-guide.md), [governance](docs/editorial/codex-governance.md).

## Maintenance and exchange

- Use existing validated tools, including `scripts/novel_pipeline.py`. Routine work uses scoped checks. An explicitly created native runtime and a genuinely changed source basis use their corresponding admission procedures. Platform adapters provide the required filesystem/process semantics and report unsupported capabilities.
- Keep current entry points focused on present facts, useful procedures and evidence links. Reuse the existing subject directories and coordination facilities.
- The private GitHub repository `PengdaoJiang/immortal-defiance-translation` exchanges versions across hosts; Drive holds backups. Git retains necessary history, including LFS objects. Credentials and machine-private state stay local.
- Commits, synchronization and literary acceptance have separate responsibilities. Uploads, pushes, publication and sharing changes follow explicit user authorization. Fetch and reconcile remote work before updating a shared branch.
- Follow the [contribution privacy guide](CONTRIBUTING.md) before any outbound Git operation or GitHub post. Use a clean clone of the sanitized official history, a public alias and GitHub no-reply email, and check the staged index and full outgoing range locally before upload. Preserve literary reasoning and public citations; leave credentials, private identifiers, machine state and raw transcripts out of commits, PRs, issues and attachments. Do not push from private archives or use `--all` or `--mirror` for contributions.
- Each authorized literary change has one formal integration/ID/installation outlet across hosts. A transfer records the responsible task, scope, current Git basis and prior writer's stop in the existing entry. Documentation and technical coordinators handle their assigned changes.
- If future production is requested, allocate up to sixteen helpers under the responsible main task. Helpers receive their own necessary inputs and return results to that task. The main task owns dispatch and coordination.
