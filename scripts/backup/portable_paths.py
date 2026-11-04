"""Portable archive names and containment checks, independent of the host OS."""
from pathlib import Path, PureWindowsPath
import re
import unicodedata

_RESERVED = re.compile(r'^(CON|PRN|AUX|NUL|CLOCK\$|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])$', re.I)


def safe_name(name):
    if not isinstance(name, str) or not name or PureWindowsPath(name).drive or name.startswith('/'):
        raise ValueError('Unsafe archive path: ' + str(name))
    for part in name.split('/'):
        if (part in ('', '.', '..') or part.endswith((' ', '.')) or
                any(ord(c) < 32 or ord(c) == 127 or c in '\\:<>"|?*' for c in part) or
                _RESERVED.fullmatch(part.split('.')[0].rstrip(' .'))):
            raise ValueError('Unsafe archive path: ' + name)
    return name


def validate_names(names):
    """Reject duplicates, case/Unicode aliases, and file/directory conflicts."""
    nodes = {}
    for name in names:
        parts = safe_name(name).split('/')
        for i in range(1, len(parts) + 1):
            spelling = '/'.join(parts[:i])
            key = unicodedata.normalize('NFC', spelling).casefold()
            kind = 'file' if i == len(parts) else 'directory'
            previous = nodes.get(key)
            if previous and (previous != (spelling, kind) or kind == 'file'):
                raise ValueError('Portable path collision: ' + spelling)
            nodes[key] = (spelling, kind)


def destination(root, name):
    """Recheck the actual destination, including existing links/junctions."""
    root = Path(root).resolve(strict=True)
    candidate = root.joinpath(*safe_name(name).split('/'))
    resolved = candidate.resolve()
    if not resolved.is_relative_to(root) or resolved != candidate:
        raise ValueError('Restore destination escapes or aliases root: ' + name)
    current = candidate
    while current != root:
        if current.is_symlink() or (hasattr(current, 'is_junction') and current.is_junction()):
            raise ValueError('Linked restore destination: ' + name)
        current = current.parent
    return candidate
