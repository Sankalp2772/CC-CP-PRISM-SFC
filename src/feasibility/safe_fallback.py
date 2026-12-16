"""Safe fallback and rollback handling when validation or bounded repair fails."""

from __future__ import annotations

from typing import Dict, Optional


def preserve_existing_or_reject(
    existing_assignments: Optional[Dict[str, str]],
) -> tuple[bool, Optional[Dict[str, str]], str]:
    """Never overwrite an existing valid placement following failed repair."""
    if existing_assignments:
        return True, dict(existing_assignments), "Preserved existing valid placement after failed repair."
    return False, None, "Admission rejected: no feasible placement and no existing valid placement."
