#!/usr/bin/env python3
"""Compatibility view of the middle terminal-M2 mechanical projection."""

from __future__ import annotations

from typing import Any, Callable

from recall_projection_loader import load_extension_projection


def build(
    owner: Callable[..., dict[str, Any]],
    name: Callable[..., dict[str, str]],
) -> dict[str, Any]:
    """Return the pre-migration public payload without making judgments."""
    del owner, name
    return load_extension_projection("recall_middle_extension.py")
