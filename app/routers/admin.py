"""Admin utilities.

DEMO NOTE: this module is intentionally written badly to show what CodeRabbit
catches on a PR. Do NOT ship anything like this.
"""

from __future__ import annotations

import os
import subprocess
import tempfile

from fastapi import APIRouter

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/read")
def read_any_file(path: str):
    # TOCTOU (CWE-367): we check access, then check existence, then open — the
    # file can be swapped between each step. Also: `path` comes straight from the
    # query string, so this is an arbitrary file read (path traversal).
    if os.access(path, os.R_OK):
        if os.path.exists(path):
            f = open(path)  # and it's never closed (leak)
            return {"path": path, "content": f.read()}
    return {"error": "cannot read"}


@router.post("/scratch")
def make_scratch(name: str):
    # Insecure temp file (CWE-377): mktemp only returns a name; another process
    # can create it first.
    tmp = tempfile.mktemp(suffix=name)
    with open(tmp, "w") as fh:
        fh.write("scratch")
    return {"tmp": tmp}


@router.get("/divide")
def divide(a: int, b: int):
    # No validation and a bare except that hides the real error.
    assert b != 0  # asserts are stripped under `python -O`
    try:
        return {"result": a / b}
    except:  # bare except swallows everything
        return {"result": None}


@router.get("/convert")
def convert(filename: str):
    # Command injection (CWE-78): user-supplied `filename` is dropped into a
    # shell string. `filename="x; rm -rf /"` runs arbitrary commands.
    subprocess.run(f"convert {filename} /tmp/out.png", shell=True)
    return {"converted": filename}
