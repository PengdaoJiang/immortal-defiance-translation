"""Mechanical Codex receipt and artifact-link governance.

This module validates machine-verifiable facts only: canonical task identity,
receipt syntax, file hashes, chain linkage, lifecycle status, chronology, and
artifact references.  It deliberately does not judge literary reasoning or
require protocol phrases, receipt IDs, dispositions, or minimum word counts in
free-form dossiers.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import os
import re
import threading
from collections import defaultdict
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from pathlib import Path as NativePath, PurePosixPath, PureWindowsPath
from typing import Any, Callable, Iterable

try:
    from scripts.project_paths import Path, pinned_path
except ModuleNotFoundError:
    from project_paths import Path, pinned_path


ROOT = Path(__file__).resolve().parents[1]

TASK_RECEIPT_HEADER = (
    "receipt_id",
    "task_id",
    "role",
    "stage",
    "scope_id",
    "input_sha256",
    "output_path",
    "output_sha256",
    "review_of_receipt_id",
    "context_policy",
    "status",
    "created_at",
    "notes",
)
TASK_RECEIPT_ROLES = {"producer", "counter-reviewer", "adjudicator"}
CANONICAL_CODEX_TASK_ID_PATTERN = re.compile(
    r"(?:/root(?:/[a-z0-9_]+)*|"
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"
)


def is_canonical_codex_task_id(value: str) -> bool:
    """Check exact task-path or lowercase UUID syntax, not identity authenticity."""

    return bool(CANONICAL_CODEX_TASK_ID_PATTERN.fullmatch(value))


TASK_RECEIPT_CONTEXT_POLICIES = {
    "full-context",
    "isolated-context",
    "blind-review",
}
TASK_RECEIPT_STATUSES = {
    "completed",
    "accepted",
    "rework-required",
    "unresolved",
    "superseded",
    "stale",
}


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def _parse_timezone_aware_iso8601(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed


def read_dossier_subject_sha256(path: Path) -> str | None:
    """Read the governed subject digest declared by a producer dossier."""
    try:
        raw = path.read_text(encoding="utf-8")
    except (FileNotFoundError, UnicodeDecodeError, OSError):
        return None
    return _parse_dossier_subject_sha256(raw, suffix=path.suffix)


def _parse_dossier_scalar_field(raw: str, name: str) -> str | None:
    """Read one exact plain or dash-list field, not prose or an identity alias.

    Count declarations before checking their values so a malformed duplicate
    cannot disappear. A single balanced inline-code pair is presentation only.
    """
    normalized = raw.replace("\r\n", "\n").replace("\r", "\n")
    matches = re.findall(
        r"(?m)^(?:-[ \t]+)?" + re.escape(name) + r":[ \t]*([^\r\n]*)$",
        normalized,
    )
    if len(matches) != 1:
        return None
    value = matches[0].strip(" \t")
    if "`" in value:
        quoted = re.fullmatch(r"`([^`\r\n]+)`", value)
        return quoted[1] if quoted else None
    return value or None


def _matches_v07_narrow_confirmation(document, expected_producer_task_id=None):
    """Read only the observed frozen V07 two-carrier structured attestation.

    This is representation parsing, not acceptance; exact receipt/output locks,
    selected deltas, inherited whole approval and governed subject stay checked
    by the existing callers. Legacy string confirmations are unchanged.
    """
    producer = "/root/resume_m6_and_backup/produce_v07_clan_correction"
    current = "6252A5DA157D2E60B8B7624E2F5A47BAEB7DEFB8B299033764662E498F92E50B"
    successor = "25BBF9502EB3FD62A5D95BB14436782094F6C053BF6EF02089EBF42EAC7D7AA7"
    if not (type(document) is dict and type(document.get("schema_version")) is int
            and document["schema_version"] == 1 and document.get("role") == "producer"
            and document.get("stage") == "M6" and document.get("scope_id") == "TR-V07"
            and document.get("task_id") == document.get("producer_task_id") == producer
            and expected_producer_task_id in (None, producer)
            and document.get("frozen") is True and document.get("first_freeze") is True
            and _parse_timezone_aware_iso8601(document.get("first_frozen_at_utc")) is not None
            and document.get("subject_sha256") == document.get("candidate_subject_sha256") == successor
            and document.get("current_installed_subject_sha256") == current
            and document.get("scope") == {"scope_id": "TR-V07", "kind": "volume", "volume_id": "V07",
                "source_unit_ids": [f"SU-{n:06d}" for n in range(644, 875)]}):
        return False
    reading = document.get("actual_read_scope")
    confirmation = document.get("producer_confirmation")
    if not (type(reading) is dict and type(confirmation) is dict
            and reading.get("changed_carrier_units") == ["SU-000874"]
            and reading.get("changed_source_paragraph_ids") == ["SU-000874-P0024", "SU-000874-P0050"]
            and type(reading.get("complete_affected_unit_bilingual_and_final_English_paragraphs")) is int
            and reading["complete_affected_unit_bilingual_and_final_English_paragraphs"] == 57
            and type(reading.get("other_full_volume_personal_reading")) is int
            and reading["other_full_volume_personal_reading"] == 0):
        return False
    return (confirmation.get("confirmed_by") == confirmation.get("author") == producer
            and all(confirmation.get(key) is True for key in (
                "complete_own_three_final_children_personally_read_before_first_freeze",
                "complete_affected_title_and_unit_notes_read", "exact_two_after_strings_confirmed",
                "no_literary_candidate_change_after_final_English_round",
                "unchanged_valid_whole_volume_P_C_A_reading_and_judgments_inherited_not_reassigned",
                "full_scope_subject_calculation_is_identity_not_literary_reading"))
            and confirmation.get("whole_volume_13152_English_reread_by_this_author") is False
            and all(type(confirmation.get(key)) is int and confirmation[key] == 57 for key in (
                "complete_affected_SU874_bilingual_paragraphs", "separate_final_candidate_SU874_English_paragraphs"))
            and isinstance(confirmation.get("complete_own_three_final_children_readback_scope"), str)
            and bool(confirmation["complete_own_three_final_children_readback_scope"].strip()))


def _v12_p61_observed_subject(raw, expected_producer_task_id):
    """Exact original P61 representation; not an invented legacy confirmation."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate observed P61 key')
            result[key] = value
        return result
    try:
        document = json.loads(raw, object_pairs_hook=unique,
                              parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
        digest = hashlib.sha256(json.dumps(document, sort_keys=True, ensure_ascii=False,
                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()
    except (ValueError, TypeError, UnicodeError):
        return None
    if digest != '31d58585bb54ddad811f767a7277cbc67f2dcc57ee973f2833cc179d42dbfc4e' or expected_producer_task_id not in (None, '/root/resume_translation_work/v12_producer_1977'):
        return None
    return document['candidate_subject_sha256']


def _v11_p338_observed_subject(raw, expected_producer_task_id):
    """Only the exact genuine final P338 original; never a generic successor."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate observed P338 key')
            result[key] = value
        return result
    try:
        document = json.loads(raw, object_pairs_hook=unique,
                              parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
        digest = hashlib.sha256(json.dumps(document, sort_keys=True, ensure_ascii=False,
                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()
    except (ValueError, TypeError, UnicodeError):
        return None
    if digest != 'a404374a4f53ab398e56cc645257cd12f811cc33a2173c0d8b60ffce36a3dff1' or expected_producer_task_id not in (None, '/root/resume_translation_work/v11_producer_1772'):
        return None
    return document['candidate_subject_sha256']


def _v09_p102_observed_subject(raw, expected_producer_task_id):
    """Only the exact genuine final P102 original; never a generic successor."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate observed P102 key')
            result[key] = value
        return result
    try:
        document = json.loads(raw, object_pairs_hook=unique,
                              parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
        digest = hashlib.sha256(json.dumps(document, sort_keys=True, ensure_ascii=False,
                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()
    except (ValueError, TypeError, UnicodeError):
        return None
    if digest != '73005eddbdcb4a5cc33f92d1e118ad84bb3087efecf14dfb073bbb67580dec8e' or expected_producer_task_id not in (None, '/root/resume_translation_work/v09_whole_producer'):
        return None
    return document['candidate_subject_sha256']


def _parse_dossier_subject_sha256(
    raw: str, *, suffix: str, expected_producer_task_id: str | None = None,
) -> str | None:
    """Parse already-read text; bind the observed volume freeze when supplied.

    Standalone reads check that freeze's internal author confirmation only.
    Receipt readers supply the actual selected receipt's task identity.
    """
    value: Any = None
    if suffix.lower() == ".json":
        observed = _v12_p61_observed_subject(raw, expected_producer_task_id)
        if observed is not None:
            return observed
        observed = _v09_p102_observed_subject(raw, expected_producer_task_id)
        if observed is not None:
            return observed
        observed = _v11_p338_observed_subject(raw, expected_producer_task_id)
        if observed is not None:
            return observed
    if suffix.lower() == ".json":
        try:
            document = json.loads(raw)
        except json.JSONDecodeError:
            return None
        if isinstance(document, dict):
            pairs = json.loads(raw, object_pairs_hook=list)
            keys = [key for key, _ in pairs]
            if keys.count("subject_sha256") > 1:
                return None
            whole_volume_freeze = any(
                key == "role" and item == "actual whole-volume literary producer"
                for key, item in pairs
            )
            # Generic metadata is not a global format marker. Select this
            # observed dialect only with controlled V05/whole-volume context.
            producer_id = "/root/continue_m6_reading/produce_v05_volume"
            author_prefix = f"I am {producer_id}, the actual new volume Producer. "
            v05_author = any(key == "author_confirmation" and isinstance(item, str)
                             and item.startswith(author_prefix) for key, item in pairs)
            v05_producer = any(key == "producer_task_id" and item == producer_id for key, item in pairs)
            nested_scope = document.get("scope")
            v05_scope = isinstance(nested_scope, dict) and (
                nested_scope.get("scope_id") == "TR-V05" or nested_scope.get("volume_id") == "V05")
            v05_status = any(key == "status" and item == (
                "frozen Producer proposal; independent whole-volume counter-review and "
                "adjudication pending; not installed or accepted") for key, item in pairs)
            nested_subject = isinstance(document.get("candidate"), dict) and all(
                key in document["candidate"] for key in (
                    "current_installed_subject_sha256", "proposed_candidate_subject_sha256"))
            v05_freeze = (
                v05_status and (whole_volume_freeze or v05_producer or v05_scope or v05_author)
            ) or (
                (v05_producer or v05_author or (whole_volume_freeze and v05_scope))
                and (nested_subject or v05_author)
            )
            if whole_volume_freeze or v05_freeze:
                # Inspect original declarations before JSON last-wins can
                # disguise this controlled representation as a legacy one.
                def unique_object(pairs):
                    result = {}
                    for key, item in pairs:
                        if key in result:
                            raise ValueError("duplicate volume-freeze object key")
                        result[key] = item
                    return result

                try:
                    options = ({"parse_constant": lambda item: (_ for _ in ()).throw(ValueError(item))}
                               if v05_freeze else {})
                    json.loads(raw, object_pairs_hook=unique_object, **options)
                except ValueError:
                    return None
            if v05_freeze:
                # Read only the observed V05 first freeze. This is subject
                # extraction, not literary acceptance or a replacement lock.
                producer_id = "/root/continue_m6_reading/produce_v05_volume"
                scope = document.get("scope")
                candidate = document.get("candidate")
                confirmation = document.get("author_confirmation")
                frozen_text = document.get("frozen_at_utc")
                frozen = _parse_timezone_aware_iso8601(frozen_text)
                if not (
                    type(document.get("schema_version")) is int
                    and document["schema_version"] == 1
                    and document.get("role") == "actual whole-volume literary producer"
                    and document.get("stage") == "M6"
                    and document.get("producer_task_id") == producer_id
                    and document.get("formal_outlet_task_id") == "/root/continue_m6_reading"
                    and (expected_producer_task_id is None or expected_producer_task_id == producer_id)
                    and document.get("status") == (
                        "frozen Producer proposal; independent whole-volume counter-review and "
                        "adjudication pending; not installed or accepted"
                    )
                    and document.get("first_freeze") is True
                    and isinstance(frozen_text, str)
                    and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
                                     r"(?:\.[0-9]{1,6})?(?:Z|\+00:00)", frozen_text)
                    and frozen is not None and frozen.utcoffset() == timedelta(0)
                    and frozen <= datetime.now(timezone.utc) + timedelta(minutes=5)
                    and isinstance(scope, dict)
                    and scope == {"scope_id": "TR-V05", "kind": "volume", "volume_id": "V05",
                                  "source_unit_ids": [f"SU-{n:06d}" for n in range(391, 458)]}
                    and isinstance(candidate, dict)
                    and not (set(document) - {
                        "schema_version", "role", "producer_task_id", "formal_outlet_task_id", "stage",
                        "scope", "status", "first_freeze", "frozen_at_utc", "base_git_revision",
                        "observed_head_at_freeze", "selected_current_direct_input_drift_count", "outputs",
                        "candidate", "author_confirmation", "retained_required_limits", "formal_installation",
                        "whole_volume_acceptance", "M6_acceptance", "M7_started", "self_hash_policy",
                        "subject_sha256", "candidate_subject_sha256", "current_installed_subject_sha256",
                        "scope_id", "first_frozen_at_utc", "frozen", "files", "output_files",
                    })
                    and not (set(candidate) - {
                        "definition", "current_installed_subject_sha256", "proposed_candidate_subject_sha256",
                        "changed_en_count", "retained_en_count", "changed_unit_count", "changed_titles_count",
                        "changed_notes_count", "prior_installed_en_payloads_checked",
                        "prior_installed_en_payloads_unchanged_in_candidate",
                        "prior_installed_en_payloads_with_explicit_new_successor", "joint_SU408_P54_note_retained",
                    })
                    and isinstance(confirmation, str)
                    and confirmation.startswith(f"I am {producer_id}, the actual new volume Producer. ")
                    and "I read all 4267 current English paragraphs continuously, all 67 English titles "
                        "and complete note fields," in confirmation
                    and "I personally read back the complete exact four outputs, including every full "
                        "before/after, source anchor, individual reason, input identity and actual reading "
                        "selector, before this first freeze." in confirmation
                    and "I confirm these exact bytes as my own whole-volume literary proposal." in confirmation
                    and all(document.get(key) is False for key in (
                        "formal_installation", "whole_volume_acceptance", "M6_acceptance", "M7_started"))
                    and "producer_confirmation" not in document
                ):
                    return None
                value = candidate.get("proposed_candidate_subject_sha256")
                current = candidate.get("current_installed_subject_sha256")
                if not all(isinstance(item, str) and re.fullmatch(r"[A-F0-9]{64}", item)
                           for item in (value, current)):
                    return None
                # Known aliases may agree, never override the selected fields.
                aliases = {"subject_sha256": value, "candidate_subject_sha256": value,
                           "current_installed_subject_sha256": current, "scope_id": "TR-V05",
                           "first_frozen_at_utc": frozen_text, "frozen": True}
                if any(key in document and (type(document[key]) is not type(item) or document[key] != item)
                       for key, item in aliases.items()):
                    return None
                try:
                    refs = handoff_file_refs(document, kind="outputs")
                except ValueError:
                    return None
                prefix = "data/editorial/m6/v05/volume-producer-20261110/"
                if len(refs) != 4 or {row["path"] for row in refs} != {
                    prefix + name for name in ("producer-reading.md", "reading-scope.md",
                                               "changes.json", "input-locks.json")
                }:
                    return None
                return value
            if whole_volume_freeze:
                if "candidate_subject_sha256" not in document:
                    return None
            value = document.get("subject_sha256")
            if "candidate_subject_sha256" in document:
                # An equal canonical declaration cannot bypass an alias's
                # controlled shape or the new volume freeze's author binding.
                if keys.count("candidate_subject_sha256") != 1:
                    return None
                candidate = document["candidate_subject_sha256"]
                if "subject_sha256" in document and value != candidate:
                    return None
                scope = document.get("scope_id")
                confirmation = document.get("producer_confirmation")
                if document.get("role") == "producer":
                    # Keep the older TR-META/volume string-confirmation form.
                    if not (
                        document.get("stage") == "M6"
                        and isinstance(scope, str)
                        and re.fullmatch(r"TR-(?:META|V(?:0[1-9]|1[0-3]))", scope)
                        and document.get("frozen") is True
                        and ((isinstance(confirmation, str) and confirmation.strip())
                             or _matches_v07_narrow_confirmation(document, expected_producer_task_id))
                    ):
                        return None
                elif document.get("role") == "actual whole-volume literary producer":
                    # This is the retained first-freeze representation, not an
                    # inference from arbitrary status text or a new signature.
                    producer_id = document.get("producer_task_id")
                    nested_scope = document.get("scope")
                    if not (
                        type(document.get("schema_version")) is int
                        and document["schema_version"] == 1
                        and document.get("stage") == "M6"
                        and isinstance(scope, str)
                        and re.fullmatch(r"TR-V(?:0[1-9]|1[0-3])", scope)
                        and document.get("status") == (
                            "completed-and-first-frozen-producer-proposal; "
                            "independent-whole-volume-C/A-and-formal-reception-pending"
                        )
                        and _parse_timezone_aware_iso8601(document.get("first_frozen_at_utc")) is not None
                        and isinstance(producer_id, str)
                        and is_canonical_codex_task_id(producer_id)
                        and (expected_producer_task_id is None or producer_id == expected_producer_task_id)
                        and isinstance(confirmation, dict)
                        and confirmation.get("confirmed_by") == producer_id
                        and isinstance(confirmation.get("statement"), str)
                        and confirmation["statement"].strip()
                        and confirmation.get("complete_own_four_files_read_back_before_first_freeze") is True
                        and isinstance(nested_scope, dict)
                        and nested_scope.get("scope_id") == scope
                        and nested_scope.get("kind") == "volume"
                        and nested_scope.get("volume_id") == scope.removeprefix("TR-")
                    ):
                        return None
                else:
                    return None
                if not isinstance(document.get("outputs"), list) or not document["outputs"]:
                    return None
                try:
                    handoff_file_refs(document, kind="outputs")
                except ValueError:
                    return None
                value = candidate
    else:
        value = _parse_dossier_scalar_field(raw, "subject_sha256")
    return (
        value
        if isinstance(value, str) and re.fullmatch(r"[A-F0-9]{64}", value)
        else None
    )


def handoff_file_refs(document: dict[str, Any], *, kind: str) -> list[dict[str, Any]]:
    """Read observed handoff spellings; this is not literary/receipt validation.

    Select inputs or outputs explicitly, never the first truthy array. Unknown
    layouts and conflicting aliases fail visibly. Known supplementary inputs
    are included; separate output history (e.g. preserved_wip) is not output.
    """
    aliases = {"inputs": ("files", "inputs"),
               "outputs": ("files", "outputs", "output_files")}
    if kind not in aliases or not isinstance(document, dict):
        raise ValueError("handoff needs an object and explicit inputs/outputs kind")
    def index(rows):
        if not isinstance(rows, list) or not rows:
            raise ValueError("handoff collection must be a nonempty reference array")
        indexed = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("handoff reference must be an object")
            for field in ("path", "storage_path"):
                if field not in row and field == "storage_path":
                    continue
                path = row.get(field)
                if (not isinstance(path, str) or not path
                        or PureWindowsPath(path).drive or PureWindowsPath(path).root
                        or ".." in PurePosixPath(path.replace("\\", "/")).parts
                        or any(":" in part or part.rstrip(" .") != part
                               or re.fullmatch(r"(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", part)
                               for part in PureWindowsPath(path).parts)):
                    raise ValueError(f"handoff {field} must be project-relative")
            name = PurePosixPath(row["path"].replace("\\", "/")).as_posix().casefold()
            if name in indexed:
                raise ValueError("handoff contains duplicate file references")
            if not isinstance(row.get("sha256"), str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", row["sha256"]):
                raise ValueError("handoff reference needs exact SHA256")
            if "bytes" in row and (type(row["bytes"]) is not int or row["bytes"] < 0):
                raise ValueError("handoff byte count must be a nonnegative integer")
            indexed[name] = row
        return indexed
    collections = [index(document[key]) for key in aliases[kind] if key in document]
    if not collections or any(value != collections[0] for value in collections[1:]):
        raise ValueError(f"handoff has missing/conflicting {kind} aliases")
    selected = list(collections[0].values())
    if kind == "inputs":
        if "producer_output_lock" in document or "producer_outputs" in document:
            raise ValueError("special producer-edge layout needs its existing pinned reader")
        for key in ("additional_inputs", "effective_inputs"):
            if key in document:
                selected.extend(index(document[key]).values())
        index(selected)  # Supplementary duplicates/conflicts must not disappear.
    return copy.deepcopy(selected)


def verify_handoff_files(document: dict[str, Any], *, kind: str,
                         workspace_root: Path,
                         byte_reader: Callable[[str], bytes] | None = None,
                         domain_directory: Path | None = None,
                         archive_mapping: str | None = None) -> dict[str, Any]:
    """Check exactly the selected current references, without QA or rewriting.

    Historical accepted inputs must use their existing pinned reader, not a
    comparison against today's mutable files. An explicit byte_reader is the
    sole source for the original logical references; its owner supplies and
    verifies exact declared domain bindings, as for receipt readers. Missing
    declarations never fall back to the live path or a relocation index. The
    original handoff is not rewritten. Alternatively, an explicitly selected
    domain_directory reads outputs in their original relative layout. A signed
    archive-mapping output may name their already declared domain targets.
    This does not search for files or replay historical input trees, and cannot
    be used to claim that all input references have been read. No acceptance or
    cache is made.
    """
    root = Path(workspace_root).resolve(strict=True)
    if byte_reader is not None and not callable(byte_reader):
        raise ValueError("handoff byte_reader must be callable")
    refs = handoff_file_refs(document, kind=kind)
    if archive_mapping is not None and domain_directory is None:
        raise ValueError("archive mapping requires an explicit domain directory")
    if domain_directory is not None:
        if kind != "outputs" or byte_reader is not None:
            raise ValueError("domain-directory handoff reads outputs only, without another reader")
        native_root = NativePath(root)
        supplied_root = NativePath(os.path.abspath(workspace_root))

        def domain_path(value):
            candidate = NativePath(value)
            if not candidate.is_absolute():
                candidate = native_root / candidate
            elif candidate.is_relative_to(supplied_root):
                # The selected checkout may have a Windows short-name spelling.
                candidate = native_root / candidate.relative_to(supplied_root)
            candidate = NativePath(os.path.abspath(candidate))
            if not candidate.is_relative_to(native_root):
                raise ValueError("handoff domain path escapes checkout")
            relative = candidate.relative_to(native_root)
            name = relative.as_posix().casefold()
            if (not relative.parts or relative.parts[0].casefold() not in {"data", "docs", "translation"}
                    or name == "data/archive" or name.startswith("data/archive/")):
                raise ValueError("handoff domain path must select retained subject originals")
            handoff_file_refs({"files": [{"path": relative.as_posix(), "sha256": "0" * 64}]}, kind="outputs")
            cursor = native_root
            for part in relative.parts:
                cursor /= part
                if cursor.is_symlink() or getattr(cursor, "is_junction", lambda: False)():
                    raise ValueError("handoff domain path cannot use symlinks or junctions")
            return candidate

        directory = domain_path(domain_directory)
        names = [PurePosixPath(ref["path"].replace("\\", "/")) for ref in refs]
        common = names[0].parent
        while any(not name.is_relative_to(common) for name in names):
            common = common.parent
        if common == PurePosixPath("."):
            raise ValueError("domain outputs need one original package directory")
        selected = {str(name): domain_path(directory / str(name.relative_to(common))) for name in names}
        if archive_mapping is not None:
            mapping_names = [str(name) for name in names if name.name == archive_mapping]
            if len(mapping_names) != 1 or PurePosixPath(archive_mapping).name != archive_mapping:
                raise ValueError("archive mapping must be one exact signed output basename")
            mapping_name = mapping_names[0]
            mapping_ref = refs[names.index(PurePosixPath(mapping_name))]
            mapping_raw = selected[mapping_name].read_bytes()
            verify_handoff_files({"files": [mapping_ref]}, kind="outputs", workspace_root=root,
                                 byte_reader=lambda _: mapping_raw)
            mapping = json.loads(mapping_raw.decode("utf-8-sig"))
            rows = mapping.get("mapping") if isinstance(mapping, dict) else None
            if not isinstance(rows, list) or not rows:
                raise ValueError("signed archive mapping needs a nonempty mapping list")
            by_name = {str(name): ref for name, ref in zip(names, refs)}
            mapped = set()
            for row in rows:
                if not isinstance(row, dict) or not isinstance(row.get("source"), dict):
                    raise ValueError("signed archive mapping needs exact source references")
                source = handoff_file_refs({"files": [row["source"]]}, kind="outputs")[0]
                logical = str(PurePosixPath(source["path"].replace("\\", "/")))
                locked = by_name.get(logical)
                if (logical in mapped or locked is None or logical == mapping_name
                        or source["sha256"].upper() != locked["sha256"].upper()
                        or ("bytes" in source and "bytes" in locked and source["bytes"] != locked["bytes"])):
                    raise ValueError("signed archive mapping differs from the original output lock")
                target = row.get("target_path")
                handoff_file_refs({"files": [{"path": target, "sha256": source["sha256"]}]}, kind="outputs")
                selected[logical] = domain_path(target)
                mapped.add(logical)
        byte_reader = lambda name: selected[name].read_bytes()
    for ref in refs:
        if byte_reader is None:
            path = pinned_path(root / ref.get("storage_path", ref["path"]).replace("\\", "/"),
                               ref["sha256"].upper()).resolve(strict=True)
            if not path.is_relative_to(root):
                raise ValueError("handoff reference resolves outside checkout")
            raw = path.read_bytes()
        else:
            raw = byte_reader(ref["path"].replace("\\", "/"))
            if not isinstance(raw, bytes):
                raise ValueError("handoff byte_reader must return bytes")
        if _sha256_bytes(raw) != ref["sha256"].upper():
            raise ValueError(f"handoff hash mismatch: {ref['path']}")
        if "bytes" in ref and len(raw) != ref["bytes"]:
            raise ValueError(f"handoff byte count mismatch: {ref['path']}")
    return {"kind": kind, "checked_files": len(refs)}


def declared_metadata_differences(declared: dict[str, Any], actual: dict[str, Any],
                                  *, required_fields: Iterable[str] = ()) -> list[str]:
    """Compare every declared summary field, not summary vs. a larger wrapper.

    Callers keep the existing required field set. This does not compare or
    authorize literary payloads; added source metadata is not a missing claim.
    """
    if not isinstance(declared, dict) or not declared or not isinstance(actual, dict):
        raise ValueError("metadata comparison needs a nonempty summary and an object")
    if not set(required_fields) <= declared.keys():
        raise ValueError("metadata summary omits required fields")
    def exact(value):
        return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return sorted(key for key, value in declared.items()
                  if key not in actual or exact(value) != exact(actual[key]))


def stored_translation_summary(report: dict[str, Any]) -> dict[str, Any]:
    """Summarize an already saved raw translation report; never run a validator.

    A recorder wrapper must be explicitly selected by its caller. In particular
    `files` is the existing report field; absence never means zero units.
    """
    required = {"valid", "translation_files", "status_counts", "files", "errors", "warnings"}
    if not isinstance(report, dict) or not required <= report.keys():
        raise ValueError("expected saved raw translation report (files, not units)")
    rows = report["files"]
    if (not isinstance(rows, list) or type(report["translation_files"]) is not int
            or report["translation_files"] != len(rows) or type(report["valid"]) is not bool
            or not isinstance(report["status_counts"], dict)
            or not isinstance(report["errors"], list) or not isinstance(report["warnings"], list)):
        raise ValueError("translation report has inconsistent structure/counts")
    ids, statuses = set(), defaultdict(int)
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("translation report file must be an object")
        for key in ("segments", "source_paragraphs_covered", "source_paragraphs_total"):
            if type(row.get(key)) is not int or row[key] < 0:
                raise ValueError(f"translation report has invalid {key}")
        identity, status = row.get("source_unit_id"), row.get("status")
        covered, total = row["source_paragraphs_covered"], row["source_paragraphs_total"]
        if (not isinstance(identity, str) or not identity or identity in ids
                or not isinstance(status, str) or not status or covered > total
                or type(row.get("complete_source_coverage")) is not bool
                or row["complete_source_coverage"] != (covered == total)):
            raise ValueError("translation report has inconsistent identity/coverage")
        ids.add(identity)
        statuses[status] += 1
    if (any(type(count) is not int for count in report["status_counts"].values())
            or dict(statuses) != report["status_counts"] or (report["valid"] and report["errors"])):
        raise ValueError("translation report has contradictory status/error counts")
    return {"valid": report["valid"], "translation_files": len(rows),
            "segments": sum(row["segments"] for row in rows),
            "source_paragraphs_covered": sum(row["source_paragraphs_covered"] for row in rows),
            "complete_units": sum(row["complete_source_coverage"] for row in rows),
            "partial_units": sum(not row["complete_source_coverage"] for row in rows),
            "status_counts": copy.deepcopy(report["status_counts"]),
            "errors": len(report["errors"]), "warnings": len(report["warnings"])}


def receipt_output_path_is_staging(
    output_path: str, *, workspace_root: Path | None = None
) -> bool:
    """Reject staging paths after case-folded, junction-aware normalization."""
    root = workspace_root or ROOT
    try:
        candidate = (root / Path(output_path)).resolve()
    except (OSError, RuntimeError, ValueError):
        return True
    candidate_key = os.path.normcase(str(candidate))
    for staging_root in (
        root / "data" / "nomenclature" / "staging",
        root / "data" / "editorial" / "staging",
        root / "build" / "staging",
    ):
        staging_key = os.path.normcase(str(staging_root.resolve()))
        if candidate_key == staging_key or candidate_key.startswith(
            staging_key + os.sep
        ):
            return True
    return False


class ReceiptValidationDriftError(RuntimeError):
    """A read-only receipt-validation scope no longer has fixed inputs."""


class _ReceiptValidationContext:
    def __init__(self) -> None:
        self.owner = threading.get_ident()
        self.active = True
        self.results: dict[tuple[Any, ...], dict[str, Any]] = {}
        self.locks: dict[Path, tuple[Path, str | None]] = {}
        self.failure: str | None = None

    def reject(self, message: str) -> None:
        self.failure = message
        raise ReceiptValidationDriftError(message)

    def observe(self, path: Path, digest: str | None, *, resolved: Path | None = None) -> None:
        path = path.absolute()
        binding = (resolved or path.resolve(), digest)
        if path in self.locks and self.locks[path] != binding:
            self.reject(f"receipt input changed during read-only validation: {path}")
        self.locks[path] = binding

    def verify(self) -> None:
        if self.failure:
            raise ReceiptValidationDriftError(self.failure)
        for path, (resolved, expected) in self.locks.items():
            try:
                if path.resolve() != resolved:
                    self.reject(f"receipt input path changed during read-only validation: {path}")
                try:
                    actual = _sha256_bytes(path.read_bytes())
                except FileNotFoundError:
                    actual = None
                if actual != expected:
                    self.reject(f"receipt input bytes changed during read-only validation: {path}")
            except OSError as exc:
                self.reject(f"cannot recheck receipt input {path}: {exc}")


_RECEIPT_VALIDATION_CONTEXT: ContextVar[_ReceiptValidationContext | None] = ContextVar(
    "receipt_validation_context", default=None
)


def _active_receipt_context() -> _ReceiptValidationContext | None:
    scope = _RECEIPT_VALIDATION_CONTEXT.get()
    return scope if scope is not None and scope.active and scope.owner == threading.get_ident() else None


@contextmanager
def receipt_validation_context():
    """Reuse full receipt checks only in one synchronous, read-only call tree.

    The outer exit rehashes every observed registry/output, including historical
    outputs. Never surround installation or any other input-changing operation.
    """
    if _active_receipt_context() is not None:
        yield
        return
    scope = _ReceiptValidationContext()
    token = _RECEIPT_VALIDATION_CONTEXT.set(scope)
    try:
        yield
        scope.verify()
    finally:
        scope.active = False
        scope.results.clear()
        scope.locks.clear()
        _RECEIPT_VALIDATION_CONTEXT.reset(token)


def validate_task_receipts(
    receipt_path: Path | None = None,
    *,
    workspace_root: Path | None = None,
    byte_reader: Callable[[str], bytes] | None = None,
) -> dict[str, Any]:
    """Run full output validation, optionally from exact frozen bindings.

    A byte_reader is the sole source for the registry and every output. Its
    owner must verify the frozen bindings before exposing the result. It never
    shares the live-file context cache; the default live behavior is unchanged.
    """
    if byte_reader is not None:
        if not callable(byte_reader):
            raise ValueError("receipt byte_reader must be callable")
        return _validate_task_receipts_uncached(
            receipt_path, workspace_root=workspace_root, byte_reader=byte_reader,
        )
    scope = _active_receipt_context()
    if scope is None:
        return _validate_task_receipts_uncached(receipt_path, workspace_root=workspace_root)
    root = workspace_root or ROOT
    path = receipt_path or (root / "data" / "governance" / "task-receipts.tsv")
    key = (root.resolve(), path.absolute())
    if key not in scope.results:
        scope.results[key] = _validate_task_receipts_uncached(path, workspace_root=root)
    # No caller can modify the private validated result used by another consumer.
    return copy.deepcopy(scope.results[key])


def validate_selected_task_receipts(
    receipt_ids: Iterable[str],
    receipt_path: Path | None = None,
    *,
    workspace_root: Path | None = None,
    byte_reader: Callable[[str], bytes] | None = None,
    include_review_ancestors: bool = False,
) -> dict[str, Any]:
    """Check all registry structure, but read only explicitly selected outputs.

    This is not full-registry output validation. The report names its exact
    byte-validation coverage; receipt consumers must reject uncovered IDs.
    Selection is not cached and never grants acceptance by itself.
    An explicit byte_reader receives project-relative logical paths for the
    registry and selected dossiers. It is the sole byte source, not a fallback;
    its owner must recheck the frozen bindings before exposing the result.

    With include_review_ancestors, expand only the registry's explicit
    review_of_receipt_id edges in the same parsed byte version. Callers must
    also select any other inherited dependency; status alone neither selects
    nor excludes it. This does not discover artifact attachments or confer
    chain acceptance: consumers still check scope, subject and distinct roles.
    receipt_count/accepted_chains describe registry metadata, not output-check
    coverage; only validated_output_receipt_ids names byte-checked outputs.
    """
    if isinstance(receipt_ids, (str, bytes)):
        raise ValueError("selected receipt IDs must be a collection, not a string")
    if byte_reader is not None and not callable(byte_reader):
        raise ValueError("selected receipt byte_reader must be callable")
    if not isinstance(include_review_ancestors, bool):
        raise ValueError("include_review_ancestors must be a boolean")
    selected = tuple(receipt_ids)
    if any(not isinstance(value, str) or not re.fullmatch(r"RCP-[0-9]{8}-[0-9]{4}", value)
           for value in selected):
        raise ValueError("selected receipt IDs must be canonical receipt IDs")
    return _validate_task_receipts_uncached(
        receipt_path, workspace_root=workspace_root,
        selected_receipt_ids=frozenset(selected),
        byte_reader=byte_reader,
        include_review_ancestors=include_review_ancestors,
    )


def _validate_task_receipts_uncached(
    receipt_path: Path | None = None,
    *,
    workspace_root: Path | None = None,
    selected_receipt_ids: frozenset[str] | None = None,
    byte_reader: Callable[[str], bytes] | None = None,
    include_review_ancestors: bool = False,
) -> dict[str, Any]:
    """Validate Codex production -> counter-review -> adjudication receipts."""
    root = workspace_root or ROOT
    path = receipt_path or (root / "data" / "governance" / "task-receipts.tsv")
    # Frozen logical paths are not live files. Their owner verifies the chosen
    # physical bindings; do not add old paths to a surrounding live-read scope.
    scope = _active_receipt_context() if byte_reader is None else None
    errors: list[str] = []
    validated_outputs: set[str] = set()
    registry_sha256: str | None = None
    requested_receipt_ids = selected_receipt_ids

    def resolve_input(candidate: Path) -> Path:
        return candidate.resolve() if byte_reader is None else Path(os.path.abspath(candidate))

    def read_bound(candidate: Path) -> bytes:
        relative = resolve_input(candidate).relative_to(root.resolve()).as_posix()
        raw = byte_reader(relative)
        if not isinstance(raw, bytes):
            raise ValueError("selected receipt byte_reader must return bytes")
        return raw

    def report(result: dict[str, Any]) -> dict[str, Any]:
        if selected_receipt_ids is not None:
            result["output_scope"] = "selected"
            result["validated_output_receipt_ids"] = sorted(validated_outputs)
            result["registry_sha256"] = registry_sha256
            if include_review_ancestors:
                result["requested_output_receipt_ids"] = sorted(requested_receipt_ids)
        return result

    try:
        if scope is None and selected_receipt_ids is None and byte_reader is None:
            with path.open("r", encoding="utf-8", newline="") as handle:
                raw_rows = list(csv.reader(handle, delimiter="\t"))
        else:
            resolved = resolve_input(path)
            raw_registry = path.read_bytes() if byte_reader is None else read_bound(path)
            registry_sha256 = _sha256_bytes(raw_registry)
            if scope is not None:
                scope.observe(path, registry_sha256, resolved=resolved)
            raw_rows = list(csv.reader(io.StringIO(raw_registry.decode("utf-8"), newline=""), delimiter="\t"))
    except FileNotFoundError:
        if scope is not None:
            scope.observe(path, None)
        return report({
            "valid": False,
            "receipt_count": 0,
            "accepted_chains": 0,
            "by_id": {},
            "errors": [f"required Codex task receipt registry is missing: {path}"],
        })
    if not raw_rows or tuple(raw_rows[0]) != TASK_RECEIPT_HEADER:
        return report({
            "valid": False,
            "receipt_count": 0,
            "accepted_chains": 0,
            "by_id": {},
            "errors": [f"{path.name}: header must be {list(TASK_RECEIPT_HEADER)}"],
        })
    if include_review_ancestors and selected_receipt_ids is not None:
        # Expand from these exact registry bytes before reading any dossiers.
        # Duplicate/malformed rows and cycles still fail the normal structural
        # checks below; visiting each ID once also bounds corrupt graphs.
        parents: defaultdict[str, set[str]] = defaultdict(set)
        parent_column = TASK_RECEIPT_HEADER.index("review_of_receipt_id")
        for values in raw_rows[1:]:
            if len(values) == len(TASK_RECEIPT_HEADER) and values[parent_column]:
                parents[values[0]].add(values[parent_column])
        expanded = set(selected_receipt_ids)
        pending = list(expanded)
        while pending:
            for parent_id in parents[pending.pop()] - expanded:
                expanded.add(parent_id)
                pending.append(parent_id)
        selected_receipt_ids = frozenset(expanded)
    by_id: dict[str, dict[str, Any]] = {}
    output_owners: dict[str, str] = {}
    dossier_reads: dict[Path, tuple[str | None, str | None]] = {}

    def read_dossier_once(output_path: Path) -> tuple[str | None, str | None]:
        # This cache belongs only to this validation call. Hash, readability,
        # and subject parsing must describe the same bytes, even if a file
        # changes after that read; the next validation always reads it anew.
        if output_path not in dossier_reads:
            actual_hash = None
            readable_text = None
            raw = None
            if byte_reader is not None:
                try:
                    raw = read_bound(output_path)
                except FileNotFoundError:
                    pass
            elif output_path.exists():
                raw = output_path.read_bytes()
            if raw is not None:
                actual_hash = _sha256_bytes(raw)
                try:
                    readable_text = raw.decode("utf-8")
                except UnicodeDecodeError:
                    pass
                else:
                    # Match Path.read_text's universal-newline handling.
                    readable_text = readable_text.replace("\r\n", "\n").replace("\r", "\n")
            dossier_reads[output_path] = (actual_hash, readable_text)
            if scope is not None:
                scope.observe(output_path, actual_hash)
        return dossier_reads[output_path]

    validation_now = datetime.now(timezone.utc)
    maximum_clock_skew = timedelta(minutes=5)
    for row_number, values in enumerate(raw_rows[1:], start=2):
        prefix = f"{path.name}:{row_number}"
        if len(values) != len(TASK_RECEIPT_HEADER):
            errors.append(f"{prefix}: expected {len(TASK_RECEIPT_HEADER)} fields")
            continue
        row: dict[str, Any] = dict(
            zip(TASK_RECEIPT_HEADER, values, strict=True)
        )
        receipt_id = row["receipt_id"]
        row_error_start = len(errors)
        check_output = selected_receipt_ids is None or receipt_id in selected_receipt_ids
        selected_subject_path: Path | None = None
        if not re.fullmatch(r"RCP-[0-9]{8}-[0-9]{4}", receipt_id):
            errors.append(f"{prefix}: invalid receipt_id {receipt_id!r}")
        elif receipt_id in by_id:
            errors.append(f"{prefix}: duplicate receipt_id {receipt_id}")
        by_id[receipt_id] = row
        if not is_canonical_codex_task_id(row["task_id"]):
            errors.append(
                f"{prefix}: task_id must be a canonical /root Codex task path "
                "or lowercase UUID"
            )
        if row["role"] not in TASK_RECEIPT_ROLES:
            errors.append(f"{prefix}: invalid role {row['role']!r}")
        if not re.fullmatch(r"M[0-7]", row["stage"]):
            errors.append(f"{prefix}: stage must be a canonical milestone ID M0-M7")
        if not row["scope_id"].strip():
            errors.append(f"{prefix}: scope_id is required")
        for field_name in ("input_sha256", "output_sha256"):
            if not re.fullmatch(r"[A-F0-9]{64}", row[field_name]):
                errors.append(f"{prefix}: invalid {field_name}")
        output_value = row["output_path"]
        path_error_start = len(errors)
        if (
            not output_value
            or "\\" in output_value
            or Path(output_value).is_absolute()
        ):
            errors.append(f"{prefix}: output_path must be workspace-relative")
        else:
            output_path = resolve_input(root / output_value)
            try:
                output_path.relative_to(root.resolve())
            except ValueError:
                errors.append(f"{prefix}: output_path escapes the workspace")
            else:
                if output_path.suffix.lower() not in {".md", ".json"}:
                    errors.append(f"{prefix}: output_path must be a readable dossier")
                relative_output = output_path.relative_to(root.resolve()).as_posix()
                if not relative_output.startswith(("data/", "docs/")):
                    errors.append(
                        f"{prefix}: output dossier must be under data/ or docs/"
                    )
                if output_path == resolve_input(path):
                    errors.append(f"{prefix}: receipt registry cannot be its own output")
                prior_owner = output_owners.get(relative_output)
                if prior_owner is not None and prior_owner != receipt_id:
                    errors.append(
                        f"{prefix}: output_path is already owned by receipt {prior_owner}"
                    )
                output_owners[relative_output] = receipt_id
                if check_output and (selected_receipt_ids is None or len(errors) == path_error_start):
                    selected_subject_path = output_path
                    actual_hash, readable_text = read_dossier_once(output_path)
                    if scope is not None:
                        scope.observe(root / output_value, actual_hash, resolved=output_path)
                    if actual_hash != row["output_sha256"]:
                        errors.append(f"{prefix}: output dossier is missing or has drifted")
                    if actual_hash is not None:
                        if readable_text is None:
                            errors.append(
                                f"{prefix}: output dossier must be readable UTF-8"
                            )
                        elif not readable_text.strip():
                            errors.append(f"{prefix}: output dossier must not be empty")
        if row["context_policy"] not in TASK_RECEIPT_CONTEXT_POLICIES:
            errors.append(
                f"{prefix}: invalid context_policy {row['context_policy']!r}"
            )
        if row["status"] not in TASK_RECEIPT_STATUSES:
            errors.append(f"{prefix}: invalid status {row['status']!r}")
        if not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",
            row["created_at"],
        ):
            errors.append(f"{prefix}: created_at must be UTC RFC-3339 with seconds")
        else:
            created_at = _parse_timezone_aware_iso8601(row["created_at"])
            if created_at is None:
                errors.append(f"{prefix}: created_at is not a real UTC timestamp")
            else:
                row["_created_at_datetime"] = created_at
                if created_at > validation_now + maximum_clock_skew:
                    errors.append(f"{prefix}: created_at is implausibly in the future")
        role = row["role"]
        if role == "producer" and check_output:
            subject_path = (
                resolve_input(root / output_value)
                if output_value and not Path(output_value).is_absolute()
                else None
            )
            if selected_receipt_ids is not None:
                subject_path = selected_subject_path
            subject_digest = None
            if subject_path is not None:
                try:
                    _, subject_text = read_dossier_once(subject_path)
                except OSError:
                    subject_text = None
                if subject_text is not None:
                    subject_digest = _parse_dossier_subject_sha256(
                        subject_text, suffix=subject_path.suffix,
                        expected_producer_task_id=row["task_id"],
                    )
            if subject_digest is None:
                errors.append(
                    f"{prefix}: producer dossier must declare exactly one subject_sha256"
                )
            row["_subject_sha256"] = subject_digest or ""
        if role == "producer":
            if row["review_of_receipt_id"]:
                errors.append(f"{prefix}: producer cannot review another receipt")
            # A bounded producer may receive controlled inputs without the
            # dispatcher's conversation. Preserve that actual context instead
            # of forcing a false full-context declaration into its receipt.
            if row["context_policy"] not in {"full-context", "isolated-context"}:
                errors.append(f"{prefix}: producer must use full or isolated context")
            if row["status"] not in {"completed", "superseded", "stale"}:
                errors.append(f"{prefix}: invalid producer status")
        elif role == "counter-reviewer":
            if not row["review_of_receipt_id"]:
                errors.append(
                    f"{prefix}: counter-reviewer must name the producer receipt"
                )
            # Independence is proven by task identity and the hash-locked edge.
            # The declared context policy records actual context, not a prose test.
            if row["context_policy"] not in TASK_RECEIPT_CONTEXT_POLICIES:
                errors.append(f"{prefix}: counter-review has invalid context policy")
            if row["status"] not in {"completed", "superseded", "stale"}:
                errors.append(f"{prefix}: invalid counter-reviewer status")
        elif role == "adjudicator":
            if not row["review_of_receipt_id"]:
                errors.append(
                    f"{prefix}: adjudicator must name the counter-review receipt"
                )
            if row["context_policy"] != "full-context":
                errors.append(f"{prefix}: adjudicator must reconcile with full-context")
            if row["status"] not in {
                "accepted",
                "rework-required",
                "unresolved",
                "superseded",
                "stale",
            }:
                errors.append(f"{prefix}: invalid adjudicator status")
        if check_output and len(errors) == row_error_start:
            validated_outputs.add(receipt_id)
    children_by_parent: defaultdict[str, list[str]] = defaultdict(list)
    for receipt_id, row in by_id.items():
        parent_id = row["review_of_receipt_id"]
        if not parent_id:
            continue
        children_by_parent[parent_id].append(receipt_id)
        parent = by_id.get(parent_id)
        if parent is None:
            errors.append(f"{path.name}: {receipt_id} reviews unknown {parent_id}")
            continue
        expected_parent_role = (
            "producer" if row["role"] == "counter-reviewer" else "counter-reviewer"
        )
        if parent["role"] != expected_parent_role:
            errors.append(f"{path.name}: {receipt_id} reviews the wrong role")
        if (row["stage"], row["scope_id"]) != (
            parent["stage"],
            parent["scope_id"],
        ):
            errors.append(f"{path.name}: {receipt_id} changes stage or scope")
        if row["input_sha256"] != parent["output_sha256"]:
            errors.append(f"{path.name}: {receipt_id} input hash breaks the chain")
        child_created_at = row.get("_created_at_datetime")
        parent_created_at = parent.get("_created_at_datetime")
        if (
            isinstance(child_created_at, datetime)
            and isinstance(parent_created_at, datetime)
            and child_created_at < parent_created_at
        ):
            errors.append(
                f"{path.name}: {receipt_id} predates upstream receipt {parent_id}"
            )
        lifecycle_statuses = {"stale", "superseded"}
        if (
            row["status"] in lifecycle_statuses
            or parent["status"] in lifecycle_statuses
        ) and row["status"] != parent["status"]:
            errors.append(
                f"{path.name}: lifecycle status must agree across receipt edge "
                f"{parent_id} -> {receipt_id}"
            )
        # Registry edge + input hash bind the exact upstream bytes; free prose is
        # not parsed for receipt IDs, lifecycle words, or adjudication language.
    for parent_id, child_ids in sorted(children_by_parent.items()):
        if len(child_ids) > 1:
            errors.append(
                f"{path.name}: {parent_id} has multiple downstream review children "
                f"{child_ids}; rework requires a new producer and a new chain"
            )
    accepted_chains = sum(
        row["role"] == "adjudicator" and row["status"] == "accepted"
        for row in by_id.values()
    )
    if selected_receipt_ids is not None:
        for receipt_id in sorted(selected_receipt_ids - by_id.keys()):
            errors.append(f"{path.name}: selected receipt ID is unknown: {receipt_id}")
    return report({
        "valid": not errors,
        "receipt_count": len(by_id),
        "accepted_chains": accepted_chains,
        "by_id": by_id,
        "errors": errors,
    })


def _uncovered_receipt_outputs(receipts: dict[str, Any], receipt_ids: Iterable[str]) -> list[str]:
    """A scoped report cannot stand in for verification of other dossiers."""
    if receipts.get("output_scope") != "selected":
        return []
    if not receipts.get("valid"):
        return ["selected receipt validation is invalid"]
    covered = set(receipts.get("validated_output_receipt_ids", ()))
    missing = sorted(set(receipt_ids) - covered)
    return ["receipt outputs were not validated in this selection: " + ", ".join(missing)] if missing else []


def validate_receipt_chain(
    receipts: dict[str, Any],
    *,
    producer_receipt_id: str,
    review_receipt_id: str,
    adjudication_receipt_id: str,
    stage: str,
    scope_id: str,
    dossier_path: str,
    adjudication_status: str = "accepted",
    subject_sha256: str | None = None,
) -> list[str]:
    """Return chain errors without pretending to evaluate literary judgment."""
    errors: list[str] = []
    if not receipts.get("valid"):
        return ["task receipt registry is invalid"]
    by_id = receipts.get("by_id", {})
    ids = (producer_receipt_id, review_receipt_id, adjudication_receipt_id)
    if not all(isinstance(value, str) and value for value in ids):
        return ["producer, counter-review, and adjudication receipts are required"]
    coverage_errors = _uncovered_receipt_outputs(receipts, ids)
    if coverage_errors:
        return coverage_errors
    rows = [by_id.get(value) for value in ids]
    if any(row is None for row in rows):
        return ["one or more task receipt IDs are unknown"]
    producer, reviewer, adjudicator = rows
    assert producer is not None and reviewer is not None and adjudicator is not None
    if [producer["role"], reviewer["role"], adjudicator["role"]] != [
        "producer",
        "counter-reviewer",
        "adjudicator",
    ]:
        errors.append("receipt roles must be producer -> counter-reviewer -> adjudicator")
    if len({producer["task_id"], reviewer["task_id"], adjudicator["task_id"]}) != 3:
        errors.append(
            "production, counter-review, and adjudication require distinct Codex tasks"
        )
    if any(row["stage"] != stage or row["scope_id"] != scope_id for row in rows):
        errors.append("receipt chain stage or scope does not match the governed artifact")
    if reviewer["review_of_receipt_id"] != producer_receipt_id:
        errors.append("counter-review receipt does not review the producer receipt")
    if adjudicator["review_of_receipt_id"] != review_receipt_id:
        errors.append("adjudication receipt does not review the counter-review receipt")
    if producer["status"] != "completed" or reviewer["status"] != "completed":
        errors.append("producer and counter-review receipts must be completed")
    if adjudicator["status"] != adjudication_status:
        errors.append(
            f"adjudicator disposition must be {adjudication_status}, "
            f"not {adjudicator['status']}"
        )
    if len(
        {producer["output_path"], reviewer["output_path"], adjudicator["output_path"]}
    ) != 3:
        errors.append("production, counter-review, and adjudication outputs must be distinct")
    if producer["output_path"] != dossier_path:
        errors.append("dossier_path must identify the producer's literary dossier")
    if subject_sha256 is not None and producer.get("_subject_sha256") != subject_sha256:
        errors.append("producer dossier subject_sha256 does not match the governed payload")
    return errors


def validate_producer_receipt(
    receipts: dict[str, Any],
    *,
    producer_receipt_id: str,
    stage: str,
    scope_id: str,
    dossier_path: str,
    subject_sha256: str | None = None,
) -> list[str]:
    coverage_errors = _uncovered_receipt_outputs(receipts, (producer_receipt_id,))
    if coverage_errors:
        return coverage_errors
    row = receipts.get("by_id", {}).get(producer_receipt_id)
    if row is None:
        return ["producer receipt is missing or unknown"]
    errors: list[str] = []
    if row["role"] != "producer" or row["status"] != "completed":
        errors.append("producer receipt is not a completed production task")
    if row["stage"] != stage or row["scope_id"] != scope_id:
        errors.append("producer receipt stage or scope does not match")
    if row["output_path"] != dossier_path:
        errors.append("dossier_path must identify the producer's output")
    if subject_sha256 is not None and row.get("_subject_sha256") != subject_sha256:
        errors.append("producer dossier subject_sha256 does not match the governed payload")
    return errors


def validate_task_receipt_role(
    receipts: dict[str, Any],
    *,
    receipt_id: str,
    role: str,
    stage: str,
    scope_id: str,
    allowed_statuses: set[str],
) -> list[str]:
    """Validate a single receipt reference without treating it as acceptance."""
    coverage_errors = _uncovered_receipt_outputs(receipts, (receipt_id,))
    if coverage_errors:
        return coverage_errors
    row = receipts.get("by_id", {}).get(receipt_id)
    if row is None:
        return ["task receipt is missing or unknown"]
    errors: list[str] = []
    if row["role"] != role:
        errors.append(f"task receipt must have role {role}")
    if row["status"] not in allowed_statuses:
        errors.append(
            "task receipt status must be one of " + ", ".join(sorted(allowed_statuses))
        )
    if row["stage"] != stage or row["scope_id"] != scope_id:
        errors.append("task receipt stage or scope does not match")
    return errors


def validate_adjudication_receipt(
    receipts: dict[str, Any],
    *,
    adjudication_receipt_id: str,
    stage: str,
    scope_id: str,
    subject_sha256: str | None = None,
) -> list[str]:
    """Resolve and validate the full chain behind one accepted adjudication ID."""
    by_id = receipts.get("by_id", {})
    adjudicator = by_id.get(adjudication_receipt_id)
    if adjudicator is None:
        return ["adjudication receipt is missing or unknown"]
    review_receipt_id = adjudicator.get("review_of_receipt_id", "")
    reviewer = by_id.get(review_receipt_id)
    if reviewer is None:
        return ["adjudication receipt does not resolve to a counter-review receipt"]
    producer_receipt_id = reviewer.get("review_of_receipt_id", "")
    producer = by_id.get(producer_receipt_id)
    if producer is None:
        return ["counter-review receipt does not resolve to a producer receipt"]
    return validate_receipt_chain(
        receipts,
        producer_receipt_id=producer_receipt_id,
        review_receipt_id=review_receipt_id,
        adjudication_receipt_id=adjudication_receipt_id,
        stage=stage,
        scope_id=scope_id,
        dossier_path=producer.get("output_path", ""),
        subject_sha256=subject_sha256,
    )


def resolve_accepted_receipt_scope(
    receipts: dict[str, Any],
    *,
    stage: str,
    scope_id: str,
    subject_sha256: str | None = None,
) -> dict[str, Any]:
    """Resolve the one current accepted chain for a milestone scope."""
    candidates = [
        receipt_id
        for receipt_id, row in receipts.get("by_id", {}).items()
        if row.get("role") == "adjudicator"
        and row.get("status") == "accepted"
        and row.get("stage") == stage
        and row.get("scope_id") == scope_id
    ]
    errors: list[str] = []
    if len(candidates) != 1:
        errors.append(
            f"expected exactly one accepted adjudication for {stage}/{scope_id}, "
            f"found {len(candidates)}"
        )
    elif receipts.get("valid"):
        errors.extend(
            validate_adjudication_receipt(
                receipts,
                adjudication_receipt_id=candidates[0],
                stage=stage,
                scope_id=scope_id,
                subject_sha256=subject_sha256,
            )
        )
    else:
        errors.append("task receipt registry is invalid")
    return {
        "valid": not errors,
        "adjudication_receipt_id": candidates[0] if len(candidates) == 1 else None,
        "errors": errors,
    }


def validate_codex_artifact_receipts(
    document: dict[str, Any],
    receipts: dict[str, Any],
    *,
    stage: str,
    scope_id: str,
    producer_required: bool = False,
    review_required: bool = False,
    acceptance_required: bool = False,
    validate_references: bool = True,
    subject_sha256: str | None = None,
) -> dict[str, Any]:
    """Validate receipt references without evaluating the literary artifact."""
    errors: list[str] = []
    receipt_ids: dict[str, str] = {}
    roles = {
        "producer_receipt_id": "producer",
        "review_receipt_id": "counter-reviewer",
        "adjudication_receipt_id": "adjudicator",
    }
    for field_name in roles:
        value = document.get(field_name)
        if value is None:
            receipt_ids[field_name] = ""
        elif not isinstance(value, str):
            errors.append(f"{field_name} must be null or a Codex receipt ID")
            receipt_ids[field_name] = ""
        else:
            normalized = value.strip()
            receipt_ids[field_name] = normalized
            if value != normalized:
                errors.append(f"{field_name} must not contain surrounding whitespace")
            if not re.fullmatch(r"RCP-[0-9]{8}-[0-9]{4}", normalized):
                errors.append(f"{field_name} must match RCP-YYYYMMDD-NNNN")

    dossier_value = document.get("dossier_path")
    if dossier_value is None:
        dossier_path = ""
    elif not isinstance(dossier_value, str):
        errors.append("dossier_path must be null or a repository-relative path")
        dossier_path = ""
    else:
        dossier_path = dossier_value.strip()
        if dossier_value != dossier_path:
            errors.append("dossier_path must not contain surrounding whitespace")
        if not re.fullmatch(r"(?:data|docs)/.+", dossier_path):
            errors.append("dossier_path must be a non-empty data/ or docs/ path")

    producer_id = receipt_ids["producer_receipt_id"]
    review_id = receipt_ids["review_receipt_id"]
    adjudication_id = receipt_ids["adjudication_receipt_id"]
    if (review_id or adjudication_id) and not producer_id:
        errors.append("downstream receipts require producer_receipt_id")
    if adjudication_id and not review_id:
        errors.append("adjudication_receipt_id requires review_receipt_id")
    if (producer_id or review_id or adjudication_id) and not dossier_path:
        errors.append("receipt references require dossier_path")
    if dossier_path and not producer_id:
        errors.append("dossier_path requires producer_receipt_id")

    if producer_required and not producer_id:
        errors.append("producer_receipt_id is required at this workflow stage")
    if review_required and not review_id:
        errors.append("review_receipt_id is required at this workflow stage")
    if acceptance_required and not adjudication_id:
        errors.append("adjudication_receipt_id is required for acceptance")

    if validate_references and not acceptance_required and producer_id and dossier_path:
        errors.extend(
            validate_producer_receipt(
                receipts,
                producer_receipt_id=producer_id,
                stage=stage,
                scope_id=scope_id,
                dossier_path=dossier_path,
                subject_sha256=subject_sha256,
            )
        )
    if validate_references and not acceptance_required and review_id:
        errors.extend(
            validate_task_receipt_role(
                receipts,
                receipt_id=review_id,
                role="counter-reviewer",
                stage=stage,
                scope_id=scope_id,
                allowed_statuses={"completed"},
            )
        )
        review_row = receipts.get("by_id", {}).get(review_id)
        if review_row is not None and review_row.get("review_of_receipt_id") != producer_id:
            errors.append("review_receipt_id does not review producer_receipt_id")
    if validate_references and adjudication_id and not acceptance_required:
        errors.extend(
            validate_task_receipt_role(
                receipts,
                receipt_id=adjudication_id,
                role="adjudicator",
                stage=stage,
                scope_id=scope_id,
                allowed_statuses={"accepted", "rework-required", "unresolved"},
            )
        )
        adjudication_row = receipts.get("by_id", {}).get(adjudication_id)
        if (
            adjudication_row is not None
            and adjudication_row.get("review_of_receipt_id") != review_id
        ):
            errors.append("adjudication_receipt_id does not review review_receipt_id")

    chain_errors: list[str] = []
    if acceptance_required:
        chain_errors = validate_receipt_chain(
            receipts,
            producer_receipt_id=producer_id,
            review_receipt_id=review_id,
            adjudication_receipt_id=adjudication_id,
            stage=stage,
            scope_id=scope_id,
            dossier_path=dossier_path,
            subject_sha256=subject_sha256,
        )
        errors.extend(chain_errors)
    return {
        "valid": not errors,
        "producer_receipt_present": bool(producer_id),
        "review_receipt_present": bool(review_id),
        "adjudication_receipt_present": bool(adjudication_id),
        "receipt_chain_accepted": bool(
            acceptance_required
            and receipts.get("valid")
            and not chain_errors
            and not errors
        ),
        "errors": errors,
    }
