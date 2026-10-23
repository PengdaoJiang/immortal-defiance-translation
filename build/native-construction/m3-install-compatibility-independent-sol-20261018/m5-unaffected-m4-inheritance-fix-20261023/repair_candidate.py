"""Three bounded fixes over the frozen candidate; no full source copy or install."""
from pathlib import Path
import difflib
import hashlib
import importlib.util

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
OLD = HERE.parent / "m5-unaffected-m4-inheritance-20261022"
spec = importlib.util.spec_from_file_location("frozen_m4_candidate_builder", OLD / "build_candidate.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)

def candidate_source():
    base, frozen = prior.candidate_source()
    assert hashlib.sha256(frozen.encode()).hexdigest().upper() == "BD2EDDD070922F7DB714E377FE9DE2ADC3CC2120072283ED7D9A84159ED853B5"
    source = frozen
    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old[:120]
        source = source.replace(old, new, 1)

    replace('    old_attachments, new_attachments = set(), set()\n',
            '    old_attachments, new_attachments = set(), set()\n    item_added_keys, carrier_deltas, item_added_records = {}, {}, {}\n')
    replace('''            old_keys = set(old_uses.get("additional_source_key_sha256s", []))
            new_keys = set(new_uses.get("additional_source_key_sha256s", []))
            if (not old_keys <= new_keys or any(old_uses.get(field) != new_uses.get(field)
                    for field in ("source_key_sha256s", "current_use_asset", "explicit_dependency_edges"))):
                raise PipelineError("M4 inheritance cannot remove uses or change primary use scope")
            actual_added_keys.update(new_keys - old_keys)
''', '''            mutable = {"additional_source_key_sha256s", "additional_current_source_asset",
                       "exact_scope_handoff_asset", "conditional_carrier"}
            if (not isinstance(old_uses, dict) or not isinstance(new_uses, dict)
                    or {k: v for k, v in old_uses.items() if k not in mutable}
                    != {k: v for k, v in new_uses.items() if k not in mutable}):
                raise PipelineError("M4 inheritance changes an undeclared actual-use domain")
            for uses in (old_uses, new_uses):
                values = uses.get("additional_source_key_sha256s", [])
                if (not isinstance(values, list)
                        or any(not isinstance(key, str) or not re.fullmatch(r"[A-F0-9]{64}", key) for key in values)
                        or len(set(values)) != len(values)):
                    raise PipelineError("M4 inheritance has malformed per-item additional keys")
            old_keys = set(old_uses.get("additional_source_key_sha256s", []))
            new_keys = set(new_uses.get("additional_source_key_sha256s", []))
            if not old_keys <= new_keys:
                raise PipelineError("M4 inheritance cannot remove uses or change primary use scope")
            item_added_keys[item] = new_keys - old_keys
            if old_uses.get("conditional_carrier") != new_uses.get("conditional_carrier"):
                carrier_deltas[item] = (old_uses.get("conditional_carrier"), new_uses.get("conditional_carrier"), new_records[item].get("selected_rendering_id"))
            actual_added_keys.update(new_keys - old_keys)
''')
    replace('''                projection = record.get("current_projection", {})
                anchor = projection.get("source_anchor")
                if (not linked <= changed or projection.get("item_id") not in linked
''', '''                projection = record.get("current_projection", {})
                association = record.get("association")
                if (not isinstance(association, dict) or association.get("source_key_sha256") != key
                        or unique(association.get("linked_item_ids"), r"NOM-[0-9]{6}") != linked
                        or linked != {item for item, keys in item_added_keys.items() if key in keys}):
                    raise PipelineError("M4 inheritance additional key/item association differs from its exact P declaration")
                anchor = projection.get("source_anchor")
                if (not linked <= changed or projection.get("item_id") not in linked
''')
    replace('''                added_keys.add(key)
        elif kind == "exact-P-scope-handoffs.jsonl":
''', '''                added_keys.add(key)
                for item in linked:
                    item_added_records.setdefault(item, []).append(record)
        elif kind == "exact-P-scope-handoffs.jsonl":
''')
    replace('''    return frozenset({"PROJECT-M4-PILOT", "PROJECT-M4-STYLE"}), observed
''', '''    for item, (old, new, rendering_id) in carrier_deltas.items():
        records = item_added_records.get(item, [])
        if not isinstance(new, dict) or new.get("item_id") != item or not records:
            raise PipelineError("M4 inheritance conditional carrier lacks its exact item/use binding")
        selected = {record["current_projection"].get("selected_english_main") for record in records}
        if isinstance(old, dict):
            # Existing place carrier: retain every condition, source and limit;
            # only the two main-expression mirrors follow the exact new uses.
            mirrors = {"english_main_lexeme", "raw_P_expression"}
            if ({k: v for k, v in old.items() if k not in mirrors}
                    != {k: v for k, v in new.items() if k not in mirrors}
                    or selected != {new.get("english_main_lexeme")}
                    or new.get("raw_P_expression") != new.get("english_main_lexeme")):
                raise PipelineError("M4 inheritance conditional carrier changes an undeclared condition or expression")
        elif old is None:
            # Added source-bounded carrier: reuse its existing locked source
            # row and exact actual-use pointers, not newly inferred meaning.
            if (new.get("owner_id") != items[item]["canonical_owner_id"]
                    or new.get("selected_rendering_id") != rendering_id
                    or selected != {new.get("selected_candidate")}):
                raise PipelineError("M4 inheritance conditional carrier changes item/owner/rendering")
            for record in records:
                ref = record.get("raw_source", {})
                pointer, line = ref.get("pointer"), ref.get("line_1_based")
                if (not isinstance(pointer, str) or not re.fullmatch(r"/actual_uses/[0-9]+", pointer)
                        or type(line) is not int or line < 1):
                    raise PipelineError("M4 inheritance conditional source locator is malformed")
                raw_lines = locked({key: ref.get(key) for key in ("path", "sha256")}).splitlines()
                index = int(pointer.rsplit("/", 1)[1])
                uses = new.get("actual_uses")
                if (line > len(raw_lines) or json.loads(raw_lines[line - 1]) != new
                        or not isinstance(uses, list) or index >= len(uses)
                        or uses[index] != record["current_projection"].get("actual_use")):
                    raise PipelineError("M4 inheritance conditional carrier differs from its locked source/use/conditions")
        else:
            raise PipelineError("M4 inheritance prior conditional carrier is malformed")
    return frozenset({"PROJECT-M4-PILOT", "PROJECT-M4-STYLE"}), observed
''')
    replace('''        def verify_formal_projection() -> None:
            if candidate_view is not None:
''', '''        def verify_formal_projection() -> None:
            if preserved_m4_scopes:
                for path, old in {**successor_originals, **successor_inputs}.items():
                    expected = payloads.get(path, inherited_payloads.get(path, old))
                    if path.read_bytes() != expected:
                        raise PipelineError(f"M3 retained dependency changed during installation: {path}")
            if candidate_view is not None:
''')
    compile(source, "private-m4-inheritance-three-fixes", "exec")
    return base, frozen, source

if __name__ == "__main__":
    base, frozen, source = candidate_source()
    for name, before in [("candidate.patch", base), ("three-fixes.patch", frozen)]:
        patch = ''.join(difflib.unified_diff(before.splitlines(keepends=True), source.splitlines(keepends=True),
                         fromfile="a/scripts/novel_pipeline.py", tofile="b/scripts/novel_pipeline.py"))
        (HERE / name).write_text(patch, encoding="utf-8", newline="\n")
    print(hashlib.sha256(source.encode()).hexdigest().upper())
