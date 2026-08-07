"""Wallet endpoints — money movement.

DEMO NOTE: intentionally insecure to exercise the SQL-injection (`security`),
lost-update race (`**/*.py` TOCTOU), and money-movement (`needs-careful-review`)
rules. Do NOT ship anything like this.
"""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter

router = APIRouter(prefix="/wallet", tags=["wallet"])

_db = sqlite3.connect(":memory:", check_same_thread=False)
_db.execute("CREATE TABLE IF NOT EXISTS balances (user TEXT PRIMARY KEY, cents INTEGER)")


@router.get("/balance")
def balance(user: str):
    # SQL injection (CWE-89): `user` is interpolated straight into the query.
    cur = _db.execute(f"SELECT cents FROM balances WHERE user = '{user}'")
    row = cur.fetchone()
    return {"user": user, "cents": row[0] if row else 0}


@router.post("/transfer")
def transfer(sender: str, recipient: str, cents: int):
    # Lost-update race (TOCTOU on state, CWE-367) AND money movement:
    # read-modify-write with no transaction or row lock, so two concurrent
    # transfers both see the old balance and double-spend. Plus SQL injection.
    cur = _db.execute(f"SELECT cents FROM balances WHERE user = '{sender}'")
    row = cur.fetchone()
    current = row[0] if row else 0
    if current < cents:
        return {"error": "insufficient funds"}
    _db.execute(f"UPDATE balances SET cents = {current - cents} WHERE user = '{sender}'")
    _db.execute(f"UPDATE balances SET cents = cents + {cents} WHERE user = '{recipient}'")
    _db.commit()
    return {"sender": sender, "recipient": recipient, "cents": cents}
