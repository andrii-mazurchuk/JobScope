from __future__ import annotations

import hashlib


def stable_hash(*parts: str) -> str:
    """
    Make a stable short id from text parts.
    """
    joined = "||".join((p or "").strip() for p in parts)
    h = hashlib.sha256(joined.encode("utf-8")).hexdigest()
    return h[:16]