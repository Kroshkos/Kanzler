"""Тесты лёгкой миграции схемы и единого источника констант.

Проверяют рекомендации из этапа рефакторинга:
1) migrate_schema() добавляет недостающие колонки в старые БД и идемпотентна;
2) ensure_column отклоняет некорректные идентификаторы (защита от инъекций);
3) EDITABLE_STUDENT_FIELDS (constants.py) полностью входит в белый список
   STUDENT_FIELDS (database.py) — страницы редактирования не могут обратиться
   к колонке, которой нет в списке разрешённых.
"""

import sqlite3

import pytest


@pytest.fixture()
def legacy_db(tmp_path, monkeypatch):
    """База БЕЗ init_db: позволяет вручную создать «старую» схему students."""
    import database
    db_file = str(tmp_path / "legacy_kanzler.db")
    monkeypatch.setattr(database, "DB_PATH", db_file)
    return database


def _create_legacy_students(db, missing_columns):
    """Создаёт таблицу students в стиле старой базы — без части колонок."""
    conn = sqlite3.connect(db.DB_PATH)
    cols = [c for c in db.STUDENT_FIELDS if c not in missing_columns]
    col_defs = ", ".join(f'"{c}" TEXT' for c in cols)
    conn.execute(f"CREATE TABLE students (id INTEGER PRIMARY KEY AUTOINCREMENT, {col_defs})")
    conn.commit()
    conn.close()


def test_migrate_schema_adds_missing_columns(legacy_db):
    db = legacy_db
    missing = {"ld_vb_period_of_service", "rd_other_info"}
    _create_legacy_students(db, missing)

    added = db.migrate_schema()

    assert missing <= set(added)
    present = db.table_columns("students")
    assert set(db.STUDENT_FIELDS) <= present


def test_migrate_schema_is_idempotent(db):
    db.migrate_schema()          # первый прогон (после init_db ничего не добавляем)
    added_again = db.migrate_schema()  # второй прогон — уже нечего добавлять
    assert added_again == []


def test_migrate_schema_preserves_existing_data(legacy_db):
    """Миграция старой базы не должна терять уже сохранённые записи."""
    db = legacy_db
    _create_legacy_students(db, {"rd_other_info"})
    cur = sqlite3.connect(db.DB_PATH)
    cur.execute("INSERT INTO students (o_surname, o_name, o_lastname, o_course, o_group_name)"
                " VALUES ('Иванов', 'Иван', 'Иванович', 2, 'А-1')")
    cur.commit()
    cur.close()

    added = db.migrate_schema()
    assert added == ["rd_other_info"]  # добавлена только недостающая колонка
    rows = db.get_students()
    assert any(r["o_surname"] == "Иванов" for r in rows)


def test_ensure_column_rejects_bad_identifiers(db):
    db.execute_query("CREATE TABLE t (id INTEGER PRIMARY KEY)")
    with pytest.raises(ValueError):
        db.ensure_column("t", "bad; DROP TABLE t;--")
    with pytest.raises(ValueError):
        db.table_columns('users" WHERE 1=1')
    # корректное имя работает
    assert db.ensure_column("t", "good_col") is True
    assert db.ensure_column("t", "good_col") is False


def test_editable_fields_are_whitelisted():
    """constants.EDITABLE_STUDENT_FIELDS ⊆ database.STUDENT_FIELDS."""
    import constants
    import database
    unknown = set(constants.EDITABLE_STUDENT_FIELDS) - set(database.STUDENT_FIELDS)
    assert not unknown, f"Поля вне белого списка SQL: {unknown}"


def test_roles_constant_matches_ui():
    """UsersPage.ROLES ссылается на единый источник из constants.py."""
    import constants
    ui = pytest.importorskip("ui")
    assert ui.UsersPage.ROLES == constants.ROLES
    assert constants.ADMIN_ROLE == "Администратор"
