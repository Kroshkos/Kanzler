"""Юнит-тесты модуля security (хеширование паролей)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security import hash_password, is_hashed, needs_migration, verify_password


def test_hash_format_and_roundtrip():
    h = hash_password("секрет123")
    assert h.startswith("pbkdf2_sha256$")
    assert is_hashed(h)
    assert verify_password("секрет123", h)
    assert not verify_password("секрет124", h)
    assert not verify_password("", h)


def test_unique_salts():
    a = hash_password("same")
    b = hash_password("same")
    assert a != b  # разные соли -> разные хеши
    assert verify_password("same", a) and verify_password("same", b)


def test_legacy_plaintext_detection_and_verify():
    legacy = "plainpass"
    assert not is_hashed(legacy)
    assert needs_migration(legacy)
    assert verify_password("plainpass", legacy)
    assert not verify_password("other", legacy)
    assert not needs_migration(hash_password("x"))


def test_corrupted_hash_is_rejected():
    assert not verify_password("x", "pbkdf2_sha256$garbage")
    assert not verify_password("x", "pbkdf2_sha256$abc$ff$ff")
    assert not verify_password("x", "")
    assert not verify_password("x", None)
