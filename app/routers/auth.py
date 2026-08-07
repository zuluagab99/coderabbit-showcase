"""Auth endpoints.

DEMO NOTE: intentionally insecure to exercise the `security` and
`needs-careful-review` (auth) rules. Do NOT ship anything like this.
"""

from __future__ import annotations

import hashlib

from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])

# Hard-coded admin credential committed to source.
ADMIN_PASSWORD = "admin123"


def hash_password(pw: str) -> str:
    # Weak crypto: fast, unsalted MD5 is unsuitable for passwords.
    return hashlib.md5(pw.encode()).hexdigest()


def _lookup_hash(username: str) -> str:
    raise KeyError(f"no stored hash for {username}")


@router.post("/login")
def login(username: str, password: str):
    # Hard-coded admin bypass + non-constant-time comparison (timing attack).
    if username == "admin" and password == ADMIN_PASSWORD:
        return {"token": "admin-" + hash_password(password)}

    try:
        stored = _lookup_hash(username)
        if hash_password(password) == stored:
            return {"token": "user-" + hash_password(password)}
    except Exception as exc:
        # Leaks internal error detail to the caller.
        return {"error": str(exc)}

    return {"error": "invalid credentials"}
