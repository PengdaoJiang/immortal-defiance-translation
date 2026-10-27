from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent / 'candidate'

def replace(path, old, new):
    target = ROOT / path
    raw = target.read_bytes().decode('utf-8')
    # Match LF and CRLF without rewriting unrelated bytes.
    pattern = r'\r?\n'.join(re.escape(line) for line in old.split('\n'))
    matches = list(re.finditer(pattern, raw))
    assert len(matches) == 1 or old == '    master_root = ROOT / "build" / "master"', (path, old[:90], len(matches))
    match = matches[0]
    newline = '\r\n' if '\r\n' in match.group() else '\n'
    raw = raw[:match.start()] + new.replace('\n', newline) + raw[match.end():]
    target.write_bytes(raw.encode('utf-8'))

pipeline = 'scripts/novel_pipeline.py'
replace(pipeline, '    master_root = ROOT / "build" / "master"', '''    # v2 evidence is referenced through manifests rather than receipt output rows.
    # Include referenced bytes as well as locks: witness drift must invalidate QA.
    pending = [NOMENCLATURE_MANIFEST_PATH,
               ROOT / "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json"]
    visited: set[Path] = set()
    while pending:
        evidence_path = pending.pop().resolve()
        if evidence_path in visited:
            continue
        visited.add(evidence_path)
        paths.append(evidence_path)
        if evidence_path.suffix != ".json" or not evidence_path.is_file():
            continue
        try:
            nodes = [load_json(evidence_path)]
            while nodes:
                node = nodes.pop()
                if isinstance(node, dict):
                    value = node.get("path")
                    if isinstance(value, str) and "sha256" in node and not Path(value).is_absolute():
                        dependency = (ROOT / value).resolve()
                        if dependency.is_relative_to(ROOT.resolve()):
                            pending.append(dependency)
                    nodes.extend(node.values())
                elif isinstance(node, list):
                    nodes.extend(node)
        except (PipelineError, OSError, ValueError, TypeError):
            pass  # Changed/malformed bytes are hashed; normal QA rejects them.
    master_root = ROOT / "build" / "master"''')
replace(pipeline, '"required_item_ids": set(), "covered_item_ids": set(), "groups": [],', '"required_item_ids": set(), "covered_item_ids": set(), "groups": [], "identity_review_group_ids": [],')
replace(pipeline, '        group_keys = {"group_id", "input_ids", "mode", "item_ids", "required_claim_ids", "rationale", "in_book_interpretation", "limits", "evidence", "local_anchors", "destination", "later_translation_guidance"}', '''        # Compare identity, not M1 anchor migration, risk or M3 owner promotion.
        historical_items: dict[str, list[dict[str, str]]] = defaultdict(list)
        for ref in M2_EXTERNAL_INPUT_LOCKS[:2]:
            for row in _read_exact_tsv_rows(_m2_locked_reference(ref), NOMENCLATURE_TABLE_SCHEMAS["items"], label="M2 identity witness"):
                historical_items[row["item_id"]].append(row)
        group_keys = {"group_id", "input_ids", "mode", "item_ids", "required_claim_ids", "rationale", "in_book_interpretation", "limits", "evidence", "local_anchors", "destination", "later_translation_guidance", "identity_change"}''')
replace(pipeline, 'not group_keys - prose_keys <= set(group)', 'not group_keys - prose_keys - {"identity_change"} <= set(group)')
replace(pipeline, '            mode = group["mode"]\n            claims = group["required_claim_ids"]', '''            mode = group["mode"]
            # Non-structural meaning changes must be declared by the producer;
            # detectable redirections/retirements cannot opt out with false.
            if "identity_change" in group and not isinstance(group["identity_change"], bool):
                raise PipelineError(f"{gid}: identity_change must be boolean")
            identity_change = group.get("identity_change", False)
            original_ids = {inputs[key]["item_id"] for key in ids if "item_id" in inputs[key]}
            if original_ids and mode != "historical-exit" and set(targets) != original_ids:
                identity_change = True
            if mode == "historical-exit" and group["destination"] in item_owners:
                identity_change = True
            for original in original_ids:
                current = item_owners.get(original)
                for witness in historical_items.get(original, []):
                    if (current is None and witness["research_status"] != "deprecated") or (current is not None and (
                        any(current[field] != witness[field] for field in ("zh_form", "kind"))
                        or (current["research_status"] == "deprecated" and witness["research_status"] != "deprecated"))):
                        identity_change = True
            if identity_change:
                result["identity_review_group_ids"].append(gid)
            claims = group["required_claim_ids"]''')
replace(pipeline, '    """The existing PROJECT P/C/A chain reviews all screening groups, not each TP."""', '    """Bind full production, full positive/identity review and actual negative checks."""')
replace(pipeline, '''        groups = {g["group_id"]: canonical_payload_sha256(g) for g in report["external_screening"]["groups"]}
        for art, field, disposition in ((review,"group_reviews","pass"),(adjudication,"group_adjudications","accepted")):
            judgments = art[field]
            if not isinstance(judgments, list) or len(judgments) != len(groups):
                raise PipelineError("M2 v2 PROJECT judgment coverage differs")
            seen = set()''', '''        screening = report["external_screening"]
        group_records = {g["group_id"]: g for g in screening["groups"]}
        groups = {gid: canonical_payload_sha256(g) for gid, g in group_records.items()}
        required = {gid for gid, g in group_records.items() if g["mode"] in {"reuse", "new-research"} or g.get("identity_change")}
        required.update(screening["identity_review_group_ids"])
        checked: dict[str, set[str]] = {}
        for art, field, disposition in ((review,"group_reviews","pass"),(adjudication,"group_adjudications","accepted")):
            judgments = art[field]
            if not isinstance(judgments, list):
                raise PipelineError("M2 v2 PROJECT judgment coverage differs")
            seen = set()''')
replace(pipeline, '''                seen.add(gid)
    except (PipelineError, KeyError, TypeError, OSError, ValueError) as exc:
        errors.append(str(exc))
    return errors


def require_m2_external_acceptance_for_m3''', '''                seen.add(gid)
                all_inputs = set(group_records[gid]["input_ids"])
                actual = judgment.get("checked_input_ids", group_records[gid]["input_ids"])
                if (not isinstance(actual, list) or not actual or any(not isinstance(key, str) for key in actual)
                    or len(actual) != len(set(actual)) or not set(actual) <= all_inputs):
                    raise PipelineError("M2 v2 PROJECT checked input coverage is missing, duplicate or unknown")
                actual_set = set(actual)
                if gid in required and actual_set != all_inputs:
                    raise PipelineError("M2 v2 PROJECT required positive/identity review coverage differs")
                if field == "group_reviews":
                    checked[gid] = actual_set
                elif checked.get(gid) != actual_set:
                    raise PipelineError("M2 v2 PROJECT adjudication coverage differs from actual review")
            if not required <= seen or (field == "group_adjudications" and seen != set(checked)):
                raise PipelineError("M2 v2 PROJECT judgment coverage differs: required or checked groups missing")
    except (PipelineError, KeyError, TypeError, OSError, ValueError) as exc:
        errors.append(str(exc))
    return errors


def require_m2_external_acceptance_for_m3''')
replace('tests/test_m2_external_route.py', "TEST_AREA = Path('./build/test-m2-external-route')", "TEST_AREA = Path(__file__).resolve().parents[1] / 'build/test-m2-external-route'")
