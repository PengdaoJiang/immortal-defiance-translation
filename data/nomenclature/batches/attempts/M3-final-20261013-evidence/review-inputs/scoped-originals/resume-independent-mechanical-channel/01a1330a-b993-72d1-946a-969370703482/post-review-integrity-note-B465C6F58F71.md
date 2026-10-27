# Independent-check post-review integrity note

This note records a late shared-worktree integrity observation for the three technical reports in this job. It does not alter or supersede those reports, confer acceptance, or make a literary or formal M3 decision.

- Host identity: `thread.started.thread_id` from the first line of this job's host-managed `stdout.jsonl`: `01a1330a-b993-72d1-946a-969370703482`. The host-owned stream was read only.
- At the final integrity check on 2026-10-13 (about 10:34 Asia/Shanghai), `scripts/novel_pipeline.py` no longer matched the locked review input SHA-256 `B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A`. Its observed SHA-256 was `C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750`, size 846873 bytes, filesystem modification time `2026-10-13T10:31:11.569162+08:00`.
- The current Git working-tree status for that path was `M scripts/novel_pipeline.py`; its diff against the index reported 12565 insertions and 6181 deletions. The visible change begins with pipeline module imports and refactoring. This check does not identify the writer or attribute the change to a task.
- `scripts/m2_recovery_successor.py` still matched its locked SHA-256 `492507A2793DD322DAE475E8350B421056D253AD902A5910B4DC1DE73DB66CEB`.
- The FR, FN02 and FN01 reports and their locks were re-hashed successfully immediately before this note was written. They remain frozen and report conclusions only against their declared, locked inputs; they do not certify the current `novel_pipeline.py` content. No frozen report or project source was rewritten for this note.
- Each report is a technical review only and remains unaccepted. There was no formal merge, assembly, or literary adoption in this job.

| Review | Report SHA-256 | Lock SHA-256 |
|---|---|---|
| FR representation | `2C1842CE6BC8A725CB61BE85C0306884D27FBA449C6225A25B717CB29134A793` | `66DA90685AA6A5203DFB22138299D8BE80A7958132C21C5491DD1647A549364B` |
| FN02 materialization | `20A3A21D71BDBBA671CB94B3AE3C46A11921C7C7399934A7D4B3673E01928156` | `A6421ADFF3BEA05AA1DDEDE9F46FCB331A90EEA588D175D53B520F03B7DAB8DC` |
| FN01 existing candidate | `8F86A4117EE52F5D861B8CC8F01BDA36D769F8FD4A86369EE7C50CC4479CEF6A` | `E761975CE42986ECE7538D3FE41EADDD6E0A53FF097E3A38BA061A7B3A77DEB9` |
