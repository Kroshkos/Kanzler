"""Реестр страниц: единая точка доступа к классам UI.

Разрыв циклических импортов между модулями пакета ``pages``: страницы
обращаются друг к другу только через ``registry.PAGES`` (значения — строки с
именами классов), а не прямыми ``from pages.x import Y``. Реальная связка
классов выполняется один раз в ``pages/__init__.py`` после определения всех
классов.
"""

PAGES = {
    "LoginPage": "pages.login_page",
    "KantslerApp": "pages.home_page",
    "UsersPage": "pages.users_page",
    "LogsPage": "pages.logs_page",
    "SearchPage": "pages.search_page",
    "KadriWorkPage": "pages.kadri_page",
    "AddStudentPage": "pages.kadri_page",
    "ShowStudentsPage": "pages.kadri_page",
    "EditStudentPage": "pages.kadri_page",
    "PositionChangePage": "pages.position_rank_page",
    "RankChangePage": "pages.position_rank_page",
    "StudiWorkPage": "pages.study_page",
    "VprWorkPage": "pages.study_page",
    "SessionResultsPage": "pages.study_page",
    "EncouragementWorkPage": "pages.vpr_page",
    "PenaltyWorkPage": "pages.vpr_page",
    "PremiaWorkPage": "pages.premia_page",
    "PersonalFilePage": "pages.personal_file_page",
}


def get_page(name):
    """Возвращает класс страницы по имени (лениво, без циклических импортов)."""
    cls = PAGES.get(name)
    if cls is None:
        raise KeyError(f"Неизвестная страница: {name}")
    return cls
