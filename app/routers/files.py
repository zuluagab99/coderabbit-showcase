"""Receipt upload/download.

Uses app.storage helpers so path handling has no check-then-use race.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import Response

from app.config import Settings, get_settings
from app.storage import UnsafePathError, read_bytes, save_bytes

router = APIRouter(prefix="/receipts", tags=["receipts"])


@router.post("/{name}", status_code=201)
async def upload_receipt(
    name: str,
    file: UploadFile,
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    try:
        save_bytes(settings.upload_dir, name, await file.read())
    except UnsafePathError:
        raise HTTPException(status_code=400, detail="invalid file name") from None
    except FileExistsError:
        raise HTTPException(status_code=409, detail="receipt already exists") from None
    return {"name": name}


@router.get("/{name}")
async def download_receipt(
    name: str,
    settings: Settings = Depends(get_settings),
) -> Response:
    try:
        data = read_bytes(settings.upload_dir, name)
    except UnsafePathError:
        raise HTTPException(status_code=400, detail="invalid file name") from None
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="receipt not found") from None
    return Response(content=data, media_type="application/octet-stream")
