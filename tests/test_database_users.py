"""Тесты слоя пользователей (database.py): хеширование, миграция легаси-паролей."""

import pytest


def _raw_password(db, username):
    rows = db.execute_query(
        "SELECT password FROM users WHERE username = ?", (username,), fetch=True)
    return rows[0][0] if rows else None


def test_init_creates_hashed_admin(db):
    stored = _raw_password(db, "admin")
    assert stored and stored.startswith("pbkdf2_sha256$")


def test_add_user_stores_only_hash(db):
    db.add_user("ivanov", "sup3r-pa$$w0rd", "Пользователь")
    stored = _raw_password(db, "ivanov")
    assert "sup3r" not in stored
    assert stored.startswith("pbkdf2_sha256$")
    result = db.check_user("ivanov", "sup3r-pa$$w0rd")
    assert result == [(result[0][0], "ivanov", "Пользователь")]
    assert db.check_user("ivanov", "wrong") is None
    assert db.check_user("noname", "whatever") is None


def test_check_user_never_returns_password(db):
    db.add_user("petrov", "pwd123", "Пользователь")
    (uid, uname, role), = db.check_user("petrov", "pwd123")
    assert len((uid, uname, role)) == 3
    assert "pwd123" not in str(role)


def test_legacy_plaintext_migration(db):
    """Открытый пароль из старой базы: вход возможен и конвертируется в хеш."""
    db.execute_query(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        ("legacy", "oldpassword", "Пользователь"))
    assert db.check_user("legacy", "bad") is None          # до миграции не пускает
    res = db.check_user("legacy", "oldpassword")           # успешный вход
    assert res and res[0][2] == "Пользователь"
    stored = _raw_password(db, "legacy")                   # запись смигрирована
    assert stored.startswith("pbkdf2_sha256$")
    assert db.check_user("legacy", "oldpassword")          # повторный вход по хешу
    assert db.check_user("legacy", "oldpassword\x00x") is None


def test_update_password_and_role(db):
    db.add_user("sidorov", "first", "Пользователь")
    uid = db.get_users()[-1][0] if False else \
        db.execute_query("SELECT id FROM users WHERE username='sidorov'", fetch=True)[0][0]
    db.update_user_password(uid, "second")
    assert db.check_user("sidorov", "first") is None
    assert db.check_user("sidorov", "second") is not None
    db.update_user_role(uid, "Администратор")
    assert db.get_user_by_id(uid)[2] == "Администратор"
    db.delete_user(uid)
    assert db.get_user_by_id(uid) is None


def test_get_user_by_id_hides_password(db):
    db.add_user("hidden", "secretvalue", "Пользователь")
    uid = db.execute_query("SELECT id FROM users WHERE username='hidden'", fetch=True)[0][0]
    row = db.get_user_by_id(uid)
    assert len(row) == 3
    assert "secretvalue" not in str(row)


def test_sql_injection_attempt_is_harmless(db):
    payload = "' OR '1'='1"
    db.add_user(payload, "pw", "Пользователь")
    # вход с инъекционным именем должен работать только при точном совпадении
    assert db.check_user(payload, "pw") is not None
    assert db.check_user("admin' --", "x") is None
    assert db.check_user("anything", "x' OR 1=1 --") is None
