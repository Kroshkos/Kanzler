import os
import re
import sqlite3
from datetime import datetime

from constants import ADMIN_ROLE, DEFAULT_ROLE
from security import hash_password, verify_password, needs_migration

# Абсолютный путь к файлу базы данных (не зависит от текущей директории,
# из которой запущено приложение — раньше БД «терялась» при запуске из другой папки)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'kanzler.db')

# Имя таблицы только из разрешённых символов — защита от SQL-инъекций
# в служебных запросах PRAGMA (имя колонки подставить параметром нельзя).
_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def table_columns(table):
    """Возвращает множество имён колонок таблицы (для лёгких миграций)."""
    if not _IDENTIFIER_RE.match(table):
        raise ValueError(f"Некорректное имя таблицы: {table!r}")
    conn = connect_to_db()
    try:
        return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
    finally:
        conn.close()


def ensure_column(table, column, decl="TEXT"):
    """Добавляет колонку в таблицу, если её ещё нет (идемпотентно).

    Используется миграциями схемы: старые файлы kanzler.db создавались без
    части полей личного дела, и без этого шага сохранение курсанта падало бы
    с «no such column». SQLite не поддерживает IF NOT EXISTS для ADD COLUMN,
    поэтому проверка выполняется через PRAGMA table_info.
    """
    if not (_IDENTIFIER_RE.match(table) and _IDENTIFIER_RE.match(column)):
        raise ValueError(f"Некорректные идентификаторы: {table!r}.{column!r}")
    if column not in table_columns(table):
        execute_query(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")
        return True  # колонка была добавлена
    return False


# Подключение к базе данных SQLite
def connect_to_db():
    conn = sqlite3.connect(DB_PATH)  # Файл базы данных
    conn.execute("PRAGMA foreign_keys = ON")  # включаем контроль внешних ключей
    return conn

# Функция для выполнения SQL-запросов
def execute_query(query, params=None, fetch=False):
    conn = connect_to_db()
    # sqlite3.Row поддерживает и доступ по индексу (row[0]), и по имени
    # колонки (row["o_surname"]) — обратная совместимость сохранена.
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(query, params or ())
    if fetch:
        result = cursor.fetchall()
    else:
        conn.commit()
        result = None
    cursor.close()
    conn.close()
    return result

# Инициализация базы данных (создание таблиц)
def init_db():
    # Создание таблицы students
    query_students = """
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        o_surname TEXT NOT NULL,
        o_name TEXT NOT NULL,
        o_lastname TEXT NOT NULL,
        o_course INTEGER NOT NULL,
        o_group_name TEXT NOT NULL,
        o_gender TEXT,
        o_age INTEGER,
        o_date_of_birth TEXT,
        o_place_of_birth TEXT, 
        o_citizenship TEXT,
        o_nationality TEXT,
        o_religion TEXT,
        o_marital_status TEXT,
        o_occupation_before_military_service TEXT,
        o_bad_habits TEXT,
        o_health_status TEXT,
        o_sports_categories TEXT,
        o_interests TEXT,
        o_skills TEXT,
        o_sociometric_indicators TEXT,
        kontact_residential_address TEXT,
        kontact_number TEXT,
        kontact_email TEXT,
        o_photo TEXT,
        ld_passport_series INTEGER,
        ld_passport_number INTEGER,
        ld_passport_date_given TEXT,
        ld_passport_unit_code_given TEXT,
        ld_passport_place_given TEXT,
        ld_passport_children TEXT,
        ld_vb_personal_number TEXT,
        ld_vb_series TEXT,
        ld_vb_number INTEGER,
        ld_vb_date_given TEXT,
        ld_vb_place_given TEXT,
        ld_vb_vs_date_of_conscription TEXT,
        ld_vb_vs_called_upon TEXT,
        ld_vb_post_post TEXT,
        ld_vb_post_assigned TEXT,
        ld_vb_post_date_assigned TEXT,
        ld_vb_post_number_order TEXT,
        ld_vb_rank_rank TEXT,
        ld_vb_rank_assigned TEXT,
        ld_vb_rank_date_assigned TEXT,
        ld_vb_rank_number_order TEXT,
        ld_vb_fingerprinting_date TEXT,
        ld_vb_fingerprinting_place TEXT,
        ld_vb_contract_number INTEGER,
        ld_vb_contract_term TEXT,
        ld_vb_contract_date TEXT,
        ld_vb_contract_number_order TEXT,
        ld_vb_period_of_service TEXT,
        ld_inn TEXT,
        ld_snils TEXT,
        ld_oms TEXT,
        ld_education_tip TEXT,
        ld_education_level TEXT,
        ld_education_series TEXT,
        ld_education_number INTEGER,
        ld_education_date_given TEXT,
        ld_education_name_given TEXT,
        ld_education_city TEXT,
        ld_education_qualification TEXT,
        ld_education_specialization TEXT,
        ld_education_form TEXT,
        ld_drl_series TEXT,
        ld_drl_number INTEGER,
        ld_drl_date_given TEXT,
        ld_drl_date_end TEXT,
        ld_drl_unit_code_given TEXT,
        ld_drl_category TEXT,
        ld_ccv_series TEXT,
        ld_ccv_number INTEGER,
        ld_ccv_date_given TEXT,
        ld_pvk_date_counted TEXT,
        ld_pvk_address TEXT,
        ld_pvk_type_property TEXT,
        ld_pvk_additional_number TEXT,
        ld_pvk_messenger_main TEXT,
        ld_pvk_messenger_additional TEXT,
        if_social_origin TEXT,
        if_family_composition TEXT,
        if_number_of_children INTEGER,
        if_dysfunctional_relatives TEXT,
        da_score_chemistry INTEGER,
        da_score_biology INTEGER,
        da_score_rusian INTEGER,
        da_score_fp INTEGER,
        da_summary_score INTEGER,
        da_group_number INTEGER,
        da_score_diploma TEXT,
        da_additional_education TEXT,
        rd_father_surname TEXT,
        rd_father_name TEXT,
        rd_father_lastname TEXT,
        rd_father_date_of_birth TEXT,
        rd_father_place_of_birth TEXT,
        rd_father_citizenship TEXT,
        rd_father_passport_series TEXT,
        rd_father_passport_number TEXT,
        rd_father_passport_date_given TEXT,
        rd_father_passport_place_given TEXT,
        rd_father_passport_unit_code_given TEXT,
        rd_father_number TEXT,
        rd_mother_surname TEXT,
        rd_mother_name TEXT,
        rd_mother_lastname TEXT,
        rd_mother_date_of_birth TEXT,
        rd_mother_place_of_birth TEXT,
        rd_mother_citizenship TEXT,
        rd_mother_passport_series TEXT,
        rd_mother_passport_number TEXT,
        rd_mother_passport_date_given TEXT,
        rd_mother_passport_place_given TEXT,
        rd_mother_passport_unit_code_given TEXT,
        rd_mother_number TEXT,
        rd_other_info TEXT
    );
    """
    execute_query(query_students)

    # Обновленная таблица users с полем role
    query_users = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'Пользователь'
    );
    """
    execute_query(query_users)

    # Новая таблица logs для журнала действий
    query_logs = """
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        username TEXT NOT NULL,
        action TEXT NOT NULL
    );
    """
    execute_query(query_logs)

   # Создание таблицы session_results
    query_session_results = """
    CREATE TABLE IF NOT EXISTS session_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        group_name TEXT NOT NULL,
        subject TEXT NOT NULL,
        type_exam TEXT NOT NULL,
        date TEXT NOT NULL,
        statement_number TEXT NOT NULL,
        statement_tip TEXT NOT NULL,
        student_id INTEGER NOT NULL,
        allowance TEXT NOT NULL,
        attendance TEXT NOT NULL,
        grade TEXT NOT NULL,
        semester TEXT NOT NULL,  -- Добавляем поле для семестра
        FOREIGN KEY (student_id) REFERENCES students (id)
    );
    """
    execute_query(query_session_results)

    # Создание таблицы encouragements (поощерения)
    query_encouragements = """
    CREATE TABLE IF NOT EXISTS encouragements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        encouragement_type TEXT NOT NULL,
        reason TEXT NOT NULL,
        issued_by TEXT NOT NULL,
        date TEXT NOT NULL,
        order_number TEXT NOT NULL,
        FOREIGN KEY (student_id) REFERENCES students (id)
    );
    """
    execute_query(query_encouragements)

    # Создание таблицы penalties (взыскания)
    query_penalties = """
    CREATE TABLE IF NOT EXISTS penalties (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        penalty_type TEXT NOT NULL,
        reason TEXT NOT NULL,
        date_reason TEXT NOT NULL,
        issued_by TEXT NOT NULL,
        date TEXT NOT NULL,
        order_number TEXT NOT NULL,
        FOREIGN KEY (student_id) REFERENCES students (id)
    );
    """
    execute_query(query_penalties)

    # Создание таблицы position_history (история изменений должностей)
    query_position_history = """
    CREATE TABLE IF NOT EXISTS position_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        position TEXT NOT NULL,
        assigned_by TEXT NOT NULL,
        date TEXT NOT NULL,
        order_number TEXT NOT NULL,
        FOREIGN KEY (student_id) REFERENCES students (id)
    );
    """
    execute_query(query_position_history)

    # Создание таблицы rank_history (история изменений должностей)
    query_rank_history = """
    CREATE TABLE IF NOT EXISTS rank_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        rank TEXT NOT NULL,
        assigned_by TEXT NOT NULL,
        date TEXT NOT NULL,
        order_number TEXT NOT NULL,
        FOREIGN KEY (student_id) REFERENCES students (id)
    );
    """
    execute_query(query_rank_history)

    # Создание таблицы subjects (учебные предметы)
    query_subjects = """
    CREATE TABLE IF NOT EXISTS subjects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject_name TEXT NOT NULL UNIQUE
    );
    """
    execute_query(query_subjects)

    # Миграция схемы: доводим старые файлы БД к актуальному списку полей.
    migrate_schema()

    # Добавление администратора по умолчанию (если его нет).
    # Пароль задаётся переменной окружения KANZLER_ADMIN_PASSWORD,
    # иначе генерируется случайный и выводится один раз при создании.
    test_user_query = "SELECT * FROM users WHERE username = 'admin'"
    if not execute_query(test_user_query, fetch=True):
        admin_password = os.environ.get("KANZLER_ADMIN_PASSWORD")
        if not admin_password:
            import secrets
            admin_password = secrets.token_urlsafe(12)
            print("[Канцлер] Создан пользователь 'admin'. "
                  f"Задайте свой пароль через меню 'Пользователи' или переменную "
                  f"KANZLER_ADMIN_PASSWORD. Временный пароль: {admin_password}")
        add_user("admin", admin_password, ADMIN_ROLE)

# Логирование действия
def log_action(username, action):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    query = "INSERT INTO logs (timestamp, username, action) VALUES (?, ?, ?)"
    execute_query(query, (timestamp, username, action))

# Проверка пользователя с возвратом роли
# Возвращает список кортежей (id, username, role) либо None, если пользователь не найден.
# Пароли хранятся в виде PBKDF2-хешей; устаревшие открытые пароли
# прозрачно мигрируются в хеши при первой успешной авторизации.
def check_user(username, password):
    rows = execute_query(
        "SELECT id, username, role, password FROM users WHERE username = ?",
        (username,), fetch=True)
    if not rows:
        return None
    user_id, db_username, role, stored_password = rows[0]
    if not verify_password(password, stored_password):
        return None
    if needs_migration(stored_password):
        execute_query("UPDATE users SET password = ? WHERE id = ?",
                      (hash_password(password), user_id))
    return [(user_id, db_username, role)]

# Добавление нового пользователя (пароль сохраняется только как хеш)
def add_user(username, password, role=DEFAULT_ROLE):
    query = "INSERT INTO users (username, password, role) VALUES (?, ?, ?)"
    execute_query(query, (username, hash_password(password), role))

# Смена пароля пользователя
def update_user_password(user_id, new_password):
    query = "UPDATE users SET password = ? WHERE id = ?"
    execute_query(query, (hash_password(new_password), user_id))

# Удаление пользователя
def delete_user(user_id):
    query = "DELETE FROM users WHERE id = ?"
    execute_query(query, (user_id,))

# Изменение роли пользователя
def update_user_role(user_id, new_role):
    query = "UPDATE users SET role = ? WHERE id = ?"
    execute_query(query, (new_role, user_id))

# Получение одного пользователя по id (без поля пароля)
def get_user_by_id(user_id):
    rows = execute_query(
        "SELECT id, username, role FROM users WHERE id = ?", (user_id,), fetch=True)
    return rows[0] if rows else None

# Получение списка пользователей
def get_users():
    query = "SELECT id, username, role FROM users"
    return execute_query(query, fetch=True)

# Получение записей журнала
def get_logs():
    query = "SELECT timestamp, username, action FROM logs ORDER BY timestamp DESC"
    return execute_query(query, fetch=True)

def search_students_by_multiple_params(surname=None, name=None, lastname=None, group_name=None, course=None, age=None, gender=None, birthday=None, birthplace=None, citizenship=None, nationality=None, religion=None, marital_status=None, residence=None, bad_habits=None, health_status=None, interests=None, skills=None):
    conn = connect_to_db()
    cursor = conn.cursor()
    
    # Базовый запрос
    query = "SELECT * FROM students WHERE 1=1"
    params = []
    
    # Добавляем условия в зависимости от переданных параметров
    if surname:
        query += " AND o_surname = ?"  # Точное совпадение по фамилии
        params.append(surname)
    if name:
        query += " AND o_name = ?"  # Точное совпадение по имени
        params.append(name)
    if lastname:
        query += " AND o_lastname = ?"  # Точное совпадение по отчеству
        params.append(lastname)
    if group_name:
        query += " AND o_group_name = ?"  # Точное совпадение по группе
        params.append(group_name)
    if course:
        query += " AND o_course = ?"  # Точное совпадение по курсу
        params.append(course)
    if age:
        query += " AND o_age = ?"  # Точное совпадение по возрасту
        params.append(age)
    if gender:
        query += " AND o_gender = ?"  # Точное совпадение по полу
        params.append(gender)
    if birthday:
        query += " AND o_date_of_birth = ?"  # Точное совпадение по дате рождения
        params.append(birthday)
    if birthplace:
        query += " AND o_place_of_birth = ?"  # Точное совпадение по месту рождения
        params.append(birthplace)
    if citizenship:
        query += " AND o_citizenship = ?"  # Точное совпадение по гражданству
        params.append(citizenship)
    if nationality:
        query += " AND o_nationality = ?"  # Точное совпадение по национальности
        params.append(nationality)
    if religion:
        query += " AND o_religion = ?"  # Точное совпадение по вероисповеданию
        params.append(religion)
    if marital_status:
        query += " AND o_marital_status = ?"  # Точное совпадение по семейному положению
        params.append(marital_status)
    if residence:
        query += " AND o_occupation_before_military_service = ?"  # Точное совпадение по месту жительства
        params.append(residence)
    if bad_habits:
        query += " AND o_bad_habits = ?"  # Точное совпадение по вредным привычкам
        params.append(bad_habits)
    if health_status:
        query += " AND o_health_status = ?"  # Точное совпадение по состоянию здоровья
        params.append(health_status)
    if interests:
        query += " AND o_interests = ?"  # Точное совпадение по интересам
        params.append(interests)
    if skills:
        query += " AND o_skills = ?"  # Точное совпадение по навыкам
        params.append(skills)
    
    cursor.execute(query, params)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

# Добавление студента
# Единственный источник истины об обновляемых полях личного дела курсанта.
# Порядок и состав строго соответствуют колонкам INSERT в add_student.
STUDENT_FIELDS = [
    "o_surname", "o_name", "o_lastname", "o_course", "o_group_name",
    "o_gender", "o_age", "o_date_of_birth", "o_place_of_birth",
    "o_citizenship", "o_nationality", "o_religion", "o_marital_status",
    "o_occupation_before_military_service", "o_bad_habits",
    "o_health_status", "o_sports_categories", "o_interests", "o_skills",
    "o_sociometric_indicators", "kontact_residential_address",
    "kontact_number", "kontact_email", "o_photo",
    "ld_passport_series", "ld_passport_number", "ld_passport_date_given",
    "ld_passport_unit_code_given", "ld_passport_place_given",
    "ld_passport_children", "ld_vb_personal_number", "ld_vb_series",
    "ld_vb_number", "ld_vb_date_given", "ld_vb_place_given",
    "ld_vb_vs_date_of_conscription", "ld_vb_vs_called_upon",
    "ld_vb_post_post", "ld_vb_post_assigned", "ld_vb_post_date_assigned",
    "ld_vb_post_number_order", "ld_vb_rank_rank", "ld_vb_rank_assigned",
    "ld_vb_rank_date_assigned", "ld_vb_rank_number_order",
    "ld_vb_fingerprinting_date", "ld_vb_fingerprinting_place",
    "ld_vb_contract_number", "ld_vb_contract_term", "ld_vb_contract_date",
    "ld_vb_contract_number_order", "ld_vb_period_of_service",
    "ld_inn", "ld_snils", "ld_oms",
    "ld_education_tip", "ld_education_level", "ld_education_series",
    "ld_education_number", "ld_education_date_given",
    "ld_education_name_given", "ld_education_city",
    "ld_education_qualification", "ld_education_specialization",
    "ld_education_form", "ld_drl_series", "ld_drl_number",
    "ld_drl_date_given", "ld_drl_date_end", "ld_drl_unit_code_given",
    "ld_drl_category", "ld_ccv_series", "ld_ccv_number",
    "ld_ccv_date_given", "ld_pvk_date_counted", "ld_pvk_address",
    "ld_pvk_type_property", "ld_pvk_additional_number",
    "ld_pvk_messenger_main", "ld_pvk_messenger_additional",
    "if_social_origin", "if_family_composition", "if_number_of_children",
    "if_dysfunctional_relatives", "da_score_chemistry",
    "da_score_biology", "da_score_rusian", "da_score_fp",
    "da_summary_score", "da_group_number", "da_score_diploma",
    "da_additional_education", "rd_father_surname", "rd_father_name",
    "rd_father_lastname", "rd_father_date_of_birth",
    "rd_father_place_of_birth", "rd_father_citizenship",
    "rd_father_passport_series", "rd_father_passport_number",
    "rd_father_passport_date_given", "rd_father_passport_place_given",
    "rd_father_passport_unit_code_given", "rd_father_number",
    "rd_mother_surname", "rd_mother_name", "rd_mother_lastname",
    "rd_mother_date_of_birth", "rd_mother_place_of_birth",
    "rd_mother_citizenship", "rd_mother_passport_series",
    "rd_mother_passport_number", "rd_mother_passport_date_given",
    "rd_mother_passport_place_given", "rd_mother_passport_unit_code_given",
    "rd_mother_number", "rd_other_info",
]


def migrate_schema():
    """Лёгкая миграция схемы: добавляет в старые БД недостающие колонки.

    Идемпотентна и безопасна для повторных запусков: ensure_column проверяет
    наличие колонки через PRAGMA table_info перед ALTER TABLE. Вызывается из
    init_db() после создания таблиц.
    """
    added = []
    for field in STUDENT_FIELDS:
        if ensure_column("students", field):
            added.append(field)
    if added:
        print(f"[Канцлер] Миграция схемы: добавлено колонок в students: {len(added)}")
    return added


def update_student(student_id, student_data):
    """Обновляет личное дело курсанта.

    Обновляются только те поля из STUDENT_FIELDS, которые присутствуют в
    student_data (частичное обновление). Имена колонок берутся из белого
    списка STUDENT_FIELDS — произвольные строки в SQL не попадают.
    Возвращает True, если запись найдена и обновлена.
    """
    fields = [f for f in STUDENT_FIELDS if f in student_data]
    if not fields:
        return False
    set_clause = ", ".join(f"{f} = ?" for f in fields)
    query = f"UPDATE students SET {set_clause} WHERE id = ?"
    params = tuple(student_data[f] for f in fields) + (student_id,)

    conn = connect_to_db()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()


def add_student(student_data):
    conn = connect_to_db()  # Открываем соединение с базой данных
    cursor = conn.cursor()  # Создаем курсор

    try:
        query = """
        INSERT INTO students (
            o_surname, 
            o_name, 
            o_lastname, 
            o_course, 
            o_group_name, 
            o_gender, 
            o_age, 
            o_date_of_birth,
            o_place_of_birth, 
            o_citizenship, 
            o_nationality, 
            o_religion, 
            o_marital_status,
            o_occupation_before_military_service, 
            o_bad_habits, 
            o_health_status, 
            o_sports_categories, 
            o_interests, 
            o_skills, 
            o_sociometric_indicators,
            kontact_residential_address,
            kontact_number, 
            kontact_email,
            o_photo,
            ld_passport_series, 
            ld_passport_number, 
            ld_passport_date_given,
            ld_passport_unit_code_given, 
            ld_passport_place_given, 
            ld_passport_children, 
            ld_vb_personal_number,
            ld_vb_series, 
            ld_vb_number, 
            ld_vb_date_given, 
            ld_vb_place_given,
            ld_vb_vs_date_of_conscription,
            ld_vb_vs_called_upon, 
            ld_vb_post_post, 
            ld_vb_post_assigned,
            ld_vb_post_date_assigned, 
            ld_vb_post_number_order, 
            ld_vb_rank_rank, 
            ld_vb_rank_assigned,
            ld_vb_rank_date_assigned, 
            ld_vb_rank_number_order, 
            ld_vb_fingerprinting_date, 
            ld_vb_fingerprinting_place,
            ld_vb_contract_number, 
            ld_vb_contract_term, 
            ld_vb_contract_date, 
            ld_vb_contract_number_order,
            ld_vb_period_of_service,
            ld_inn, 
            ld_snils, 
            ld_oms, 
            ld_education_tip, 
            ld_education_level,
            ld_education_series, 
            ld_education_number, 
            ld_education_date_given, 
            ld_education_name_given,
            ld_education_city, 
            ld_education_qualification, 
            ld_education_specialization, 
            ld_education_form,
            ld_drl_series, 
            ld_drl_number, 
            ld_drl_date_given, 
            ld_drl_date_end, 
            ld_drl_unit_code_given,
            ld_drl_category, 
            ld_ccv_series, 
            ld_ccv_number, 
            ld_ccv_date_given, 
            ld_pvk_date_counted, 
            ld_pvk_address,
            ld_pvk_type_property, 
            ld_pvk_additional_number, 
            ld_pvk_messenger_main, 
            ld_pvk_messenger_additional,
            if_social_origin, 
            if_family_composition, 
            if_number_of_children, 
            if_dysfunctional_relatives,
            da_score_chemistry, 
            da_score_biology, 
            da_score_rusian, 
            da_score_fp, 
            da_summary_score, 
            da_group_number,
            da_score_diploma, 
            da_additional_education, 
            rd_father_surname, 
            rd_father_name, 
            rd_father_lastname,
            rd_father_date_of_birth, 
            rd_father_place_of_birth, 
            rd_father_citizenship, 
            rd_father_passport_series,
            rd_father_passport_number, 
            rd_father_passport_date_given, 
            rd_father_passport_place_given,
            rd_father_passport_unit_code_given, 
            rd_father_number, 
            rd_mother_surname, 
            rd_mother_name,
            rd_mother_lastname, 
            rd_mother_date_of_birth, 
            rd_mother_place_of_birth, 
            rd_mother_citizenship,
            rd_mother_passport_series, 
            rd_mother_passport_number, 
            rd_mother_passport_date_given,
            rd_mother_passport_place_given, 
            rd_mother_passport_unit_code_given, 
            rd_mother_number, 
            rd_other_info
        ) VALUES (
            ?,
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?, 
            ?
        );
        """
        # Словарь параметров: берём только те ключи, что реально есть в словаре
        # вызывающей стороны (защита от KeyError при неполных данных),
        # порядок строго соответствует списку колонок запроса ниже.
        _data = {k: v for k, v in student_data.items()}
        _defaults = {"o_surname": "", "o_name": "", "o_lastname": "",
                     "o_course": 0, "o_group_name": ""}
        for k, v in _defaults.items():
            _data.setdefault(k, v)

        _ordered_keys = STUDENT_FIELDS
        assert len(_ordered_keys) == query.count("?"), (
            f"Несовпадение колонки/параметры: {len(_ordered_keys)} vs {query.count('?')}"
        )
        params = tuple(_data.get(k, "") for k in _ordered_keys)
        cursor.execute(query, params)
    
        student_id = cursor.lastrowid
        
        if student_data.get("ld_vb_post_post"):
            position_query = """
            INSERT INTO position_history (student_id, position, assigned_by, date, order_number)
            VALUES (?, ?, ?, ?, ?)
            """
            position_params = (
                student_id,
                student_data["ld_vb_post_post"],  # Должность
                student_data["ld_vb_post_assigned"],  # Кем назначен
                student_data["ld_vb_post_date_assigned"],  # Дата назначения
                student_data["ld_vb_post_number_order"]  # Номер приказа
            )
            cursor.execute(position_query, position_params)

        if student_data.get("ld_vb_rank_rank"):
            rank_query = """
            INSERT INTO rank_history (student_id, rank, assigned_by, date, order_number)
            VALUES (?, ?, ?, ?, ?)
            """
            rank_params = (
                student_id,
                student_data["ld_vb_rank_rank"],  # Звание
                student_data["ld_vb_rank_assigned"],  # Кем назначен
                student_data["ld_vb_rank_date_assigned"],  # Дата назначения
                student_data["ld_vb_rank_number_order"]  # Номер приказа
            )
            cursor.execute(rank_query, rank_params)
            
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e

    finally:
        cursor.close()
        conn.close()


# Примечание: ранее здесь находилось дублирующее определение check_user(),
# которое переопределяло корректную версию выше (см. строку ~272) и ломало
# авторизацию. Дубликат удалён.

def get_students():
    query = "SELECT id, o_surname, o_name, o_lastname, o_course, o_group_name FROM students"
    return execute_query(query, fetch=True)

# Добавление поощрения
def add_encouragement(student_id, encouragement_type, reason, issued_by, date_obj, order_number):
    query = """
    INSERT INTO encouragements (student_id, encouragement_type, reason, issued_by, date, order_number)
    VALUES (?, ?, ?, ?, ?, ?)
    """
    execute_query(query, (student_id, encouragement_type, reason, issued_by, date_obj, order_number))

# Получение всех поощерений для студента
def get_encouragements_by_student(student_id):
    query = """
    SELECT encouragement_type, reason, issued_by, date, order_number FROM encouragements
    WHERE student_id = ?
    """
    return execute_query(query, (student_id,), fetch=True)

# Добавление взыскания
def add_penalty(student_id, penalty_type, reason, date_reason, issued_by, date_obj, order_number):
    query = """
    INSERT INTO penalties (student_id, penalty_type, reason, date_reason, issued_by, date, order_number)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    execute_query(query, (student_id, penalty_type, reason, date_reason, issued_by, date_obj, order_number))

# Получение всех взысканий для студента
def get_penalties_by_student(student_id):
    query = """
    SELECT penalty_type, reason, date_reason, issued_by, date, order_number FROM penalties
    WHERE student_id = ?
    """
    return execute_query(query, (student_id,), fetch=True)

def search_students_by_name_part(name_part):
    query = """
    SELECT id, o_surname, o_name, o_lastname FROM students
    WHERE o_surname LIKE ? OR o_name LIKE ? OR o_lastname LIKE ?
    """
    name_part = f"%{name_part}%"  # Добавляем % для поиска по части строки
    return execute_query(query, (name_part, name_part, name_part), fetch=True)

def get_subjects_by_name_part(name_part):
    query = "SELECT id, subject_name FROM subjects WHERE subject_name LIKE ?"
    name_part = f"%{name_part}%"  # Добавляем % для поиска по части строки
    return execute_query(query, (name_part,), fetch=True)