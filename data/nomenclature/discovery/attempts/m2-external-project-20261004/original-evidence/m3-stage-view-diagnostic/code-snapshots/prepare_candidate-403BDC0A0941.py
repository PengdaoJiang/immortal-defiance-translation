from __future__ import annotations

import difflib
import hashlib
from pathlib import Path


ROOT = Path(r".")
JOB = ROOT / "build/cli-construction/resume-m2-m3-stage-view-diagnostic-20261004-r/job-01"
SOURCE = ROOT / "scripts/novel_pipeline.py"
BEFORE = JOB / "candidate/before/novel_pipeline.py"
AFTER = JOB / "candidate/after/novel_pipeline.py"
PATCH = JOB / "candidate.patch"


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one match, got {count}")
    return text.replace(old, new, 1)


raw = SOURCE.read_bytes()
before_hash = hashlib.sha256(raw).hexdigest().upper()
expected = "65A396810D91DA96EEA6533D3044BE4FEBDBF4741CA45C7E0E412A9B2C7D0084"
if before_hash != expected:
    raise SystemExit(f"protected pipeline hash changed: {before_hash}")
before_text = raw.decode("utf-8").replace("\r\n", "\n")
BEFORE.parent.mkdir(parents=True, exist_ok=True)
AFTER.parent.mkdir(parents=True, exist_ok=True)
BEFORE.write_bytes(raw)
text = before_text

text = replace_once(
    text,
    '    nomenclature = audit.get("nomenclature", {})\n    coverage = structure["coverage"]',
    '    nomenclature = audit.get("nomenclature", {})\n'
    '    m2_nomenclature = audit.get("m2_nomenclature", nomenclature)\n'
    '    coverage = structure["coverage"]',
    "audit markdown stage view",
)
text = replace_once(
    text,
    'f"- N0–N1 中文名词考据："\n'
    '          f"{\'完成\' if nomenclature.get(\'chinese_research_complete\') else \'未完成\'}。",',
    'f"- N0–N1 中文名词考据："\n'
    '          f"{\'完成\' if m2_nomenclature.get(\'chinese_research_complete\') else \'未完成\'}。",',
    "audit markdown M2 completion",
)
text = replace_once(
    text,
    'f"- 数据契约：{\'有效\' if nomenclature.get(\'valid\') else \'无效\'}；"',
    'f"- 全阶段名词表数据契约：{\'有效\' if nomenclature.get(\'valid\') else \'无效\'}；"',
    "audit markdown global contract label",
)

text = replace_once(
    text,
    "def nomenclature_markdown(report: dict[str, Any]) -> str:\n"
    "    if report.get(\"acceptance_profile\") == M2_EXTERNAL_PROFILE:",
    "def nomenclature_markdown(\n"
    "    report: dict[str, Any], *, m2_report: dict[str, Any] | None = None\n"
    ") -> str:\n"
    "    m2_report = m2_report or report\n"
    "    if report.get(\"acceptance_profile\") == M2_EXTERNAL_PROFILE:",
    "nomenclature report signature",
)
text = replace_once(
    text,
    'f"路径：{M2_EXTERNAL_PROFILE}；数据契约：{\'有效\' if report[\'valid\'] else \'无效\'}。",',
    'f"路径：{M2_EXTERNAL_PROFILE}；全阶段数据契约：{\'有效\' if report[\'valid\'] else \'无效\'}。",',
    "external nomenclature global contract label",
)
text = replace_once(
    text,
    'f"数据契约：{\'有效\' if report[\'valid\'] else \'无效\'}。",',
    'f"全阶段数据契约：{\'有效\' if report[\'valid\'] else \'无效\'}。",',
    "legacy nomenclature global contract label",
)
text = replace_once(
    text,
    'f"中文结构准备完整：{\'是\' if report[\'chinese_research_complete\'] else \'否\'}；正式接受另须 PROJECT 审裁、snapshot 和 gate 锁。",',
    'f"中文结构准备完整：{\'是\' if m2_report[\'chinese_research_complete\'] else \'否\'}；正式接受另须 PROJECT 审裁、snapshot 和 gate 锁。",',
    "external nomenclature markdown",
)
text = replace_once(
    text,
    'f"N0–N1 中文名词考据完成："\n'
    '            f"{\'是\' if report[\'chinese_research_complete\'] else \'否\'}。",',
    'f"N0–N1 中文名词考据完成："\n'
    '            f"{\'是\' if m2_report[\'chinese_research_complete\'] else \'否\'}。",',
    "legacy nomenclature markdown",
)

text = replace_once(
    text,
    '        "chinese_nomenclature_research_complete": audit.get(\n'
    '            "nomenclature", {}\n'
    '        ).get("chinese_research_complete", False),',
    '        "chinese_nomenclature_research_complete": audit.get(\n'
    '            "m2_nomenclature", audit.get("nomenclature", {})\n'
    '        ).get("chinese_research_complete", False),',
    "gate Chinese completion view",
)

