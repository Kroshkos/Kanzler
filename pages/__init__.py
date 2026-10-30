"""Пакет страниц приложения «Канцлер».

Каждая страница — отдельный модуль (ранее все 18 классов лежали в одном
файле ui.py на ~4000 строк). Межстраничные переходы выполняются через
``pages.registry.get_page`` — это разрывает циклические импорты.

Здесь собираются реальные классы: модули импортируются по одному, после
чего словарь реестра заменяется ссылками на классы.
"""

import importlib

from pages import registry
from pages.registry import get_page

_PAGE_MODULES = sorted({mod for mod in registry.PAGES.values()})

_classes = {}
for _mod_name in _PAGE_MODULES:
    _module = importlib.import_module(_mod_name)
    for _name, _owner in registry.PAGES.items():
        if _owner == _mod_name and hasattr(_module, _name):
            _classes[_name] = getattr(_module, _name)

# Заменяем строковые имена на реальные классы (ленивые get_page внутри
# страниц продолжат работать: они читают registry.PAGES в момент вызова).
registry.PAGES.update(_classes)

LoginPage = _classes["LoginPage"]
KantslerApp = _classes["KantslerApp"]
UsersPage = _classes["UsersPage"]
LogsPage = _classes["LogsPage"]
SearchPage = _classes["SearchPage"]
KadriWorkPage = _classes["KadriWorkPage"]
AddStudentPage = _classes["AddStudentPage"]
ShowStudentsPage = _classes["ShowStudentsPage"]
EditStudentPage = _classes["EditStudentPage"]
PositionChangePage = _classes["PositionChangePage"]
RankChangePage = _classes["RankChangePage"]
StudiWorkPage = _classes["StudiWorkPage"]
VprWorkPage = _classes["VprWorkPage"]
SessionResultsPage = _classes["SessionResultsPage"]
EncouragementWorkPage = _classes["EncouragementWorkPage"]
PenaltyWorkPage = _classes["PenaltyWorkPage"]
PremiaWorkPage = _classes["PremiaWorkPage"]
PersonalFilePage = _classes["PersonalFilePage"]

__all__ = list(_classes) + ["get_page"]
