#!/usr/bin/env python3
"""Construction-time facade for the trusted M2 recall projection loader.

Formal acceptance imports :mod:`scripts.m2_recall_projection` directly and
must not execute this candidate-local module.
"""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import m2_recall_projection as _implementation  # noqa: E402


load_effective_projection = _implementation.load_effective_projection
load_extension_projection = _implementation.load_extension_projection
producer_adoption_root_lock = _implementation.producer_adoption_root_lock
projection_family_keys = _implementation.projection_family_keys
validate_producer_adoption = _implementation.validate_producer_adoption


__all__ = [
    "load_effective_projection",
    "load_extension_projection",
    "producer_adoption_root_lock",
    "projection_family_keys",
    "validate_producer_adoption",
]
