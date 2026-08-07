import pytest

from app.storage import UnsafePathError, read_bytes, resolve_within, save_bytes


def test_resolve_within_ok(tmp_path):
    resolved = resolve_within(tmp_path, "receipt.pdf")
    assert str(resolved).startswith(str(tmp_path.resolve()))


def test_resolve_within_blocks_traversal(tmp_path):
    with pytest.raises(UnsafePathError):
        resolve_within(tmp_path, "../../etc/passwd")


def test_save_then_read_roundtrip(tmp_path):
    save_bytes(tmp_path, "a.bin", b"hello")
    assert read_bytes(tmp_path, "a.bin") == b"hello"


def test_save_is_exclusive(tmp_path):
    save_bytes(tmp_path, "a.bin", b"hello")
    with pytest.raises(FileExistsError):
        save_bytes(tmp_path, "a.bin", b"again")
