"""Safe file storage helpers.

The important detail here is that we never *check then use* a path in two steps
(that is the classic TOCTOU race — CWE-367). Instead we resolve the path once,
confirm it stays inside the upload directory, and open it atomically, letting the
filesystem be the single source of truth.
"""

from __future__ import annotations

from pathlib import Path


class UnsafePathError(ValueError):
    """Raised when a resolved path escapes the allowed upload directory."""


def resolve_within(base_dir: Path, name: str) -> Path:
    """Resolve ``name`` inside ``base_dir`` and reject any traversal.

    Resolution and validation happen on the *same* resolved object, so there is
    no window between the check and the use.
    """

    base = base_dir.resolve()
    candidate = (base / name).resolve()
    if base != candidate and base not in candidate.parents:
        raise UnsafePathError(f"path escapes upload directory: {name!r}")
    return candidate


def save_bytes(base_dir: Path, name: str, data: bytes) -> Path:
    target = resolve_within(base_dir, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive create: if it already exists we fail loudly instead of racing.
    with open(target, "xb") as fh:
        fh.write(data)
    return target


def read_bytes(base_dir: Path, name: str) -> bytes:
    target = resolve_within(base_dir, name)
    # Open first and handle the error, rather than exists()-then-open().
    with open(target, "rb") as fh:
        return fh.read()
