"""Общая фикстура для тестов: временная SQLite-база вместо боевого kanzler.db.

Каждый тест получает чистую БД в tmp_path, поэтому тесты не трогают
реальные данные и могут выполняться многократно.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture()
def db(tmp_path, monkeypatch):
    """Инициализирует свежую базу во временной папке."""
    import database

    db_file = str(tmp_path / "test_kanzler.db")
    monkeypatch.setattr(database, "DB_PATH", db_file)
    database.init_db()
    return database
