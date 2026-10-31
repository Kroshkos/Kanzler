import flet as ft


def validate_student_data(full_name, course, group_name):
    if not full_name or not course or not group_name:
        return False
    try:
        int(course)
        return True
    except ValueError:
        return False


# --- Совместимость API page.session между версиями Flet ---------------------
# В Flet 0.28.x page.session — это SessionStorage с методами set()/get();
# в Flet >= 0.31/1.0 — dict-подобный Session без метода set()
# (отсюда AttributeError: 'Session' object has no attribute 'set').
# Функции ниже работают с обоими вариантами API.

def session_set(page: ft.Page, key: str, value):
    """Сохраняет значение в session-хранилище страницы (любая версия Flet)."""
    session = page.session
    if hasattr(session, "set"):   # Flet 0.28.x (SessionStorage)
        session.set(key, value)
    else:                          # Flet >= 0.31 (dict-like Session)
        session[key] = value


def session_get(page: ft.Page, key: str, default=None):
    """Читает значение из session-хранилища страницы (любая версия Flet)."""
    session = page.session
    if hasattr(session, "get"):   # оба API поддерживают get()
        value = session.get(key)
    else:                          # чистый dict без get() — на всякий случай
        value = session[key] if key in session else None
    return default if value is None else value


def session_clear(page: ft.Page):
    """Полностью очищает session-хранилище страницы (любая версия Flet)."""
    session = page.session
    if hasattr(session, "clear"):
        session.clear()
    else:
        for key in list(session.keys()):
            del session[key]
