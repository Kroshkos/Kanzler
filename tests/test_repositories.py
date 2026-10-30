"""Тесты слоя репозиториев (repositories.py) — работа с реальными именами колонок."""

import pytest

import repositories as repo


@pytest.fixture()
def student(db):
    """Создаёт курсанта через штатный add_student и возвращает его id."""
    data = {k: "" for k in [
        "o_surname", "o_name", "o_lastname", "o_course", "o_group_name",
        "o_gender", "o_age", "o_date_of_birth", "o_place_of_birth",
        "o_citizenship", "o_nationality", "o_religion", "o_marital_status",
        "o_occupation_before_military_service", "o_bad_habits",
        "o_health_status", "o_sports_categories", "o_interests", "o_skills",
        "o_sociometric_indicators", "kontact_residential_address",
        "kontact_number", "kontact_email", "o_photo",
    ]}
    data.update({
        "o_surname": "Иванов", "o_name": "Иван", "o_lastname": "Иванович",
        "o_course": 2, "o_group_name": "А-101", "o_age": 20,
    })
    db.add_student(data)
    sid = db.execute_query(
        "SELECT id FROM students WHERE o_surname='Иванов'", fetch=True)[0][0]
    return sid


def test_position_and_rank_roundtrip(db, student):
    repo.add_position(student, "Командир 1 отделения", "Начальник курса",
                      "2026-01-10", "№15")
    hist = repo.get_position_history(student)
    assert hist[0][0] == "Командир 1 отделения"

    last = repo.get_last_position_row(student)
    assert last[0] == "Командир 1 отделения" and last[2] == "№15"

    repo.add_rank(student, "младший сержант", "Командир роты",
                  "2026-02-01", "№33")
    # Именно rank (а не position!) читается из rank_history — регрессия бага
    assert repo.get_rank_history(student)[0][0] == "младший сержант"
    assert repo.get_last_rank(student) == "младший сержант"


def test_session_results(db, student):
    repo.add_session_result("А-101", "Химия", "экзамен", "2026-06-01",
                            "№1", "Первая", student, "Допущен", "Присутствовал",
                            "4", "4")
    assert repo.count_session_results("А-101", "Химия", "2026-06-01") == 1
    assert repo.session_result_exists(student, "Химия", "экзамен", "№1", "Первая")
    assert not repo.session_result_exists(student, "Химия", "экзамен", "№1", "Повторная 1")

    row = repo.get_first_statement_result(student, "Химия", "экзамен", "4")
    # sqlite3.Row сравниваем как кортеж (row_factory см. database.execute_query)
    assert tuple(row) == ("4", "Присутствовал", "Допущен")

    # дубликат не проходит по exists-проверке UI-логики
    assert repo.find_student_id_by_full_name("Иванов Иван Иванович") == student
    assert repo.find_student_id_by_full_name("Нет Такой Курсант") is None

    assert repo.list_groups_like("10") == ["А-101"]
    assert repo.list_students_by_group("А-101")[0][1] == "Иванов"
    assert repo.list_students_by_group("Б-999") == []
    assert repo.list_students_by_course(2)[0][0] == student
    assert repo.list_students_by_course(5) == []


def test_latest_grade_semantics(db, student):
    """ROW_NUMBER-запросы берут последнюю по дате оценку по каждому предмету."""
    repo.add_session_result("А-101", "Физика", "экзамен", "2026-05-01",
                            "№1", "Первая", student, "Допущен", "Отсутствовал",
                            "2", "4")
    assert repo.has_failed_subjects(student) is True

    # пересдача: лучшая/свежая оценка закрывает двойку attendance-статусом
    repo.add_session_result("А-101", "Физика", "экзамен", "2026-05-20",
                            "№2", "Повторная 1", student, "Допущен",
                            "Присутствовал", "4", "4")
    assert repo.has_failed_subjects(student) is False

    latest = repo.list_latest_session_results(student, "4")
    assert len(latest) == 1 and latest[0][1] == "4"

    rep = repo.get_statement_results_first_and_repeat1(student, "Физика", "экзамен", "4")
    assert len(rep) == 2


def test_penalties_in_period(db, student):
    db.add_penalty(student, "выговор", "опоздание", "2026-03-01",
                   "командир роты", "2026-03-05", "№7")
    assert repo.list_penalties_in_period(student, "2026-03-01", "2026-03-31")
    assert repo.list_penalties_in_period(student, "2026-04-01", "2026-04-30") == []


def test_get_student_full(db, student):
    row = repo.get_student_full(student)
    assert row is not None and row[1] == "Иванов"
    assert repo.get_student_full(999999) is None


def test_sql_injection_via_repository_api(db, student):
    evil = "' OR '1'='1"
    repo.add_session_result(evil, "Химия", "зачёт", "2026-01-01", "№9",
                            "Первая", student, "Допущен", "Присутствовал", "5", "3")
    # значение сохранилось как данные, а не как SQL: другие группы не «текут»
    assert repo.list_students_by_group(evil) == []
    assert repo.count_session_results("А-101", "Химия", "2026-01-01") == 0
    assert repo.count_session_results(evil, "Химия", "2026-01-01") == 1


def test_add_student_partial_dict_no_keyerror(db):
    """add_student не падает с KeyError при неполном словаре (регрессия бага)."""
    db.add_student({"o_surname": "Петров", "o_name": "Пётр",
                    "o_lastname": "Петрович", "o_course": 1,
                    "o_group_name": "Б-202"})
    sid = repo.find_student_id_by_full_name("Петров Пётр Петрович")
    assert sid is not None
    row = repo.get_student_full(sid)
    assert row is not None


def test_update_student_fields_whitelist(db, student):
    # частичное обновление только переданных полей
    assert repo.update_student_fields(student, {"o_course": 3, "o_age": 21})
    names = cols_names(db)
    row = dict(zip(names, repo.get_student_full(student)))
    # обновлённые поля изменились, остальные не тронуты
    assert row["o_course"] == 3
    assert row["o_age"] == 21
    assert row["o_surname"] == "Иванов"

    # поля вне белого списка игнорируются (инъекция в имени колонки безопасна)
    assert repo.update_student_fields(
        student, {"evil); DROP TABLE students; --": "x"}) is False
    assert db.execute_query("SELECT COUNT(*) FROM students", fetch=True)[0][0] == 1

    # несуществующий id -> False
    assert repo.update_student_fields(999999, {"o_course": 4}) is False


def cols_names(db):
    return [r[1] for r in db.execute_query("PRAGMA table_info(students)", fetch=True)]


def test_update_student_empty_payload(db, student):
    assert repo.update_student_fields(student, {}) is False