text = replace_once(
    text,
    '    nomenclature = audit.get("nomenclature", {})\n'
    '    external_route = nomenclature.get("acceptance_profile") == M2_EXTERNAL_PROFILE\n'
    '    profile_matches = (definitions["M2"]["machine_profile"] == "zh-nomenclature-external-screening-final-v2") == external_route\n'
    '    coverage = nomenclature.get("external_screening" if external_route else "inventory_coverage", {})',
    '    nomenclature = audit.get("nomenclature", {})\n'
    '    m2_nomenclature = audit.get("m2_nomenclature", nomenclature)\n'
    '    external_route = m2_nomenclature.get("acceptance_profile") == M2_EXTERNAL_PROFILE\n'
    '    profile_matches = (definitions["M2"]["machine_profile"] == "zh-nomenclature-external-screening-final-v2") == external_route\n'
    '    coverage = m2_nomenclature.get("external_screening" if external_route else "inventory_coverage", {})',
    "milestone M2 source view",
)
text = replace_once(
    text,
    '            "nomenclature_ledger_valid": bool(nomenclature.get("valid")),\n'
    '            **({"route_profile_matches": profile_matches} if external_route or definitions["M2"]["machine_profile"] == "zh-nomenclature-external-screening-final-v2" else {}),\n'
    '            ("all_input_dispositions_complete" if external_route else "whole_corpus_inventory_complete"): bool(coverage.get("complete")),\n'
    '            "chinese_research_complete": bool(\n'
    '                nomenclature.get("chinese_research_complete")\n'
    '            ),',
    '            "nomenclature_ledger_valid": bool(m2_nomenclature.get("valid")),\n'
    '            **({"route_profile_matches": profile_matches} if external_route or definitions["M2"]["machine_profile"] == "zh-nomenclature-external-screening-final-v2" else {}),\n'
    '            ("all_input_dispositions_complete" if external_route else "whole_corpus_inventory_complete"): bool(coverage.get("complete")),\n'
    '            "chinese_research_complete": bool(\n'
    '                m2_nomenclature.get("chinese_research_complete")\n'
    '            ),',
    "milestone M2 checks",
)
text = replace_once(
    text,
    '    audit["nomenclature"] = nomenclature_report\n'
    '    audit["m2_nomenclature_snapshot"] = validate_m2_nomenclature_snapshot(\n'
    '        nomenclature_report,\n'
    '        audit["critical"]["sha256"],\n'
    '    )',
    '    audit["nomenclature"] = nomenclature_report\n'
    '    m2_nomenclature_report = validate_nomenclature(\n'
    '        corpus,\n'
    '        audit["critical"]["sha256"],\n'
    '        _chinese_only=True,\n'
    '    )\n'
    '    audit["m2_nomenclature"] = m2_nomenclature_report\n'
    '    audit["m2_nomenclature_snapshot"] = validate_m2_nomenclature_snapshot(\n'
    '        m2_nomenclature_report,\n'
    '        audit["critical"]["sha256"],\n'
    '    )',
    "run_build separate validated M2 view",
)
text = replace_once(
    text,
    '        nomenclature_seed_template(nomenclature_report),',
    '        nomenclature_seed_template(m2_nomenclature_report),',
    "Chinese seed manifest view",
)
text = replace_once(
    text,
    '        nomenclature_markdown(nomenclature_report),',
    '        nomenclature_markdown(nomenclature_report, m2_report=m2_nomenclature_report),',
    "build M2-stage report label",
)
text = replace_once(
    text,
    '        "chinese_nomenclature_complete": nomenclature_report[\n'
    '            "chinese_research_complete"\n'
    '        ],',
    '        "chinese_nomenclature_complete": m2_nomenclature_report[\n'
    '            "chinese_research_complete"\n'
    '        ],',
    "run manifest M2 completion",
)
text = replace_once(
    text,
    '    report = audit["nomenclature"]\n'
    '    print(\n'
    '        f"Chinese N0-N1: "\n'
    '        f"{\'COMPLETE\' if report[\'chinese_research_complete\'] else \'INCOMPLETE\'}; "',
    '    report = audit["nomenclature"]\n'
    '    m2_report = audit.get("m2_nomenclature", report)\n'
    '    print(\n'
    '        f"Chinese N0-N1: "\n'
    '        f"{\'COMPLETE\' if m2_report[\'chinese_research_complete\'] else \'INCOMPLETE\'}; "',
    "nomenclature CLI M2 completion",
)

AFTER.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
diff = difflib.unified_diff(
    before_text.splitlines(keepends=True),
    text.splitlines(keepends=True),
    fromfile="a/scripts/novel_pipeline.py",
    tofile="b/scripts/novel_pipeline.py",
)
PATCH.write_text("".join(diff), encoding="utf-8", newline="")
print(f"source_sha256={before_hash}")
print(f"candidate_sha256={hashlib.sha256(AFTER.read_bytes()).hexdigest().upper()}")
print(f"patch={PATCH}")
