"""Exact texts of one M7 reader note. Paragraph layout is not source punctuation."""
import hashlib
import json


def note_parts(value):
    if isinstance(value, str):
        parts = (value,)
    elif (isinstance(value, dict) and set(value) == {"paragraphs"}
          and isinstance(value["paragraphs"], list) and len(value["paragraphs"]) >= 2):
        parts = tuple(value["paragraphs"])
    else:
        raise ValueError("expected one reader-note text or two or more ordered paragraphs")
    if not all(isinstance(p, str) and p.strip() and "\0" not in p for p in parts):
        raise ValueError("invalid reader-note paragraph")
    return parts


def note_digest(value):
    parts = note_parts(value)
    # Hash the sequence, not a guessed separator between independently pinned texts.
    bound = parts[0] if isinstance(value, str) else json.dumps(parts, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(bound.encode("utf-8")).hexdigest()
