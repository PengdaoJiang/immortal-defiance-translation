"""Explicit per-call evidence representations, never a legacy path resolver."""
from pathlib import Path
from contextlib import nullcontext
from functools import wraps

try:
    from . import editorial_delta as editorial
    from . import record_versions, judgment_references
except ImportError:
    import editorial_delta as editorial
    import record_versions, judgment_references


def _verified_read(function):
    @wraps(function)
    def read(self, *args, **kwargs):
        active = editorial._ACTIVE_READ_SCOPE.get()
        if active is not None and active.root != self.root:
            raise editorial.EditorialDeltaError("selected evidence cannot cross an active read scope")
        boundary = nullcontext() if active is not None else editorial._editorial_read_scope(self.root)
        with boundary:
            result = function(self, *args, **kwargs)
        return result
    return read


class SelectedEvidenceViews:
    """Select domain version bundles/reading files for one bounded consumer.

    Nothing is discovered from a missing path, a hash or a directory. The caller
    names every representation; its original identities bind the selected
    consumer's existing locks. No persistent index or replacement path is made.
    """
    def __init__(self, root, *, record_bundles=(), judgment_views=()):
        self.root = Path(root).resolve(strict=True)
        self.selected = {}
        self.reads = []
        for kind, paths in (("records", record_bundles), ("judgment", judgment_views)):
            for name in paths:
                name = editorial._relative(str(name)).as_posix()
                raw = editorial._inside(self.root, name).read_bytes()
                doc = editorial._json(raw)
                if kind == "records":
                    record_versions._validate(doc)
                    originals = [(v["source_path"], v, v["id"]) for v in doc["versions"]]
                else:
                    if not isinstance(doc, dict) or doc.get("kind") != judgment_references.KIND:
                        raise editorial.EditorialDeltaError("not a judgment reading representation")
                    original = doc.get("original", {})
                    originals = [(original.get("path"), original, None)]
                for original, lock, version in originals:
                    original = editorial._relative(original).as_posix()
                    if original in self.selected:
                        raise editorial.EditorialDeltaError("conflicting selected evidence representations")
                    self.selected[original] = (kind, name, lock, version)

    def _selection(self, reference):
        if not isinstance(reference, dict):
            raise editorial.EditorialDeltaError("selected evidence needs an original reference")
        selected = self.selected.get(reference.get("path"))
        if selected is None:
            return None
        kind, name, lock, version = selected
        if (not isinstance(reference.get("sha256"), str)
                or reference["sha256"].upper() != lock["sha256"].upper()
                or ("bytes" in reference and reference["bytes"] != lock["bytes"])):
            raise editorial.EditorialDeltaError("selected evidence differs from the consumer's exact lock")
        return kind, name, lock, version

    @_verified_read
    def read_document(self, reference):
        selected = self._selection(reference)
        if selected is None or selected[0] != "judgment":
            return None
        _, name, lock, _ = selected
        result = judgment_references.read_judgment_view(self.root, name,
            reference["path"], lock["sha256"], lock["bytes"])
        self.reads.append(("judgment", reference["path"]))
        return result

    @_verified_read
    def read_bytes(self, reference):
        selected = self._selection(reference)
        if selected is None:
            return None
        kind, name, lock, version = selected
        args = (self.root, name, reference["path"], lock["sha256"], lock["bytes"])
        if kind == "records":
            raw = record_versions.read_record_bundle(args[0], args[1], version, *args[2:])
        else:
            # A valid old signature alone cannot validate a changed reading file.
            self.read_document(reference)
            raw = judgment_references.read_judgment_original_bytes(*args)
        self.reads.append((kind + "-bytes", reference["path"]))
        return raw
